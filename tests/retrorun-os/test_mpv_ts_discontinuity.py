"""Compile the actual opt-in mpv patch helper; no network or video fixtures."""
from pathlib import Path
import math
import shutil
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[2]
PATCH=ROOT/'distributions/RetroRunOS/packages/mpv/patches/mpv-003-mpegts-timestamp-recovery.patch'

class TsDiscontinuityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        compiler=shutil.which('cc')
        if not compiler:raise unittest.SkipTest('host C compiler unavailable')
        cls.tmp=tempfile.TemporaryDirectory();cls.root=Path(cls.tmp.name)
        added='\n'.join(line[1:] for line in PATCH.read_text().splitlines() if line.startswith('+') and not line.startswith('+++'))
        helper=added.split('// BEGIN RETRORUN TS DISCONTINUITY HELPER\n',1)[1].split('// END RETRORUN TS DISCONTINUITY HELPER',1)[0]
        source=cls.root/'probe.c'
        source.write_text('#include <stdbool.h>\n#include <math.h>\n#include <stdio.h>\n#include <stdlib.h>\n'+helper+'''
int main(int argc,char **argv){
 struct rr_tsfix f={0};struct rr_ts_clock c[8]={0};int stream;double p,d,t;
 double threshold=argc>1?strtod(argv[1],0):0;
 while(scanf("%d,%lf,%lf,%lf",&stream,&p,&d,&t)==4){
  if(stream<0 || stream>=8)return 2;
  rr_tsfix_packet(&f,&c[stream],threshold,&p,isfinite(p),&d,isfinite(d),t);
  printf("%d,%.9f,%.9f\\n",stream,p,d);
 }
 fprintf(stderr,"%u %.9f\\n",f.corrections,f.offset);
}
''')
        cls.binary=cls.root/'probe'
        subprocess.run([compiler,'-std=c99','-O2',str(source),'-lm','-o',str(cls.binary)],check=True,capture_output=True)

    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()

    def run_packets(self,rows,threshold=1):
        payload=''.join(','.join(str(v) for v in row)+'\n' for row in rows)
        p=subprocess.run([str(self.binary),str(threshold)],input=payload,text=True,capture_output=True,check=True)
        output=[(int(v[0]),float(v[1]),float(v[2])) for line in p.stdout.splitlines() for v in [line.split(',')]]
        count,offset=p.stderr.split()
        self.assertEqual(len(output),len(rows))
        for before,after in zip(rows,output):
            if math.isfinite(before[1]) and math.isfinite(before[2]):self.assertAlmostEqual(before[1]-before[2],after[1]-after[2],places=7)
        return output,int(count),float(offset)

    def test_shared_audio_video_jump_preserves_reorder_and_relative_offset(self):
        rows=[(0,.08,0,.04),(1,0,0,.02),(0,.12,.04,.04),(1,.02,.02,.02),
              (0,4.16,4.08,.04),(1,4.04,4.04,.02),(0,4.20,4.12,.04),(1,4.06,4.06,.02)]
        out,n,offset=self.run_packets(rows)
        self.assertEqual(n,1);self.assertAlmostEqual(offset,-4)
        self.assertAlmostEqual(out[4][2],.08);self.assertAlmostEqual(out[5][2],.04)

    def test_normal_b_frames_and_small_jitter_are_untouched(self):
        rows=[(0,.08,0,.04),(0,0,.04,.04),(0,.04,.08,.04),(0,.20,.121,.04)]
        out,n,offset=self.run_packets(rows)
        self.assertEqual(n,0);self.assertEqual(offset,0)
        for row,value in zip(rows,out):self.assertEqual(row[:3],value)

    def test_backward_epoch_reset_is_shifted_without_dropping_packets(self):
        out,n,offset=self.run_packets([(0,10.08,10,.04),(0,10.12,10.04,.04),(0,.08,0,.04)])
        self.assertEqual(n,1);self.assertAlmostEqual(offset,10.08);self.assertAlmostEqual(out[-1][2],10.08)

    def test_default_off_and_invalid_threshold_do_not_change_timestamps(self):
        rows=[(0,.08,0,.04),(0,4.12,4.04,.04)]
        for threshold in [0,-1,'nan']:
            out,n,offset=self.run_packets(rows,threshold)
            self.assertEqual(n,0);self.assertEqual(offset,0)
            self.assertEqual(out,[x[:3] for x in rows])

    def test_missing_duration_or_dts_cannot_establish_a_discontinuity(self):
        out,n,offset=self.run_packets([(0,.08,0,0),(0,4.12,4.04,0),(0,9,float('nan'),.04)])
        self.assertEqual(n,0);self.assertEqual(offset,0);self.assertTrue(math.isnan(out[-1][2]))
