/* Simulate wall-clock jumps in this process only; never change device time. */
#include <SDL.h>
#include <sys/time.h>
#include <time.h>
#include <stdio.h>
#include <stdint.h>
static int64_t shift_seconds=0;
int gettimeofday(struct timeval* tv,void* zone){
    (void)zone;struct timespec now;if(clock_gettime(CLOCK_REALTIME,&now))return -1;
    tv->tv_sec=now.tv_sec+shift_seconds;tv->tv_usec=now.tv_nsec/1000;return 0;
}
int main(void){
    if(SDL_Init(SDL_INIT_TIMER)){fprintf(stderr,"%s\n",SDL_GetError());return 1;}
    const Uint32 start=SDL_GetTicks();shift_seconds=6*3600;
    const Uint32 forward=SDL_GetTicks();shift_seconds=-6*3600;
    const Uint32 backward=SDL_GetTicks();shift_seconds=0;SDL_Delay(20);
    const Uint32 finish=SDL_GetTicks();
    printf("start=%u forward_delta=%u backward_delta=%u elapsed=%u\n",start,forward-start,backward-forward,finish-start);
    const int success=(forward-start)<1000 && (backward-forward)<1000 && finish-start>=10 && finish-start<1000;
    SDL_Quit();puts(success?"MONOTONIC_PASS":"WALL_CLOCK_DEPENDENT_FAIL");return success?0:2;
}
