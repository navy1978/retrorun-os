#!/usr/bin/env python3
"""Build-time import of compatible AmberELEC core defaults into retrorun.cfg.

The output uses the existing runtime configuration format. Platform/frontend
settings stay in the RetroRun OS template; never copy account/device settings.
"""
import argparse
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET


def settings(path):
    result={}
    for raw in Path(path).read_text().splitlines():
        line=raw.strip()
        if not line or line.startswith('#') or '=' not in line:continue
        key,value=line.split('=',1);key=key.strip();value=value.strip()
        if not re.fullmatch(r'[A-Za-z0-9_.-]+',key):raise ValueError('Invalid default key')
        if len(value)>=2 and value[0]==value[-1]=='"':value=value[1:-1]
        result[key]=value
    return result


def prepare(reference,catalogs,platform,output,report=None):
    definitions={}
    for file in sorted(Path(catalogs).glob('*.xml')):
        for option in ET.parse(file).getroot().findall('option'):
            definitions.setdefault(option.get('key'),set()).update(v.get('id') for v in option.findall('value'))
    imported={};normalized={};omitted=[];renamed={}
    for key,value in settings(reference).items():
        if key.startswith('retrorun_'):continue
        source_key=key
        # Historical distribution name for the same low-end project. Validate
        # each renamed key/value against the current canonical core catalog.
        if key.startswith('flycast2021le_'):
            candidate='flycast2022_'+key[len('flycast2021le_'):]
            if candidate in definitions:key=candidate;renamed[source_key]=key
        allowed=definitions.get(key)
        if not allowed:omitted.append({'key':key,'reason':'not published by shipped cores'});continue
        effective=value
        # Verified legacy spelling equivalents, not arbitrary value coercion.
        if value=='off' and key.endswith(('_anisotropic_filtering','_texupscale')) and 'disabled' in allowed:
            effective='disabled'
        elif key=='ppsspp_frameskip' and value=='0' and 'disabled' in allowed:
            effective='disabled'
        if effective not in allowed:
            omitted.append({'key':key,'reason':'value not supported by shipped core'});continue
        imported[key]=effective
        if effective!=value:normalized[key]={'source':value,'effective':effective}
    base=Path(platform).read_text()
    if not base.endswith('\n'):base+='\n'
    # Explicit OS storage policy (e.g. VMU placement) wins over imported defaults.
    for key in settings(platform):imported.pop(key,None)
    result=base+'\n# Compatible core defaults imported from the AmberELEC reference.\n'
    result+=''.join(key+' = '+value+'\n' for key,value in imported.items())
    destination=Path(output);destination.parent.mkdir(parents=True,exist_ok=True)
    temporary=destination.with_name(destination.name+'.pending');temporary.write_text(result);temporary.replace(destination)
    audit={'applied':imported,'normalized':normalized,'renamed':renamed,'omitted':omitted}
    if report:Path(report).write_text(json.dumps(audit,indent=2)+'\n')
    return audit

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ['reference','catalogs','platform','output']:parser.add_argument('--'+name,required=True,type=Path)
    parser.add_argument('--report',type=Path);args=parser.parse_args()
    audit=prepare(args.reference,args.catalogs,args.platform,args.output,args.report)
    print('Imported %d core defaults (%d legacy values normalized, %d unsupported entries omitted)'%(len(audit['applied']),len(audit['normalized']),len(audit['omitted'])))
