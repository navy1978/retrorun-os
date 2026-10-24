"""ES preferences -> existing RetroRun wrapper -> exact audited core options.

Uses GNU sed, as on the Linux target. No emulator, hardware, BIOS or ROM data.
"""
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
WRAPPER=ROOT/'packages/games/tools/retrorun/retrorun.sh'
FEATURES=ROOT/'packages/ui/emulationstation/config/es_features.cfg'
SYSTEMS=ROOT/'packages/ui/emulationstation/config/es_systems.cfg'
AUDIT=json.loads((Path(__file__).parent/'fixtures/yabadabadoo-options-5970309.json').read_text())

class YabadabadooESOptionsTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='rr-yabadabadoo-es-')
        self.addCleanup(self.tmp.cleanup);self.folder=Path(self.tmp.name)
        self.preferences=self.folder/'distribution.conf';self.output=self.folder/'retrorun.cfg'
        self.args=self.folder/'argv';self.wrapper=self.folder/'retrorun.sh'
        stub=self.folder/'emulator';stub.write_text('#!/bin/bash\nprintf "%s\\n" "$@" > '+shlex.quote(str(self.args))+'\n');stub.chmod(0o700)
        text=WRAPPER.read_text().replace('. /etc/profile','. /dev/null',1)
        text=text.replace('CONF="/storage/.config/distribution/configs/distribution.conf"','CONF='+shlex.quote(str(self.preferences)),1)
        text=text.replace('RRCONF="/storage/.config/distribution/configs/retrorun.cfg"','RRCONF='+shlex.quote(str(self.output)),1)
        text=text.replace('/usr/bin/retrorun --triggers',shlex.quote(str(stub))+' --triggers',1)
        self.wrapper.write_text(text)
        self.initial='yabasanshiro_frameskip = enabled\nyabasanshiro_resolution_mode = original\nbeetle_saturn_cdimagecache = disabled\nkronos_resolution_mode = original\n'

    def launch(self,preferences='',core='yabadabadoo',existing=''):
        self.preferences.write_text(preferences);self.output.write_text(self.initial+existing)
        result=subprocess.run(['bash',str(self.wrapper),core,'/owned/Game.cue','saturn'],capture_output=True,text=True,timeout=15)
        self.assertEqual(result.returncode,0,result.stderr)
        values=dict(re.findall(r'^([^\s=]+)\s*=\s*(.*)$',self.output.read_text(),re.M))
        for line in self.initial.splitlines():self.assertIn(line,self.output.read_text())
        return values,self.args.read_text().splitlines()

    def test_menu_values_and_defaults_match_captured_upstream_definitions(self):
        root=ET.parse(FEATURES).getroot();core=root.find("./emulator[@name='retrorun']/cores/core[@name='yabadabadoo']")
        self.assertIsNotNone(core)
        features={f.get('name').replace(' ','_'):f for f in core.findall('./features/feature')}
        self.assertEqual(set(features),set(AUDIT['es_preferences']))
        for preference,key in AUDIT['es_preferences'].items():
            source=AUDIT['options'][key]
            self.assertEqual([c.get('value') for c in features[preference].findall('choice')],source['values'])
            self.assertIn(source['default'],source['values'])
        self.assertNotIn('yabadabadoo_sh2_core',AUDIT['options'])
        self.assertNotIn('audio_driver',features)
        defaults,args=self.launch()
        for key in AUDIT['es_preferences'].values():self.assertEqual(defaults[key],AUDIT['options'][key]['default'])
        self.assertEqual(defaults['yabadabadoo_frameskip'],'auto')
        self.assertEqual(args[args.index('-c')+1],str(self.output))
        system=ET.parse(SYSTEMS).getroot().find("system[name='saturn']")
        self.assertIsNotNone(system.find("./emulators/emulator[@name='retrorun']/cores/core[.='yabadabadoo']"))
        self.assertEqual(system.find("./emulators/emulator[@name='yabasanshiroSA']/cores/core").get('default'),'true')

    def test_every_ES_choice_reaches_exact_core_key(self):
        for preference,key in AUDIT['es_preferences'].items():
            for choice in AUDIT['options'][key]['values']:
                with self.subTest(key=key,value=choice):
                    values,_=self.launch('saturn.'+preference+'='+choice+'\n')
                    self.assertEqual(values[key],choice)

    def test_rom_over_system_over_global_and_invalid_values_use_core_defaults(self):
        values,_=self.launch('global.frameskip_mode=disabled\nsaturn.frameskip_mode=auto_threshold\nsaturn["Game.cue"].frameskip_mode=fixed_interval\n')
        self.assertEqual(values['yabadabadoo_frameskip'],'fixed_interval')
        values,_=self.launch('global.frameskip_mode=disabled\nsaturn.frameskip_mode=auto_threshold\n')
        self.assertEqual(values['yabadabadoo_frameskip'],'auto_threshold')
        for invalid in ['auto','999','unsupported']:
            values,_=self.launch('saturn.frameskip_interval='+invalid+'\nsaturn.frameskip_threshold='+invalid+'\n')
            self.assertEqual(values['yabadabadoo_frameskip_interval'],'2')
            self.assertEqual(values['yabadabadoo_frameskip_threshold'],'33')
        values,_=self.launch(existing='yabadabadoo_frameskip = disabled\nyabadabadoo_frameskip_interval = 5\n')
        self.assertEqual(values['yabadabadoo_frameskip'],'auto')
        self.assertEqual(len(re.findall('^yabadabadoo_frameskip =',self.output.read_text(),re.M)),1)

    def test_other_saturn_cores_do_not_receive_or_change_yabadabadoo_options(self):
        for core in ['yabasanshiro','beetle_saturn','kronos']:
            with self.subTest(core=core):
                values,args=self.launch('saturn.frameskip_mode=fixed_interval\n',core=core,existing='yabadabadoo_frameskip = disabled\n')
                self.assertEqual({k:v for k,v in values.items() if k.startswith('yabadabadoo_')},{'yabadabadoo_frameskip':'disabled'})
                self.assertNotIn('-c',args)

if __name__=='__main__':unittest.main()
