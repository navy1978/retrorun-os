// SPDX-License-Identifier: GPL-2.0-or-later
#define _POSIX_C_SOURCE 200809L
#include <alsa/asoundlib.h>
#include <dirent.h>
#include <stddef.h>
#include <fcntl.h>
#include <linux/input.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/inotify.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <time.h>
#include <unistd.h>
#include "brightness-state.h"

static volatile sig_atomic_t stopping;
static snd_mixer_t *mixer;
static snd_mixer_elem_t *volume, *route;
static long volume_min, volume_max, volume_save_after;
static const char audio_master_state[]="/storage/.config/retrorun-launcher/audio-master.state";
static const char audio_audible_state[]="/storage/.config/retrorun-launcher/audio-volume.state";
static int fn_pressed, headphones, wheel_device, vertical_device, rg35_device, d007_device, rk817_device, rg552_device;
static int volume_socket = -1;
static void stop(int sig) { (void)sig; stopping = 1; }
static long read_number(const char *path, long fallback) {
    FILE *f = fopen(path, "r"); long value = fallback;
    if (f) { if (fscanf(f, "%ld", &value) != 1) value = fallback; fclose(f); }
    return value;
}
static void write_number(const char *path, long value) {
    FILE *f = fopen(path, "w"); if (f) { fprintf(f, "%ld\n", value); fclose(f); }
}
static long milliseconds(void) {
    struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1000L + t.tv_nsec / 1000000L;
}
static const char *motor_path="/sys/class/pwm/pwmchip0/pwm0/duty_cycle";
static int motor_socket=-1;
static long motor_until=0;
static void motor_stop(void){if(motor_socket>=0)write_number(motor_path,1000000);motor_until=0;}
static void motor_tick(long now){if(motor_until && now>=motor_until)motor_stop();}
static void motor_init(void){
    if(!wheel_device || read_number("/sys/class/pwm/pwmchip0/pwm0/period",0)!=1000000 || read_number("/sys/class/pwm/pwmchip0/pwm0/enable",0)!=1)return;
    char polarity[32]={0};FILE *file=fopen("/sys/class/pwm/pwmchip0/pwm0/polarity","r");
    if(!file)return;
    fscanf(file,"%31s",polarity);fclose(file);
    if(strcmp(polarity,"inversed"))return;
    int test=open(motor_path,O_WRONLY|O_CLOEXEC);if(test<0)return;close(test);
    struct sockaddr_un address={.sun_family=AF_UNIX};const char *endpoint="retrorun-pwm-rumble";
    memcpy(address.sun_path+1,endpoint,strlen(endpoint));
    motor_socket=socket(AF_UNIX,SOCK_DGRAM|SOCK_NONBLOCK|SOCK_CLOEXEC,0);
    if(motor_socket<0)return;
    if(bind(motor_socket,(struct sockaddr*)&address,offsetof(struct sockaddr_un,sun_path)+1+strlen(endpoint))<0){close(motor_socket);motor_socket=-1;return;}
    motor_stop();fprintf(stderr,"P/M PWM rumble available\n");
}
static void motor_commands(void){
    for(int i=0;i<16;++i){
        char message[64]={0},extra=0;ssize_t size=recv(motor_socket,message,sizeof(message)-1,MSG_DONTWAIT|MSG_TRUNC);
        if(size<0)break;
        if(size==0 || size>=(ssize_t)sizeof(message) || strlen(message)!=(size_t)size)continue;
        unsigned duration=0,strength=0;
        if(sscanf(message,"RRPWM1 %u %u %c",&duration,&strength,&extra)!=2 || duration>1000 || strength>65535)continue;
        if(!duration || !strength){motor_stop();continue;}
        write_number(motor_path,1000000-(long)(900000ULL*strength/65535));motor_until=milliseconds()+duration;
    }
}
static int volume_percent(long value) {
    long percent = ((value-volume_min)*100+(volume_max-volume_min)/2)/(volume_max-volume_min);
    if (percent < 0) percent = 0;
    if (percent > 100) percent = 100;
    return (int)percent;
}
static void publish_volume(long value, int at_limit) {
    if (volume_max <= volume_min) return;
    const int percent=volume_percent(value);
    if (volume_socket < 0) volume_socket = socket(AF_UNIX, SOCK_DGRAM|SOCK_NONBLOCK|SOCK_CLOEXEC, 0);
    if (volume_socket < 0) return;
    struct sockaddr_un address = {.sun_family = AF_UNIX};
    snprintf(address.sun_path, sizeof(address.sun_path), "/run/retrorun-launcher/volume.sock");
    char message[64];
    int length = snprintf(message, sizeof(message), "RRV1 %d %lld%s", percent, (long long)milliseconds(), at_limit ? " !" : "");
    // Notification only: no receiver during gameplay is normal. Never wait/retry
    // or write persistent state for key repeat; ALSA remains the source of truth.
    sendto(volume_socket, message, (size_t)length, MSG_DONTWAIT|MSG_NOSIGNAL,
           (struct sockaddr *)&address, sizeof(address));
}
static int headphone_inserted(int value) {
    // RG351V and RG35 jack switches report the opposite polarity.
    return (value != 0) ^ (vertical_device || rg35_device);
}
static void audio_route(int headphones) {
    if (d007_device) write_number("/sys/class/gpio/gpio11/value", !headphones);
    if (!route || !snd_mixer_selem_is_enumerated(route)) return;
    // P/M speakers use the headphone DAC path through their analog output
    // circuitry. Selecting the codec's class-D SPK path makes them very quiet
    // instead of using that stereo path. MP and other boards keep their SPK route.
    const char *wanted = d007_device ? "SPK_HP" : (wheel_device || headphones) ? "HP" : "SPK";
    int items = snd_mixer_selem_get_enum_items(route);
    for (int i = 0; i < items; ++i) {
        char name[64];
        if (snd_mixer_selem_get_enum_item_name(route, i, sizeof(name), name) == 0 && !strcmp(name, wanted)) {
            unsigned current;
            if (snd_mixer_selem_get_enum_item(route, SND_MIXER_SCHN_FRONT_LEFT, &current) == 0 &&
                current == (unsigned)i) break;

            // RK817 writes a route-specific default into the DAC during this
            // operation. Preserve the current level, including mute.
            long gain;
            const int preserve = (rk817_device || rg552_device) && volume && volume_max > volume_min &&
                snd_mixer_handle_events(mixer) >= 0 &&
                snd_mixer_selem_get_playback_volume(volume, SND_MIXER_SCHN_FRONT_LEFT, &gain) == 0;
            if (snd_mixer_selem_set_enum_item(route, SND_MIXER_SCHN_FRONT_LEFT, i) >= 0 && preserve) {
                if (gain < volume_min) gain = volume_min;
                if (gain > volume_max) gain = volume_max;
                snd_mixer_selem_set_playback_volume_all(volume, gain);
            }
            break;
        }
    }
}
static void save_volume(void) {
    volume_save_after=0;
    long gain;
    if(!volume || volume_max<=volume_min || snd_mixer_handle_events(mixer)<0 ||
       snd_mixer_selem_get_playback_volume(volume,SND_MIXER_SCHN_FRONT_LEFT,&gain)<0)return;
    const int range=(int)(volume_max-volume_min);
    int failed=bounded_state_save(audio_master_state,volume_percent(gain),0,100)<0;
    if(gain>volume_min && bounded_state_save(audio_audible_state,(int)(gain-volume_min),1,range)<0)failed=1;
    if(failed)fprintf(stderr,"Cannot persist audio volume\n");
}
static void close_audio(void) {
    if (mixer) snd_mixer_close(mixer);
    mixer = NULL;
    route = NULL;
    volume = NULL;
}
static void init_audio(void) {
    if (snd_mixer_open(&mixer, 0) < 0) return;
    if (snd_mixer_attach(mixer, "default") < 0 || snd_mixer_selem_register(mixer, NULL, NULL) < 0 || snd_mixer_load(mixer) < 0) {
        close_audio();
        return;
    }
    const int dac_device = rk817_device || rg552_device;
    const char *names[] = {dac_device ? "DAC" : "Playback", "Master", "Headphone", "Speaker", "PCM"};
    const size_t count = dac_device ? sizeof(names)/sizeof(names[0]) : 1;
    for (size_t i = 0; i < count && !volume; ++i) {
        for (snd_mixer_elem_t *e = snd_mixer_first_elem(mixer); e; e = snd_mixer_elem_next(e)) {
            if (snd_mixer_selem_is_active(e) && snd_mixer_selem_has_playback_volume(e) &&
                !strcmp(snd_mixer_selem_get_name(e), names[i])) {
                volume = e;
                break;
            }
        }
    }
    for (snd_mixer_elem_t *e = snd_mixer_first_elem(mixer); e; e = snd_mixer_elem_next(e)) {
        if (!strcmp(snd_mixer_selem_get_name(e), "Playback Path")) route = e;
    }
    if (!volume) {
        audio_route(headphones);
        close_audio(); // ALSA can register the controls after the device unit starts.
        return;
    }
    volume_min = volume_max = 0;
    audio_route(headphones);
    snd_mixer_selem_get_playback_volume_range(volume, &volume_min, &volume_max);
    if (rk817_device && volume_max == 255 && !strcmp(snd_mixer_selem_get_name(volume), "DAC"))
        volume_max = 252;
    const long range = volume_max-volume_min;
    if (range <= 0) {
        close_audio();
        return;
    }
    const int master=bounded_state_load(audio_master_state,0,100);
    long level=(range*(master>=0?master:90)+50)/100;
    if(master<0){
        const int remembered=bounded_state_load(audio_audible_state,1,(int)range);
        if(remembered>0)level=remembered;
    }
    if (snd_mixer_selem_set_playback_volume_all(volume, volume_min + level) < 0)
        close_audio();
}
static void adjust(int direction) {
    if (fn_pressed) {
        const char *path = "/sys/class/backlight/backlight/brightness";
        long max = read_number("/sys/class/backlight/backlight/max_brightness", 100);
        long value = read_number(path, max*70/100) + direction*(max/25+1);
        if (value < 2) value = 2;
        if (value > max) value = max;
        write_number(path, value);
    } else if (volume) {
        long value = volume_min;
        snd_mixer_handle_events(mixer);
        if (snd_mixer_selem_get_playback_volume(volume, SND_MIXER_SCHN_FRONT_LEFT, &value) < 0) return;
        if ((direction < 0 && value <= volume_min) || (direction > 0 && value >= volume_max)) {
            publish_volume(value, 1);
            return;
        }
        value += direction*((volume_max-volume_min)/50+1);
        if (value < volume_min) value = volume_min;
        if (value > volume_max) value = volume_max;
        if (snd_mixer_selem_set_playback_volume_all(volume, value) == 0) {
            snd_mixer_handle_events(mixer);
            if (snd_mixer_selem_get_playback_volume(volume, SND_MIXER_SCHN_FRONT_LEFT, &value) == 0) {
                publish_volume(value, 0);
                volume_save_after=milliseconds()+350;
            }
        }
    }
}
static int inputs(struct pollfd *fds) {
    DIR *dir = opendir("/dev/input"); struct dirent *e; int count = 0;
    if (!dir) return 0;
    while ((e = readdir(dir)) && count < 8) {
        if (strncmp(e->d_name, "event", 5)) continue;
        char path[256], name[128] = {0};
        snprintf(path, sizeof(path), "/dev/input/%.200s", e->d_name);
        int fd = open(path, O_RDONLY|O_NONBLOCK|O_CLOEXEC);
        if (fd < 0) continue;
        ioctl(fd, EVIOCGNAME(sizeof(name)), name);
        unsigned long sw = 0;
        ioctl(fd, EVIOCGBIT(EV_SW, sizeof(sw)), &sw);
        // P/M shoulders and the V's Fn key can arrive on the USB
        // controller, while the V volume keys arrive on rg351-keys.
        const int osh_controller = (wheel_device || vertical_device) &&
            !strcmp(name, "OpenSimHardware OSH PB Controller");
        if (strstr(name, "rg351") || strstr(name, "GO-Super") || osh_controller ||
            (rk817_device && !strcmp(name, "gpio-keys")) ||
            (rg552_device && !strcmp(name, "volume-keys")) ||
            (sw & (1UL << SW_HEADPHONE_INSERT))) {
            fds[count++] = (struct pollfd){.fd=fd, .events=POLLIN};
            fprintf(stderr, "Monitoring %s (%s)\n", path, name);
            if (sw & (1UL<<SW_HEADPHONE_INSERT)) {
                unsigned long state = 0; ioctl(fd, EVIOCGSW(sizeof(state)), &state);
                headphones = headphone_inserted(!!(state & (1UL<<SW_HEADPHONE_INSERT)));
                audio_route(headphones);
            }
        } else close(fd);
    }
    closedir(dir); return count;
}
static void battery_led(void) {
    long capacity = read_number("/sys/class/power_supply/battery/capacity", 100);
    FILE *f = fopen("/sys/class/gpio/gpio77/direction", "w");
    if (f) { fputs("out\n", f); fclose(f); }
    write_number("/sys/class/gpio/gpio77/value", capacity <= 20 ? 1 : 0);
}
static void brightness_state(int restore) {
    const char *state="/storage/.config/retrorun-device/brightness";
    const char *panel="/sys/class/backlight/backlight/brightness";
    long maximum=read_number("/sys/class/backlight/backlight/max_brightness",0);
    if(maximum<=0 || maximum>1000000)return;
    if(restore) {
        int percent=brightness_load(state);
        if(percent>0)write_number(panel,(maximum*percent+99)/100);
    }else {
        long raw=read_number(panel,-1);
        if(raw<=0 || raw>maximum)return;
        if(mkdir("/storage/.config/retrorun-device",0755)<0 && errno!=EEXIST)return;
        if(brightness_save(state,(int)((raw*100+maximum/2)/maximum))<0)
            fprintf(stderr,"Cannot persist backlight brightness\n");
    }
}
int main(void) {
    signal(SIGTERM, stop); signal(SIGINT, stop);
    FILE *model=fopen("/proc/device-tree/model","r");
    if(model){
        char name[80]={0};
        fread(name,1,sizeof(name)-1,model);fclose(model);
        wheel_device=!strcmp(name,"Anbernic RG351P") || !strcmp(name,"Anbernic RG351M");
        vertical_device=!strcmp(name,"Anbernic RG351V");
        rg35_device=!strcmp(name,"Anbernic RG35");
        rk817_device=!strcmp(name,"Anbernic RG353M") || !strcmp(name,"Anbernic RG353P") ||
                     !strcmp(name,"Anbernic RG353V") || !strcmp(name,"Anbernic RG503");
        rg552_device=!strcmp(name,"Anbernic RG552");
        d007_device=!strcmp(name,"SZDiiER D007 Plus");
    }
    if(d007_device){
        write_number("/sys/class/gpio/export",11);
        FILE *gpio=fopen("/sys/class/gpio/gpio11/direction","w");
        if(gpio){fputs("out\n",gpio);fclose(gpio);}
    }
    motor_init();
    brightness_state(1);
    // The first input enumeration below samples the jack before opening the
    // mixer. Avoid a speculative SPK -> HP switch during every boot.
    struct pollfd fds[10]; int count = 0; long next_led = 0;
    int hotplug = -1;
    while (!stopping) {
        if (hotplug < 0) {
            hotplug = inotify_init1(IN_NONBLOCK|IN_CLOEXEC);
            if (hotplug >= 0 && inotify_add_watch(hotplug, "/dev/input", IN_CREATE|IN_DELETE|IN_MOVED_TO|IN_MOVED_FROM) < 0) {
                close(hotplug); hotplug = -1;
            }
            // Re-enumerate after installing the watch to close the startup race.
            for (int i = 0; i < count; ++i) close(fds[i].fd);
            count = inputs(fds);
        }
        long now = milliseconds();
        motor_tick(now);
        if(volume_save_after && now>=volume_save_after)save_volume();
        if (now >= next_led) { battery_led(); next_led = now+15000; }
        if (!mixer) init_audio();
        int timeout = (int)(next_led-now);
        if ((!count || !mixer || hotplug < 0) && timeout > 1000) timeout = 1000;
        if(motor_until && motor_until-now<timeout)timeout=(int)(motor_until-now);
        if(volume_save_after && volume_save_after-now<timeout)timeout=(int)(volume_save_after-now);
        fds[count+1]=(struct pollfd){.fd=motor_socket,.events=POLLIN};
        fds[count] = (struct pollfd){.fd=hotplug, .events=POLLIN};
        int ready = poll(fds, (nfds_t)count+2, timeout);
        if (ready < 0) continue;
        if(fds[count+1].revents & POLLIN)motor_commands();
        int reconnect = count == 0;
        if (fds[count].revents & POLLIN) {
            char changes[4096];
            while (read(hotplug, changes, sizeof(changes)) > 0) {}
            reconnect = 1;
        }
        for (int i = 0; i < count; ++i) {
            if (fds[i].revents & (POLLHUP|POLLERR)) { reconnect = 1; continue; }
            struct input_event events[16]; ssize_t bytes;
            while ((bytes = read(fds[i].fd, events, sizeof(events))) > 0) {
                for (size_t j = 0; j < (size_t)bytes/sizeof(events[0]); ++j) {
                    struct input_event *event = events+j;
                    if (event->type == EV_KEY && event->code == (wheel_device?BTN_TL2:vertical_device?BTN_TR2:BTN_TRIGGER_HAPPY4)) fn_pressed = event->value != 0;
                    // OSH PB USB button order: b8=L3(code312), b4=L1(308), b5=R1(309).
                    // P/M uses an analogue volume wheel, so reserve L3+shoulders
                    // for brightness, as on AmberELEC. MP's R3+volume is unchanged.
                    if(wheel_device && fn_pressed && event->type==EV_KEY && event->value){
                        if(event->code==BTN_WEST)adjust(-1);
                        if(event->code==BTN_Z)adjust(1);
                    }
                    if (event->type == EV_KEY && event->value && event->code == KEY_VOLUMEUP) adjust(1);
                    if (event->type == EV_KEY && event->value && event->code == KEY_VOLUMEDOWN) adjust(-1);
                    if (event->type == EV_SW && event->code == SW_HEADPHONE_INSERT) {
                        headphones = headphone_inserted(event->value); audio_route(headphones);
                    }
                }
            }
        }
        if (reconnect) {
            for (int i = 0; i < count; ++i) close(fds[i].fd);
            fn_pressed = 0; count = inputs(fds);
        }
    }
    for (int i = 0; i < count; ++i) close(fds[i].fd);
    motor_stop();if(motor_socket>=0)close(motor_socket);
    if (hotplug >= 0) close(hotplug);
    if(volume_save_after)save_volume();
    if (mixer) snd_mixer_close(mixer);
    if (volume_socket >= 0) close(volume_socket);
    brightness_state(0);
    return 0;
}
