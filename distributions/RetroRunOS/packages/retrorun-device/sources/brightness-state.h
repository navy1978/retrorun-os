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
static int bounded_state_load(const char *path,int minimum,int maximum) {
    FILE *file=fopen(path,"r");if(!file)return -1;
    char text[32],*end=NULL;int value=-1;
    if(fgets(text,sizeof(text),file) && !ferror(file)) {
        errno=0;long number=strtol(text,&end,10);
        while(end && (*end==' ' || *end=='\n' || *end=='\r' || *end=='\t'))++end;
        if(!errno && end!=text && end && !*end && number>=minimum && number<=maximum && fgetc(file)==EOF)
            value=(int)number;
    }
    fclose(file);return value;
}
static int bounded_state_save(const char *path,int value,int minimum,int maximum) {
    if(value<minimum || value>maximum)return -1;
    if(bounded_state_load(path,minimum,maximum)==value)return 0;
    char temporary[512];
    if(snprintf(temporary,sizeof(temporary),"%s.XXXXXX",path)>=(int)sizeof(temporary))return -1;
    int fd=mkstemp(temporary);if(fd<0)return -1;
    char text[16];int length=snprintf(text,sizeof(text),"%d\n",value);
    int ok=write(fd,text,(size_t)length)==length && fsync(fd)==0;
    if(close(fd)!=0)ok=0;
    if(ok && rename(temporary,path)==0)return 0;
    unlink(temporary);return -1;
}
static int brightness_load(const char *path) { return bounded_state_load(path,1,100); }
static int brightness_save(const char *path,int value) { return bounded_state_save(path,value,1,100); }
#endif
