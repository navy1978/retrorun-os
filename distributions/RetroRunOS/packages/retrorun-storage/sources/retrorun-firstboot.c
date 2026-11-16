// SPDX-License-Identifier: GPL-2.0-or-later
// One framebuffer update per setup stage; no SDL, daemon, timer or idle loop.
#define _POSIX_C_SOURCE 200809L
#ifdef __APPLE__
#define _DARWIN_C_SOURCE 1
#endif
#include <errno.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#ifdef __linux__
#include <linux/fb.h>
#include <sys/ioctl.h>
#endif

struct font { unsigned width, height, stride, bytes; const unsigned char *glyphs; };
static unsigned char font_data[65536];
static uint32_t canvas[640 * 480];
static struct font font;
static uint32_t le32(const unsigned char *p) {
    return (uint32_t)p[0] | (uint32_t)p[1]<<8 | (uint32_t)p[2]<<16 | (uint32_t)p[3]<<24;
}
static int path_for(char *out, size_t size, const char *root, const char *suffix) {
    int n=snprintf(out,size,"%s%s",root,suffix);
    return n>=0 && (size_t)n<size;
}
static int read_field(const char *root, const char *file, const char *key, char *out, size_t size) {
    char path[1024], line[512];
    if (!path_for(path,sizeof path,root,file)) return 0;
    FILE *input=fopen(path,"r"); if (!input) return 0;
    int found=0; size_t length=strlen(key);
    while (fgets(line,sizeof line,input)) {
        if (strncmp(line,key,length) || line[length]!='=') continue;
        char *value=line+length+1; value[strcspn(value,"\r\n")]=0;
        size_t n=strlen(value);
        if (n>=2 && value[0]=='"' && value[n-1]=='"') { value[n-1]=0; ++value; }
        if (strlen(value)<size) { snprintf(out,size,"%s",value); found=1; }
        break;
    }
    fclose(input); return found;
}
static int load_font(const char *root) {
    char path[1024];
    if (!path_for(path,sizeof path,root,"/usr/share/retrorun-os/firstboot.psf")) return 0;
    FILE *input=fopen(path,"rb"); if (!input) return 0;
    size_t n=fread(font_data,1,sizeof font_data,input); fclose(input);
    unsigned offset=0, count=0;
    if (n>=4 && font_data[0]==0x36 && font_data[1]==0x04) {
        font.width=8; font.height=font_data[3]; font.bytes=font.height;
        offset=4; count=(font_data[2]&1)?512:256;
    } else if (n>=32 && le32(font_data)==0x864ab572) {
        offset=le32(font_data+8); count=le32(font_data+16);
        font.bytes=le32(font_data+20); font.height=le32(font_data+24); font.width=le32(font_data+28);
    } else return 0;
    font.stride=(font.width+7)/8;
    if (!font.width || font.width>32 || !font.height || font.height>32 || count<128 ||
        font.bytes<font.height*font.stride || (uint64_t)offset+(uint64_t)count*font.bytes>n) return 0;
    font.glyphs=font_data+offset; return 1;
}
static void rect(int x,int y,int width,int height,uint32_t color) {
    for (int row=y;row<y+height && row<480;++row)
        for (int col=x;col<x+width && col<640;++col)
            if (row>=0 && col>=0) canvas[row*640+col]=color;
}
static void text(int x,int y,const char *s,unsigned scale,uint32_t color) {
    for (;*s && x+(int)(font.width*scale)<=612;++s,x+=(int)(font.width*scale)) {
        unsigned c=(unsigned char)*s; if (c<32 || c>126) c='?';
        const unsigned char *glyph=font.glyphs+c*font.bytes;
        for (unsigned row=0;row<font.height;++row)
            for (unsigned col=0;col<font.width;++col)
                if (glyph[row*font.stride+col/8] & (0x80>>(col%8)))
                    rect(x+(int)(col*scale),y+(int)(row*scale),(int)scale,(int)scale,color);
    }
}
static int preview(const char *path) {
    FILE *out=fopen(path,"wb"); if (!out) return 0;
    fprintf(out,"P6\n640 480\n255\n");
    for (size_t i=0;i<640*480;++i) {
        unsigned char pixel[3]={(unsigned char)(canvas[i]>>16),(unsigned char)(canvas[i]>>8),(unsigned char)canvas[i]};
        if (fwrite(pixel,1,3,out)!=3) { fclose(out); return 0; }
    }
    return fclose(out)==0;
}
#ifdef __linux__
static uint32_t channel(unsigned color,struct fb_bitfield field) {
    if (!field.length) return 0;
    return ((color*((1u<<field.length)-1u)+127u)/255u)<<field.offset;
}
static int framebuffer(void) {
    int fd=open("/dev/fb0",O_WRONLY|O_CLOEXEC); if (fd<0) return 0;
    struct fb_fix_screeninfo fixed; struct fb_var_screeninfo var;
    if (ioctl(fd,FBIOGET_FSCREENINFO,&fixed) || ioctl(fd,FBIOGET_VSCREENINFO,&var) ||
        fixed.type!=FB_TYPE_PACKED_PIXELS ||
        (fixed.visual!=FB_VISUAL_TRUECOLOR && fixed.visual!=FB_VISUAL_DIRECTCOLOR) ||
        (var.bits_per_pixel!=16 && var.bits_per_pixel!=32) || !((var.xres==640 && var.yres==480) || (var.xres==320 && var.yres==480)) ||
        !fixed.smem_len || fixed.smem_len>64u*1024u*1024u ||
        fixed.line_length<var.xres*(var.bits_per_pixel/8) ||
        (uint64_t)fixed.line_length*var.yres>fixed.smem_len) { close(fd); return 0; }
    struct fb_bitfield fields[]={var.red,var.green,var.blue,var.transp};
    for (size_t i=0;i<4;++i)
        if (fields[i].length>8 || fields[i].offset+fields[i].length>var.bits_per_pixel || fields[i].msb_right) {
            close(fd); return 0;
        }
    unsigned char *pixels=calloc(1,fixed.smem_len); if (!pixels) { close(fd); return 0; }
    unsigned bytes=var.bits_per_pixel/8;
    // Repeat the visible surface for framebuffer pages; fbdev write, rather than
    // mmap, updates the RK3326 boot buffer correctly during display handoff.
    for (size_t page=0;page+(size_t)fixed.line_length*var.yres<=fixed.smem_len;page+=(size_t)fixed.line_length*var.yres)
        for (unsigned y=0;y<var.yres;++y) for (unsigned x=0;x<var.xres;++x) {
            /* RG351P/M: the landscape UI is scanned out rotated 270 degrees,
             * matching AmberELEC fbcon and SDL KMSDRM orientation. */
            unsigned sx=var.xres==320?639-y*640/var.yres:x;
            unsigned sy=var.xres==320?x*480/var.xres:y;
            uint32_t rgb=canvas[sy*640+sx];
            uint32_t packed=channel((rgb>>16)&255,var.red)|channel((rgb>>8)&255,var.green)|
                            channel(rgb&255,var.blue)|channel(255,var.transp);
            memcpy(pixels+page+(size_t)y*fixed.line_length+x*bytes,&packed,bytes);
        }
    size_t done=0;
    while (done<fixed.smem_len) {
        ssize_t n=write(fd,pixels+done,fixed.smem_len-done);
        if (n<0 && errno==EINTR) continue;
        if (n<=0) break;
        done+=(size_t)n;
    }
    free(pixels); close(fd); return done==fixed.smem_len;
}
#endif
int main(int argc,char **argv) {
    const char *root="", *output=NULL; int first=1;
    if (argc>=5 && !strcmp(argv[1],"--preview")) { root=argv[2]; output=argv[3]; first=4; }
    else if (argc>=4 && !strcmp(argv[1],"--root")) { root=argv[2]; first=3; }
    if (argc-first<2 || argc-first>3) {
        fprintf(stderr,"Usage: %s [--root ROOT | --preview ROOT OUT.ppm] PERCENT|- STAGE [DETAIL]\n",argv[0]); return 2;
    }
    int working=!strcmp(argv[first],"-");
    char *end=NULL; errno=0; long percent=working?0:strtol(argv[first],&end,10);
    if (errno || (!working && (!*argv[first] || *end || percent<0 || percent>100)) || !load_font(root)) return 1;
    char version[100]="Unknown", target[100]="Unknown", arch[100]="Unknown", expected[100]="", detected[100]="Unknown";
    read_field(root,"/etc/os-release","VERSION",version,sizeof version);
    read_field(root,"/usr/share/retrorun-os/image-info","target",target,sizeof target);
    read_field(root,"/usr/share/retrorun-os/image-info","architecture",arch,sizeof arch);
    read_field(root,"/usr/share/retrorun-os/image-info","model",expected,sizeof expected);
    char kind[80]="Unknown", profile[80]="Unknown";
    read_field(root,"/usr/share/retrorun-os/image-info","kind",kind,sizeof kind);
    read_field(root,"/usr/share/retrorun-os/image-info","profile",profile,sizeof profile);
    char model_path[1024];
    if (!path_for(model_path,sizeof model_path,output?root:"","/proc/device-tree/model")) return 1;
    FILE *model=fopen(model_path,"rb");
    if (model) { size_t n=fread(detected,1,sizeof detected-1,model); detected[n]=0; fclose(model); }
    int match=*expected && !strcmp(expected,detected);
    const uint32_t white=0xeeeeee, gray=0xaaaaaa;
    char line[240];
    rect(0,0,640,480,0x080808);
    text(28,22,"RetroRun",2,white); text(28+9*(int)font.width*2,22,"OS",2,white);
    text(28,76,"FIRST START",1,white);
    snprintf(line,sizeof line,"Version: %s",version); text(28,116,line,1,white);
    snprintf(line,sizeof line,"Detected: %s",detected); text(28,148,line,1,white);
    snprintf(line,sizeof line,"Image: %s / %s",target,arch); text(28,180,line,1,white);
    snprintf(line,sizeof line,"Type: %s / %s",kind,profile); text(28,212,line,1,gray);
    text(28,244,match?"Device match: CONFIRMED":"Device match: NOT CONFIRMED",1,white);
    rect(28,284,584,1,0x444444);
    text(28,302,argv[first+1],1,white);
    if (argc-first==3) text(28,334,argv[first+2],1,gray);
    rect(28,380,584,16,0x303030); rect(28,380,(int)(584*percent/100),16,white);
    if (working) snprintf(line,sizeof line,"Working - please wait");
    else snprintf(line,sizeof line,"Setup stages: %ld%%",percent);
    text(28,408,line,1,white);
    text(28,442,match?"Keep power connected during setup.":"Check the image target before continuing.",1,gray);
    if (output) return preview(output)?0:1;
#ifdef __linux__
    return framebuffer()?0:1;
#else
    fprintf(stderr,"Framebuffer output is Linux-only; use --preview.\n"); return 1;
#endif
}
