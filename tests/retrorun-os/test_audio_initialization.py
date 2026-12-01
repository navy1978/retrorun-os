"""Run actual mixer initialization against a codec that resets gain on routing."""
from pathlib import Path
import shutil, subprocess, tempfile, unittest
ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'distributions/RetroRunOS/packages/retrorun-device/sources/retrorun-device.c'

@unittest.skipUnless(shutil.which('cc'), 'C compiler required')
class AudioInitializationTests(unittest.TestCase):
    def test_codec_route_then_volume(self):
        code = SOURCE.read_text()
        functions = code[code.index('static int headphone_inserted('):code.index('static void adjust(')]
        harness = r'''
#include <stdio.h>
#include <string.h>
#include <assert.h>
typedef int snd_mixer_t;
typedef int snd_mixer_elem_t;
#define SND_MIXER_SCHN_FRONT_LEFT 0
static int objects[3], headphones, chosen=-1, gain, routes, fail, wheel_device, vertical_device, rg35_device, d007_device, speaker;
static void write_number(const char *p,long value){ assert(!strcmp(p,"/sys/class/gpio/gpio11/value")); speaker=value; }
static long saved_level=-1;
static long read_number(const char *p,long fallback){(void)p;return saved_level<0?fallback:saved_level;}
static long volume_min,volume_max;
static snd_mixer_t *mixer;
static snd_mixer_elem_t *volume,*route;
static int snd_mixer_open(snd_mixer_t **m,int flags){(void)flags;*m=&objects[0];return fail?-1:0;}
static int snd_mixer_attach(snd_mixer_t *m,const char *s){(void)m;(void)s;return 0;}
static int snd_mixer_selem_register(snd_mixer_t *m,void *o,void *c){(void)m;(void)o;(void)c;return 0;}
static int snd_mixer_load(snd_mixer_t *m){(void)m;return 0;}
static int snd_mixer_close(snd_mixer_t *m){(void)m;return 0;}
static snd_mixer_elem_t *snd_mixer_first_elem(snd_mixer_t *m){(void)m;return &objects[1];}
static snd_mixer_elem_t *snd_mixer_elem_next(snd_mixer_elem_t *e){return e==&objects[1]?&objects[2]:NULL;}
static const char *snd_mixer_selem_get_name(snd_mixer_elem_t *e){return e==&objects[1]?"Playback":"Playback Path";}
static int snd_mixer_selem_get_playback_volume_range(snd_mixer_elem_t *e,long *lo,long *hi){(void)e;*lo=0;*hi=237;return 0;}
static int snd_mixer_selem_set_playback_volume_all(snd_mixer_elem_t *e,long value){(void)e;gain=(int)value;return 0;}
static int snd_mixer_selem_is_enumerated(snd_mixer_elem_t *e){return e==&objects[2];}
static int snd_mixer_selem_get_enum_items(snd_mixer_elem_t *e){(void)e;return 3;}
static int snd_mixer_selem_get_enum_item_name(snd_mixer_elem_t *e,unsigned item,size_t n,char *name){(void)e;snprintf(name,n,"%s",item==2?"SPK_HP":item?"HP":"SPK");return 0;}
static int snd_mixer_selem_set_enum_item(snd_mixer_elem_t *e,int channel,unsigned item){(void)e;(void)channel;chosen=(int)item;++routes;gain=245;return 0;}
'''
        harness += functions + r'''
int main(void){
 for(int jack=0;jack<2;++jack){
  mixer=NULL;volume=NULL;route=NULL;headphones=jack;chosen=-1;gain=0;routes=0;
  init_audio();
  assert(chosen==jack && routes==1);
  assert(gain==213); /* routing reset must not leave the DAC at 245 (>237 max) */
 }
 wheel_device=1;
 for(int jack=0;jack<2;++jack){
  headphones=jack;chosen=-1;init_audio();
  assert(chosen==1 && gain==213); /* P/M speakers and jack use stereo HP DAC */
 }
 /* Returning from headphones must not select the quiet class-D path. */
 headphones=0;audio_route(headphones);assert(chosen==1);
 vertical_device=1;assert(headphone_inserted(0) && !headphone_inserted(1));
 vertical_device=0;rg35_device=1;assert(headphone_inserted(0) && !headphone_inserted(1));
 rg35_device=0;assert(!headphone_inserted(0) && headphone_inserted(1));
 wheel_device=0;d007_device=1;audio_route(0);assert(chosen==2 && speaker==1);
 audio_route(1);assert(chosen==2 && speaker==0);
 d007_device=0;
 saved_level=180;init_audio();assert(gain==180); /* explicit software choice survives */
 saved_level=999;init_audio();assert(gain==213); /* invalid saved gain is ignored */
 fail=1;mixer=NULL;volume=NULL;route=NULL;routes=0;init_audio();assert(routes==0);
 return 0;
}
'''
        with tempfile.TemporaryDirectory(prefix='retrorun-audio-init-') as directory:
            source=Path(directory)/'probe.c';probe=Path(directory)/'probe';source.write_text(harness)
            subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror',str(source),'-o',str(probe)],check=True)
            subprocess.run([str(probe)],check=True)
