#!/usr/bin/env python3
"""Compile the pinned core's actual stdio seek adapter against a VFS callback.

Usage: verify-pcsx-vfs-seek.py /path/to/pcsx_rearmed
The callback returns positions, as RetroRun FE and the VFS contract require.
No ROM, BIOS, or device is needed.
"""
from pathlib import Path
import subprocess
import sys
import tempfile

source = Path(sys.argv[1]) / 'deps/libretro-common/streams/file_stream_transforms.c'
code = source.read_text()
start = code.index('int64_t rfseek(')
end = code.index('\n}', start) + 2
adapter = code[start:end]
harness = r'''
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdint.h>
#include <assert.h>
typedef FILE RFILE;
#define RETRO_VFS_SEEK_POSITION_START 0
#define RETRO_VFS_SEEK_POSITION_CURRENT 1
#define RETRO_VFS_SEEK_POSITION_END 2
static int64_t filestream_seek(RFILE* f,int64_t offset,int origin){
    int origins[]={SEEK_SET,SEEK_CUR,SEEK_END};
    if(origin<0 || origin>2 || fseeko(f,offset,origins[origin]))return -1;
    return ftello(f);
}
'''
harness += adapter + r'''
int main(void){
    FILE* f=tmpfile();assert(f);
    for(int i=0;i<8192;++i)fputc(i%251,f);
    /* cdriso's nonzero-sector fseeko check must accept successful VFS seeks. */
    assert(rfseek(f,4*2352,SEEK_SET)==0 && ftello(f)==4*2352);
    assert(rfseek(f,4096,SEEK_SET)==0 && fgetc(f)==4096%251);
    assert(rfseek(f,7,SEEK_CUR)==0 && ftello(f)==4104);
    assert(rfseek(f,-1,SEEK_END)==0 && fgetc(f)==8191%251);
    assert(rfseek(f,0,SEEK_SET)==0 && ftello(f)==0);
    assert(rfseek(f,-1,SEEK_SET)==-1);
    assert(rfseek(f,0,99)==-1 && rfseek(NULL,0,SEEK_SET)==-1);
    fclose(f);return 0;
}
'''
with tempfile.TemporaryDirectory(prefix='pcsx-vfs-seek-') as folder:
    folder = Path(folder)
    probe = folder/'probe'
    (folder/'probe.c').write_text(harness)
    subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror',str(folder/'probe.c'),'-o',str(probe)],check=True)
    subprocess.run([str(probe)],check=True)
print('PCSX stdio seek: nonzero sectors, readback, origins and failures PASS')
