#define _GNU_SOURCE
#include <SDL.h>
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int SDL_GL_SetAttribute(SDL_GLattr attr, int value)
{
    int (*set_attribute)(SDL_GLattr, int) = dlsym(RTLD_NEXT, "SDL_GL_SetAttribute");
    switch (attr) {
        case SDL_GL_CONTEXT_PROFILE_MASK: value = SDL_GL_CONTEXT_PROFILE_ES; break;
        case SDL_GL_CONTEXT_MAJOR_VERSION: value = 2; break;
        case SDL_GL_CONTEXT_MINOR_VERSION: value = 0; break;
        default: break;
    }
    return set_attribute(attr, value);
}

static SDL_Window *active_window;
static void *(*gl4es_get_proc)(const char *);

static void get_drawable_size(int *width, int *height)
{
    SDL_GL_GetDrawableSize(active_window, width, height);
}

SDL_GLContext SDL_GL_CreateContext(SDL_Window *window)
{
    SDL_GLContext (*create_context)(SDL_Window *) = dlsym(RTLD_NEXT, "SDL_GL_CreateContext");
    SDL_GLContext context = create_context(window);
    if (!context)
        return NULL;

    active_window = window;
    if (!gl4es_get_proc) {
        void *gl = dlopen("libOpenGL.so.0", RTLD_LAZY | RTLD_LOCAL);
        if (!gl)
            return context;
        void (*set_get_proc)(void *(*)(const char *)) = dlsym(gl, "set_getprocaddress");
        void (*set_fb_size)(void (*)(int *, int *)) = dlsym(gl, "set_getmainfbsize");
        void (*initialize)(void) = dlsym(gl, "initialize_gl4es");
        gl4es_get_proc = dlsym(gl, "gl4es_GetProcAddress");
        if (set_get_proc && set_fb_size && initialize) {
            set_get_proc(dlsym(RTLD_NEXT, "SDL_GL_GetProcAddress"));
            set_fb_size(get_drawable_size);
            initialize();
        }
    }
    return context;
}

/* BigPEmu's GLSL 1.30 vertex shaders use qualifiers GLES 2 calls
 * attribute/varying. GL4ES translates the remaining shader syntax. */
static void set_shader_source(unsigned shader, int count,
                              const char *const *source, const int *lengths)
{
    void (*set_source)(unsigned, int, const char *const *, const int *) =
        gl4es_get_proc("glShaderSource");
    void (*get_shader)(unsigned, unsigned, int *) = gl4es_get_proc("glGetShaderiv");
    int type = 0;
    get_shader(shader, 0x8B4F, &type); /* GL_SHADER_TYPE */
    if (type != 0x8B31 || count != 1) { /* GL_VERTEX_SHADER */
        set_source(shader, count, source, lengths);
        return;
    }
    const char *text = source[0];
    size_t input_size = lengths && lengths[0] >= 0 ? (size_t)lengths[0] : strlen(text);
    if (input_size < 12 || memcmp(text, "#version 130", 12)) {
        set_source(shader, count, source, lengths);
        return;
    }

    char *converted = NULL;
    size_t output_size = 0;
    FILE *output = open_memstream(&converted, &output_size);
    if (!output) {
        set_source(shader, count, source, lengths);
        return;
    }
    const char *end = text + input_size;
    while (text < end) {
        const char *newline = memchr(text, '\n', end - text);
        const char *next = newline ? newline + 1 : end;
        if (next - text >= 3 && !memcmp(text, "in ", 3)) {
            fputs("attribute ", output);
            text += 3;
        } else if (next - text >= 4 && !memcmp(text, "out ", 4)) {
            fputs("varying ", output);
            text += 4;
        }
        fwrite(text, 1, next - text, output);
        text = next;
    }
    if (fclose(output) == 0) {
        const char *shader_source = converted;
        set_source(shader, 1, &shader_source, NULL);
    } else {
        set_source(shader, count, source, lengths);
    }
    free(converted);
}

void *SDL_GL_GetProcAddress(const char *name)
{
    if (gl4es_get_proc && (!strcmp(name, "glShaderSource") || !strcmp(name, "glShaderSourceARB")))
        return set_shader_source;
    void *function = gl4es_get_proc ? gl4es_get_proc(name) : NULL;
    if (function)
        return function;
    void *(*get_proc)(const char *) = dlsym(RTLD_NEXT, "SDL_GL_GetProcAddress");
    return get_proc(name);
}

int SDL_PollEvent(SDL_Event *event)
{
    int (*poll_event)(SDL_Event *) = dlsym(RTLD_NEXT, "SDL_PollEvent");
    int available = poll_event(event);
    if (!available || !event || event->type != SDL_CONTROLLERBUTTONDOWN ||
        (event->cbutton.button != SDL_CONTROLLER_BUTTON_BACK &&
         event->cbutton.button != SDL_CONTROLLER_BUTTON_START))
        return available;

    SDL_GameController *pad = SDL_GameControllerFromInstanceID(event->cbutton.which);
    if (pad && SDL_GameControllerGetButton(pad, SDL_CONTROLLER_BUTTON_BACK) &&
        SDL_GameControllerGetButton(pad, SDL_CONTROLLER_BUTTON_START)) {
        memset(event, 0, sizeof(*event));
        event->type = SDL_QUIT;
    }
    return available;
}
