// SPDX-License-Identifier: GPL-2.0-or-later
// Offline image probe: image/font decoding and libretro exports, no video or ROM.
#include <SDL.h>
#include <SDL_image.h>
#include <SDL_ttf.h>
#include <dlfcn.h>
#include <stdio.h>
#include "libretro.h"

int main(int argc, char **argv)
{
    if (argc < 5) {
        fprintf(stderr, "Usage: %s logo.png sample.jpg font.ttf core.so [...]\n", argv[0]);
        return 2;
    }
    if (SDL_Init(0) || TTF_Init()) {
        fprintf(stderr, "SDL/TTF initialization: %s\n", SDL_GetError());
        return 1;
    }
    int formats = IMG_INIT_PNG | IMG_INIT_JPG;
    if ((IMG_Init(formats) & formats) != formats) {
        fprintf(stderr, "Image decoders: %s\n", IMG_GetError());
        return 1;
    }
    for (int i = 1; i <= 2; ++i) {
        SDL_Surface *surface = IMG_Load(argv[i]);
        if (!surface) {
            fprintf(stderr, "Image decoding: %s\n", IMG_GetError());
            return 1;
        }
        printf("Decoded image: %dx%d\n", surface->w, surface->h);
        SDL_FreeSurface(surface);
    }
    TTF_Font *font = TTF_OpenFont(argv[3], 20);
    if (!font) {
        fprintf(stderr, "Font loading: %s\n", TTF_GetError());
        return 1;
    }
    SDL_Color white = {255, 255, 255, 255};
    SDL_Surface *text = TTF_RenderUTF8_Blended(font, "RetroRun OS", white);
    if (!text) {
        fprintf(stderr, "Font rendering: %s\n", TTF_GetError());
        TTF_CloseFont(font);
        return 1;
    }
    printf("Rendered font: %dx%d\n", text->w, text->h);
    SDL_FreeSurface(text);
    TTF_CloseFont(font);
    TTF_Quit();
    IMG_Quit();
    SDL_Quit();

    for (int i = 4; i < argc; ++i) {
        void *core = dlopen(argv[i], RTLD_NOW | RTLD_LOCAL);
        if (!core) {
            fprintf(stderr, "Core loading: %s\n", dlerror());
            return 1;
        }
        unsigned (*api)(void) = (unsigned (*)(void))dlsym(core, "retro_api_version");
        void (*get_info)(struct retro_system_info *) =
            (void (*)(struct retro_system_info *))dlsym(core, "retro_get_system_info");
        if (!api || !get_info || api() != RETRO_API_VERSION) {
            fprintf(stderr, "Invalid libretro exports: %s\n", argv[i]);
            dlclose(core);
            return 1;
        }
        struct retro_system_info info = {0};
        get_info(&info);
        printf("Loaded core: %s %s (libretro API %u)\n",
               info.library_name ? info.library_name : "unknown",
               info.library_version ? info.library_version : "unknown", api());
        dlclose(core);
    }
    return 0;
}
