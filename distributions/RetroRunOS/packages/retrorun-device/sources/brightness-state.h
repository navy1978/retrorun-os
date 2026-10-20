// SPDX-License-Identifier: GPL-2.0-or-later
#ifndef RETRORUN_BRIGHTNESS_STATE_H
#define RETRORUN_BRIGHTNESS_STATE_H
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/stat.h>

// Same bounded integer-percentage file used by the portable launcher backend.
// Restore only on hardware-service startup, never on launcher/game return.
static int brightness_load(const char *path) {
    FILE *file=fopen(path,"r");if(!file)return -1;
    char text[32],*end=NULL;int value=-1;
    if(fgets(text,sizeof(text),file) && !ferror(file)) {
        errno=0;long number=strtol(text,&end,10);
        while(end && (*end==' ' || *end=='\n' || *end=='\r' || *end=='\t'))++end;
        if(!errno && end!=text && end && !*end && number>=1 && number<=100 && fgetc(file)==EOF)
            value=(int)number;
    }
    fclose(file);return value;
}
static int brightness_save(const char *path,int value) {
    if(value<1 || value>100)return -1;
    if(brightness_load(path)==value)return 0;
    char temporary[512];
    if(snprintf(temporary,sizeof(temporary),"%s.XXXXXX",path)>=(int)sizeof(temporary))return -1;
    int fd=mkstemp(temporary);if(fd<0)return -1;
    char text[16];int length=snprintf(text,sizeof(text),"%d\n",value);
    int ok=write(fd,text,(size_t)length)==length && fsync(fd)==0;
    if(close(fd)!=0)ok=0;
    if(ok && rename(temporary,path)==0)return 0;
    unlink(temporary);return -1;
}
#endif
