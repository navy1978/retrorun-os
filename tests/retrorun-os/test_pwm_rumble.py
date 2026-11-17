"""Exercise hardware-daemon commands and expiry with an isolated socketpair."""
from pathlib import Path
import shutil, subprocess, tempfile, unittest
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'distributions/RetroRunOS/packages/retrorun-device/sources/retrorun-device.c'
@unittest.skipUnless(shutil.which('cc'),'C compiler required')
class PwmRumbleTests(unittest.TestCase):
    def test_bounded_pulse_stop_expiry_and_invalid_commands(self):
        source=SOURCE.read_text()
        functions=source[source.index('static const char *motor_path='):source.index('static void motor_init(')]
        functions+=source[source.index('static void motor_commands('):source.index('static void publish_volume(')]
        harness=r'''
#include <sys/socket.h>
#include <string.h>
#include <stdio.h>
#include <assert.h>
#include <unistd.h>
static long clock_ms=50,last_duty=-1;
static long milliseconds(void){return clock_ms;}
static void write_number(const char* path,long value){(void)path;last_duty=value;}
'''+functions+r'''
int main(void){
 int sockets[2];assert(socketpair(AF_UNIX,SOCK_DGRAM,0,sockets)==0);motor_socket=sockets[1];
 const char* pulse="RRPWM1 1000 65535";assert(send(sockets[0],pulse,strlen(pulse),0)>0);motor_commands();
 assert(last_duty==100000 && motor_until==1050);
 motor_tick(1049);assert(last_duty==100000);motor_tick(1050);assert(last_duty==1000000 && motor_until==0);
 const char* bad[]={"RRPWM1 1001 65535","RRPWM1 90 99999","RRPWM1 90 100 trailing","RRPWM1 -1 2","invalid"};
 for(unsigned i=0;i<sizeof(bad)/sizeof(bad[0]);++i){assert(send(sockets[0],bad[i],strlen(bad[i]),0)>0);motor_commands();assert(last_duty==1000000 && motor_until==0);}
 assert(send(sockets[0],pulse,strlen(pulse),0)>0);motor_commands();const char* stop="RRPWM1 0 0";assert(send(sockets[0],stop,strlen(stop),0)>0);motor_commands();assert(last_duty==1000000 && motor_until==0);
 close(sockets[0]);close(sockets[1]);return 0;
}
'''
        with tempfile.TemporaryDirectory() as directory:
            c=Path(directory)/'test.c';binary=Path(directory)/'test';c.write_text(harness)
            subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror',str(c),'-o',str(binary)],check=True)
            subprocess.run([str(binary)],check=True,timeout=5)
