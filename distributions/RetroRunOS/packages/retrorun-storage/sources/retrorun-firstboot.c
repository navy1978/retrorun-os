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
#include <linux/kd.h>
#include <sys/ioctl.h>
#endif

struct font { unsigned width, height, stride, bytes; const unsigned char *glyphs; };
static unsigned char font_data[65536];
static uint32_t canvas[640 * 480];
static unsigned canvas_width=640, canvas_height=480;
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
    for (int row=y;row<y+height && row<(int)canvas_height;++row)
        for (int col=x;col<x+width && col<(int)canvas_width;++col)
            if (row>=0 && col>=0) canvas[row*canvas_width+col]=color;
}
static void text(int x,int y,const char *s,unsigned scale,uint32_t color) {
    for (;*s && x+(int)(font.width*scale)<=(int)canvas_width-28;++s,x+=(int)(font.width*scale)) {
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
    fprintf(out,"P6\n%u %u\n255\n",canvas_width,canvas_height);
    for (size_t i=0;i<(size_t)canvas_width*canvas_height;++i) {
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
        (var.bits_per_pixel!=16 && var.bits_per_pixel!=32) ||
        !((var.xres==640 && var.yres==480) || (var.xres==320 && var.yres==480) ||
          (var.xres==960 && var.yres==544) || (var.xres==480 && var.yres==640) ||
          (var.xres==1152 && var.yres==1920) || (var.xres==1920 && var.yres==1152)) ||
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
            unsigned sx=var.xres==320?canvas_width-1-y*canvas_width/var.yres:x;
            unsigned sy=var.xres==320?x*canvas_height/var.xres:y;
            if (var.xres==480 && var.yres==640) {
                sx=y;
                sy=canvas_height-1-x;
            }
            uint32_t rgb=0x080808;
            if (var.xres==960 || var.xres>=1152) {
                // Fit wide panels without stretching. The RG552 framebuffer
                // can be native portrait even though the UI is landscape.
                const int rotated=var.xres==1152;
                const unsigned output_width=rotated?var.yres:var.xres;
                const unsigned output_height=rotated?var.xres:var.yres;
                const unsigned dx=rotated?output_width-1-y:x;
                const unsigned dy=rotated?x:y;
                const unsigned width=canvas_width*output_height/canvas_height;
                const unsigned left=(output_width-width)/2;
                if (dx>=left && dx<left+width)
                    rgb=canvas[(dy*canvas_height/output_height)*canvas_width+(dx-left)*canvas_width/width];
            } else rgb=canvas[sy*canvas_width+sx];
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
static int present(const char *output) {
    if (output) return preview(output)?0:1;
#ifdef __linux__
    return framebuffer()?0:1;
#else
    fprintf(stderr,"Framebuffer output is Linux-only; use --preview.\n"); return 1;
#endif
}
static double read_seconds(const char *root,const char *suffix) {
    char path[1024];
    if (!path_for(path,sizeof path,root,suffix)) return -1;
    FILE *input=fopen(path,"r");
    if (!input) return -1;
    double seconds;
    const int valid=fscanf(input,"%lf",&seconds)==1 && seconds>=0 && seconds<=1e9;
    fclose(input);
    return valid?seconds:-1;
}

static int boot_status(const char *root,const char *output,const char *value,const char *stage,int dim,int updating,int boot_log) {
    char *end=NULL;
    errno=0;
    long percent=strtol(value,&end,10);
    if (errno || !*value || *end || percent<0 || percent>100 || !load_font(root)) return 1;
    char model[100]="", model_path[1024], path[1024];
    if (path_for(model_path,sizeof model_path,output?root:"","/proc/device-tree/model")) {
        FILE *input=fopen(model_path,"rb");
        if (input) { size_t n=fread(model,1,sizeof model-1,input); model[n]=0; fclose(input); }
    }
    if (boot_log) {
        const int left=28, bar=(int)canvas_width-2*left;
        rect(0,0,canvas_width,canvas_height,0x080808);
        text(left,24,"STARTING RETRORUN OS",2,0xeeeeee);
        text(left,75,stage,1,0xeeeeee);
        rect(left,108,bar,12,0x303030);
        rect(left,108,(int)(bar*percent/100),12,0xeeeeee);
        char label[32];
        snprintf(label,sizeof label,"Startup progress: %ld%%",percent);
        text(left,136,label,1,0xeeeeee);
        rect(left,278,bar,1,0x444444);
        text(left,292,"BOOT LOG",1,0xaaaaaa);
        char entries[6][80] = {{0}};
        unsigned count=0;
        if (path_for(path,sizeof path,output?root:"","/dev/.retrorun-boot-log")) {
            FILE *log=fopen(path,"r");
            if (log) {
                char line[512];
                while (fgets(line,sizeof line,log)) {
                    const unsigned limit=canvas_width>2*left
                        ? ((canvas_width-2*left)/(font.width+1)) : 0;
                    unsigned length=0;
                    while (length<limit && length<sizeof entries[0]-1 &&
                           line[length] && line[length]!='\n') {
                        const unsigned c=(unsigned char)line[length];
                        entries[count%6][length++]=(c>=32 && c<127)?(char)c:' ';
                    }
                    entries[count%6][length]=0;
                    ++count;
                }
                fclose(log);
            }
        }
        const unsigned first=count>6?count-6:0;
        for (unsigned index=first;index<count;++index)
            text(left,320+(int)(index-first)*24,entries[index%6],1,0xeeeeee);
        return present(output);
    }
    const int compact=!strcmp(model,"Anbernic RG351P") || !strcmp(model,"Anbernic RG351M");
    if (compact) { canvas_width=480; canvas_height=320; }
    const uint32_t white=0xeeeeee, gray=0xaaaaaa;
    const int left=compact?16:28, bar=(int)canvas_width-2*left;
    rect(0,0,canvas_width,canvas_height,0x080808);
    unsigned char logo[300*100];
    int has_logo=0;
    if (path_for(path,sizeof path,root,"/usr/share/retrorun-os/update-logo.gray")) {
        FILE *input=fopen(path,"rb");
        if (input) { has_logo=fread(logo,1,sizeof logo,input)==sizeof logo; fclose(input); }
    }
    if (has_logo) {
        const int width=compact?240:300, height=width/3;
        for (int y=0;y<height;++y) for (int x=0;x<width;++x) {
            unsigned alpha=logo[(y*100/height)*300+x*300/width];
            unsigned shade=8+(230*alpha+127)/255;
            canvas[(y+(compact?10:20))*canvas_width+left+x]=shade*0x010101u;
        }
    } else text(left,compact?12:22,"RetroRun OS",2,white);
    text(left,compact?106:148,updating?"SYSTEM UPDATE":"STARTING RETRORUN OS",1,dim?0x777777:white);
    rect(left,compact?141:199,bar,1,0x444444);
    text(left,compact?164:238,stage,1,white);
    rect(left,compact?212:302,bar,compact?12:16,0x303030);
    rect(left,compact?212:302,(int)(bar*percent/100),compact?12:16,white);
    char progress[64];
    snprintf(progress,sizeof progress,"%s progress: %ld%%",updating?"Update":"Startup",percent);
    text(left,compact?237:334,progress,1,white);
    const char *clock_root=output?root:"";
    if (updating) {
        const double now=read_seconds(clock_root,"/proc/uptime");
        const double started=read_seconds(clock_root,"/dev/.retrorun-update-start");
        if (started>=0 && now>=started) {
            snprintf(progress,sizeof progress,"Elapsed: %lu s",(unsigned long)(now-started));
            text(left,compact?257:368,progress,1,gray);
        }
    }
    if (updating) text(left,compact?282:414,"Keep power connected during the update.",1,gray);
    else {
        const char *info_root=(!*root && access("/sysroot/etc/os-release",R_OK)==0)?"/sysroot":root;
        char version[32]="", build[32]="";
        read_field(info_root,"/etc/os-release","VERSION",version,sizeof version);
        read_field(info_root,"/etc/os-release","BUILD_ID",build,sizeof build);
        if (*version) {
            snprintf(progress,sizeof progress,"Version: %s  (%.7s)",version,build);
            text(left,compact?282:414,progress,1,gray);
        }
        if (*model) text(left,compact?300:442,model,1,gray);
    }
    return present(output);
}

#ifdef __linux__
static int console_mode(const char *restore)
{
    int fd = open("/dev/tty0", O_RDWR | O_NOCTTY | O_CLOEXEC);
    if (fd < 0)
        return 1;

    int previous;
    int result = 1;
    if (restore) {
        if (!strcmp(restore, "0") || !strcmp(restore, "1"))
            result = ioctl(fd, KDSETMODE, *restore == '0' ? KD_TEXT : KD_GRAPHICS) < 0;
    } else if (ioctl(fd, KDGETMODE, &previous) == 0 &&
               (previous == KD_TEXT || previous == KD_GRAPHICS) &&
               ioctl(fd, KDSETMODE, KD_GRAPHICS) == 0) {
        printf("%d\n", previous);
        result = 0;
    }
    close(fd);
    return result;
}
#endif

int main(int argc,char **argv) {
#ifdef __linux__
    if (argc == 2 && !strcmp(argv[1], "--console-graphics"))
        return console_mode(NULL);
    if (argc == 3 && !strcmp(argv[1], "--console-restore"))
        return console_mode(argv[2]);
#endif
    const char *root="", *output=NULL; int first=1;
    if (argc>=5 && !strcmp(argv[1],"--preview")) { root=argv[2]; output=argv[3]; first=4; }
    else if (argc>=4 && !strcmp(argv[1],"--root")) { root=argv[2]; first=3; }
    if (argc-first<2 || argc-first>3) {
        fprintf(stderr,"Usage: %s [--root ROOT | --preview ROOT OUT.ppm] PERCENT|- STAGE [DETAIL] | --loading MESSAGE | --update PERCENT STAGE | --boot PERCENT STAGE\n",argv[0]); return 2;
    }
    if (!strcmp(argv[first],"--boot-log") || !strcmp(argv[first],"--boot") ||
        !strcmp(argv[first],"--update") || !strcmp(argv[first],"--update-pulse"))
        return argc-first==3 ? boot_status(root,output,argv[first+1],argv[first+2],
                                           !strcmp(argv[first],"--update-pulse"),!strncmp(argv[first],"--update",8),
                                           !strcmp(argv[first],"--boot-log")) : 2;
    if (!strcmp(argv[first], "--loading")) {
        if (argc-first != 2 || !load_font(root)) return 1;
        char model[100] = "";
        read_field(root, "/usr/share/retrorun-os/image-info", "model", model, sizeof model);
        if (!strcmp(model, "Anbernic RG351P")) {
            canvas_width = 480;
            canvas_height = 320;
        }
        const char *message = argv[first+1];
        const int width = (int)canvas_width;
        const size_t columns = (width - 56) / (font.width * 2);
        if (strlen(message) > columns) return 1;
        rect(0, 0, width, (int)canvas_height, 0x080808);
        text((width - (int)(strlen(message) * font.width * 2)) / 2,
             (int)canvas_height / 2 - (int)font.height, message, 2, 0xeeeeee);
        return present(output);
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
    const int compact=!strcmp(expected,"Anbernic RG351P");
    if(compact){canvas_width=480;canvas_height=320;}
    char extra_models[256]="", model_token[104], model_list[260];
    read_field(root,"/usr/share/retrorun-os/image-info","extra_models",extra_models,sizeof extra_models);
    snprintf(model_token,sizeof model_token,"|%s|",detected);
    snprintf(model_list,sizeof model_list,"|%s|",extra_models);
    int match=*detected && ((!strcmp(expected,detected) && *expected) || strstr(model_list,model_token));
    const uint32_t white=0xeeeeee, gray=0xaaaaaa;
    char line[240];
    const int left=compact?16:28, right=(int)canvas_width-left, bar=right-left;
    const int title=compact?12:22, subtitle=compact?52:76;
    const int metadata=compact?78:116, step=compact?20:32;
    const int divider=compact?182:284, stage=compact?194:302, detail=compact?216:334;
    const int progress=compact?244:380, percent_y=compact?268:408, footer=compact?296:442;
    rect(0,0,canvas_width,canvas_height,0x080808);
    text(left,title,"RetroRun",2,white); text(left+9*(int)font.width*2,title,"OS",2,white);
    text(left,subtitle,"FIRST START",1,white);
    snprintf(line,sizeof line,"Version: %s",version); text(left,metadata,line,1,white);
    snprintf(line,sizeof line,"Detected: %s",detected); text(left,metadata+step,line,1,white);
    snprintf(line,sizeof line,"Image: %s / %s",target,arch); text(left,metadata+step*2,line,1,white);
    snprintf(line,sizeof line,"Type: %s / %s",kind,profile); text(left,metadata+step*3,line,1,gray);
    text(left,metadata+step*4,match?"Device match: CONFIRMED":"Device match: NOT CONFIRMED",1,white);
    rect(left,divider,bar,1,0x444444);
    text(left,stage,argv[first+1],1,white);
    if (argc-first==3) text(left,detail,argv[first+2],1,gray);
    rect(left,progress,bar,compact?12:16,0x303030); rect(left,progress,(int)(bar*percent/100),compact?12:16,white);
    if (working) snprintf(line,sizeof line,"Working - please wait");
    else snprintf(line,sizeof line,"Setup stages: %ld%%",percent);
    text(left,percent_y,line,1,white);
    text(left,footer,match?"Keep power connected during setup.":"Check the image target before continuing.",1,gray);
    return present(output);
}
