#ifndef RETRORUN_SPLASH_H
#define RETRORUN_SPLASH_H
#include <stdint.h>

struct rr_splash_rect { long x, y, width, height; };
static struct rr_splash_rect rr_splash_layout(long sw, long sh, long iw, long ih)
{
    struct rr_splash_rect r = {0};
    if (sw < 1 || sh < 1 || iw < 1 || ih < 1) return r;
    r.x = r.y = sh / 40;
    if (r.x < 8) r.x = r.y = 8;
    if (2 * r.x >= sw || 2 * r.y >= sh) r.x = r.y = 0;
    r.height = sh / 4;
    if (r.height < 1) r.height = 1;
    r.width = iw * r.height / ih;
    if (r.width > sw - 2 * r.x) {
        r.width = sw - 2 * r.x;
        r.height = ih * r.width / iw;
    }
    return r;
}

/* White logo on black scanout. Preserve the source alpha as coverage; RGB
 * residue in nearly transparent source pixels must not create coloured noise. */
static uint32_t rr_splash_white(uint32_t rgba)
{
    uint32_t a = rgba >> 24;
    return 0xff000000u | (a << 16) | (a << 8) | a;
}
#endif
