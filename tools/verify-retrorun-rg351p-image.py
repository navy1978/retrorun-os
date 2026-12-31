#!/usr/bin/env python3
import gzip,hashlib,json,os,pathlib,shutil,stat,struct,subprocess,tarfile,xml.etree.ElementTree as ET
import argparse,re
parser=argparse.ArgumentParser(description='Verify actual RK3326 disk, payloads and embedded early root')
parser.add_argument('--device', choices=['RG351P','RG351V','RG351MP'],default='RG351P')
parser.add_argument('--repo',type=pathlib.Path,required=True)
parser.add_argument('--report',type=pathlib.Path,required=True)
parser.add_argument('--image',type=pathlib.Path,required=True)
args=parser.parse_args()
repo=args.repo.resolve();report=args.report.resolve();img=args.image.resolve()
device=args.device;model='Anbernic '+device;rotation=3 if device=='RG351P' else 0
build=repo/f'build.RetroRunOS-{device}.aarch64';out=report/'verification';out.mkdir(exist_ok=True)
base=img.name[:-7];sdk=build/'toolchain'
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def run(args):return subprocess.check_output(list(map(str,args)),stderr=subprocess.STDOUT,text=True)
raw=out/'disk.img'
with gzip.open(img,'rb') as src,raw.open('wb') as dst:shutil.copyfileobj(src,dst)
with raw.open('rb') as f:mbr=f.read(512)
assert mbr[510:]==b'\x55\xaa'
p1start,p1count=struct.unpack_from('<II',mbr,446+8);p2start,p2count=struct.unpack_from('<II',mbr,462+8)
system_mib=int(re.search(r'^SYSTEM_SIZE=(\d+)$',(repo/'distributions/RetroRunOS/options').read_text(),re.M).group(1))
assert p1start==32768 and p1count==system_mib*2048 and p2start==p1start+p1count and p2count==1024*2048
assert mbr[478:510]==bytes(32),'Factory image must not include another preformatted partition'
with raw.open('rb') as disk:
 disk.seek(p1start * 512)
 bpb = disk.read(512)
 fat_sectors = struct.unpack_from('<H', bpb, 19)[0] or struct.unpack_from('<I', bpb, 32)[0]
 assert fat_sectors == p1count, 'FAT size must match the boot partition'
fat=f'{raw}@@{p1start*512}'
mtools = pathlib.Path(os.environ.get('MTOOLS_BIN_DIR', sdk/'bin'))
def fatcopy(source,target):run([mtools/'mcopy','-o','-i',fat,'::'+source,target])
board=device.lower()
dtbs={f'rk3326-{board}-linux.dtb':model}
if device!='RG351P':
 dtbs[f'rk3326-{board}-linux-timing_fix.dtb']=model
if device=='RG351MP':
 dtbs.update({'rk3326-rg35-linux.dtb':'Anbernic RG35','rk3326-xu10-linux.dtb':'Magicx XU10',
              'rk3326-d007-linux.dtb':'SZDiiER D007 Plus'})
for name in ('KERNEL','SYSTEM','boot.ini'):fatcopy('/'+name,out/name)
boot=(out/'boot.ini').read_text()
panel_timings={'RG351P':(320,480),'RG351V':(640,480)}
for dtb,expected in dtbs.items():
 fatcopy('/'+dtb,out/dtb)
 fatcopy('/extlinux/'+dtb+'.conf',out/(dtb+'.conf'))
 conf=(out/(dtb+'.conf')).read_text()
 assert f'fbcon=rotate:{rotation}' in conf and 'vt.global_cursor_default=0' in conf and f'FDT /{dtb}' in conf
 if not dtb.endswith('-timing_fix.dtb'):assert dtb+'.conf' in boot
 dts=run(['dtc','-q','-I','dtb','-O','dts',out/dtb]);assert f'model = "{expected}"' in dts
 if device in panel_timings:
  w,h=panel_timings[device]
  assert f'hactive = <0x{w:x}>' in dts and f'vactive = <0x{h:x}>' in dts
with tarfile.open(repo/'target'/(base+'.tar')) as t:
 for name in ['KERNEL','SYSTEM']:
  member=next(m for m in t.getmembers() if m.name.endswith('/target/'+name))
  assert hashlib.sha256(t.extractfile(member).read()).hexdigest()==digest(out/name)
root=out/'root'
unsquash=shutil.which('unsquashfs') or sdk/'bin/unsquashfs'
if not root.exists():run([unsquash,'-no-progress','-d',root,out/'SYSTEM'])
assert os.readlink(root/'bin')=='/usr/bin', 'Image must provide /bin/sh for first-boot services'
for shell, binary in [('sh','busybox'),('bash','retrorun-bash')]:
 shell_path=root/'usr/bin'/shell
 assert shell_path.resolve()==root/'usr/bin'/binary and os.access(shell_path,os.X_OK), ('Missing image shell',shell)
for binary in ('usr/bin/retrorun-network-access','usr/sbin/smbd','usr/bin/smbpasswd','usr/sbin/avahi-daemon'):
 assert os.access(root/binary,os.X_OK), ('Missing network component',binary)
for unit,condition in {
 'sshd.service':'ConditionPathExists=!/storage/.config/retrorun-ssh-disabled',
 'avahi-daemon.service':'ConditionPathExists=/storage/.config/retrorun-mdns-enabled',
 'retrorun-samba.service':'ConditionPathIsMountPoint=/storage/roms',
}.items():
 assert condition in (root/'usr/lib/systemd/system'/unit).read_text().splitlines(), ('Missing network service condition',unit)
launcher=(root/'usr/bin/retrorun-launcher').read_bytes()
for marker in (b'retrorun-network-access',b'smb://',b'ssh root@',b'Enter a port from 1 to 65535'):
 assert marker in launcher, ('Missing launcher feature',marker)
assert 'name="Neon Red"' in (root/'usr/share/retrorun-launcher/themes/default/theme.xml').read_text()
assert not (root/'usr/lib/systemd/system/avahi-daemon.socket').exists()
assert (root/'usr/lib/libSDL2_gfx-1.0.so.0').exists()
factory = ET.parse(root/'usr/config/retrorun-launcher/es_systems.cfg')
systems = {system.findtext('name'): system for system in factory.findall('system')}
assert systems['psp'].findtext('retrorun/executable') == '/usr/bin/retrorun-psp'
assert systems['dreamcast'].findtext('retrorun/core') == 'flycast2022_libretro.so'
for path in ('usr/bin/retrorun-psp', 'usr/lib/libretro/ppsspp_libretro.so',
             'usr/lib/libretro/flycast2022_libretro.so', 'usr/lib/ppsspp-standalone/enable-vulkan'):
 assert (root/path).is_file(), ('Missing emulator component', path)
rootcheck=run(['python3',repo/'tools/check-retrorun-os-root.py',root,'--readelf',sdk/'bin/aarch64-libreelec-linux-gnueabi-readelf']);print(rootcheck,end='')
info=(root/'usr/share/retrorun-os/image-info').read_text();assert f'target={device}\n' in info and f'model={model}\n' in info
if device=='RG351MP':assert 'extra_models=Anbernic RG35|Magicx XU10|SZDiiER D007 Plus\n' in info
assert f'DEVICE_NAME={device}\n' in (root/'usr/share/retrorun-os/device.env').read_text()
assert f'retrorun_device_name = {device}' in (root/'usr/config/retrorun/retrorun.cfg').read_text()
manifest=json.loads((report/'source-manifest.json').read_text());assert manifest['git_head'] in (root/'etc/os-release').read_text()
manifest=json.loads((report/'source-manifest.json').read_text())
for name,expected in manifest['files'].items():
 p=repo/name;actual='symlink:'+str(p.readlink()) if p.is_symlink() else digest(p);assert actual==expected,('Changed source',name)
previews=root/'usr/share/retrorun-launcher/demoscene';catalog=json.loads((previews/'catalog.json').read_text());assert len(catalog['games'])==10
for entry in catalog['games']:
 p=previews/'previews'/(entry['id']+'.png');assert p.read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
assert not (root/'usr/config/retrorun-os/authorized_keys').exists()
font_height=16 if device=='RG351P' else 20
font=(root/'usr/share/retrorun-os/firstboot.psf').read_bytes()
assert (font[:2]==b'\x36\x04' and font[3]==font_height) or (font[:4]==b'\x72\xb5\x4a\x86' and struct.unpack_from('<I',font,24)[0]==font_height)
fixture=out/'firstboot-fixture';(fixture/'usr/share/retrorun-os').mkdir(parents=True,exist_ok=True);(fixture/'etc').mkdir(exist_ok=True);(fixture/'proc/device-tree').mkdir(parents=True,exist_ok=True)
for name in ['firstboot.psf','image-info']:shutil.copyfile(root/'usr/share/retrorun-os'/name,fixture/'usr/share/retrorun-os'/name)
shutil.copyfile(root/'etc/os-release',fixture/'etc/os-release');(fixture/'proc/device-tree/model').write_bytes(model.encode()+bytes(1))
loader=next(p for p in (root/'usr/lib').glob('ld*.so*') if p.is_file() and not p.is_symlink())
run([loader,'--library-path',root/'usr/lib',root/'usr/lib/retrorun-os/retrorun-firstboot','--preview',fixture,out/'firstboot-native.ppm','50','Preparing storage','Please wait'])
assert (out/'firstboot-native.ppm').read_bytes().startswith(b'P6\n480 320\n255\n' if device=='RG351P' else b'P6\n640 480\n255\n')

# Match raw bootloader sectors to the actual packaged board-specific payloads.
bootloaders={}
with raw.open('rb') as disk:
 for name,offset in [('idbloader.img',32768),('uboot.img',8388608),('trust.img',12582912)]:
  data=(root/'usr/share/bootloader'/name).read_bytes();disk.seek(offset);assert disk.read(len(data))==data;bootloaders[name]=hashlib.sha256(data).hexdigest()
# Prove that the actual disk KERNEL contains the exact compressed early root,
# then extract its newc members as regular files/symlinks (never device nodes).
kdir=next(build.glob('linux-*'));blob=(kdir/'usr/initramfs_data.cpio.gz').read_bytes();kernel=(out/'KERNEL').read_bytes();assert blob in kernel
cpio=gzip.decompress(blob);pos=0;entries=[];bodies={}
while pos+110<=len(cpio):
 assert cpio[pos:pos+6]==b'070701';fields=[int(cpio[pos+6+i*8:pos+14+i*8],16) for i in range(13)];ino,mode,uid,gid,nlink,mtime,size,devmajor,devminor,rdevmajor,rdevminor,namesize,check=fields
 name=cpio[pos+110:pos+110+namesize-1].decode();pos=(pos+110+namesize+3)&~3;data=cpio[pos:pos+size];pos=(pos+size+3)&~3
 if name=='TRAILER!!!':break
 name=name[2:] if name.startswith('./') else name;assert not name.startswith('/') and '..' not in pathlib.PurePosixPath(name).parts
 key=(ino,devmajor,devminor);entries.append((name,mode,key,data))
 if stat.S_ISREG(mode) and data:bodies[key]=data
early=out/'early-root';early.mkdir()
for name,mode,key,data in entries:
 if name and stat.S_ISDIR(mode):(early/name).mkdir(parents=True,exist_ok=True)
for name,mode,key,data in entries:
 if not name or stat.S_ISDIR(mode):continue
 p=early/name;p.parent.mkdir(parents=True,exist_ok=True)
 if stat.S_ISREG(mode):p.write_bytes(data or bodies.get(key,b''));p.chmod(stat.S_IMODE(mode))
 elif stat.S_ISLNK(mode):p.symlink_to(data.decode())
assert 'SPLASHIMAGE=/splash/splash-640.png' in (early/'init').read_text()
assert 'retrorun_boot_info 320' in (early/'init').read_text()
assert 'find_games_update()' in (early/'init').read_text()
assert 'extract_games_update()' in (early/'init').read_text()
earlycheck=run(['python3',repo/'tools/check-retrorun-os-root.py',early,'--initramfs','--readelf',sdk/'bin/aarch64-libreelec-linux-gnueabi-readelf']);print(earlycheck,end='')
# Exercise extraction and checksum verification with the shipped initramfs
# applets. Restrict PATH so host utilities cannot mask a missing applet.
early_init=(early/'init').read_text()
extract=early_init[early_init.index('extract_games_update() {'):early_init.index('\ndo_cleanup() {')]
applet_dir=out/'update-applets'
applet_dir.mkdir()
busybox=applet_dir/'busybox'
shutil.copy2(early/'usr/bin/busybox',busybox)
lib=early/'usr/lib'
# ash's standalone applets re-execute /proc/self/exe, so run BusyBox
# directly with a relocated interpreter rather than invoking ld-linux.
run(['patchelf','--set-interpreter',lib/'ld-linux-aarch64.so.1',busybox])
env={**os.environ,'PATH':str(applet_dir),'LD_LIBRARY_PATH':str(lib)}
available=set(subprocess.check_output([busybox,'--list'],env=env,text=True).splitlines())
for applet in ('tar','grep','sed','mv','md5sum','sha256sum'):
 assert applet in available, ('Missing initramfs update applet',applet)
 (applet_dir/applet).symlink_to(busybox)
stage=out/'staged-update'
(stage/'.tmp').mkdir(parents=True)
script=extract+"""
extract_games_update || exit 1
for payload in KERNEL SYSTEM; do
  sed "s#target/#$UPDATE_DIR/#" "$UPDATE_DIR/$payload.md5" > "$UPDATE_DIR/$payload.check"
  md5sum -sc "$UPDATE_DIR/$payload.check" || exit 1
done
"""
subprocess.run([busybox,'sh','-c',script],env={**env,'UPDATE_DIR':str(stage),
                 'UPDATE_TAR':str(repo/'target'/(base+'.tar'))},check=True)
tar_path=repo/'target'/(base+'.tar')
checksum=stage/'pending.sha256'
checksum.write_text(f'{digest(tar_path)}  {tar_path.name}\n')
subprocess.run([busybox,'sha256sum','-sc',checksum],cwd=tar_path.parent,env=env,check=True)
for name in ('KERNEL','SYSTEM'):
 assert digest(stage/name)==digest(out/name)
# Every component must match the clean export pinned by this OS revision.
recipes=repo/'distributions/RetroRunOS/packages'
launcher_commit=''
import re
package=(recipes/'retrorun-launcher/package.mk').read_text()
version=re.search(r'^PKG_VERSION="([^"]+)"',package,re.M).group(1)
export=repo/'distributions/RetroRunOS/sources/retrorun-components'/('retrorun-components-'+version+'.tar.xz')
with tarfile.open(export) as archive:
 member=next(m for m in archive.getmembers() if m.name.endswith('/SOURCE-MANIFEST.json'))
 launcher_commit=json.load(archive.extractfile(member))['base_commit']
components=[p for p in recipes.glob('retrorun-*/package.mk') if 'sources/retrorun-components/retrorun-components-' in p.read_text()]
assert len(components)==8
for recipe in components:
 text=recipe.read_text();assert ('PKG_VERSION="'+version+'"') in text
 expected=re.search(r'^PKG_SHA256="([^"]+)"',text,re.M).group(1);assert digest(export)==expected
assert (root/'usr/bin/retrorun-launcher').read_bytes()==next(build.glob('retrorun-launcher-'+version+'/.install_pkg/usr/bin/retrorun-launcher')).read_bytes()
device_version=re.search(r'^PKG_VERSION="([^"]+)"',(recipes/'retrorun-device/package.mk').read_text(),re.M).group(1)
assert (root/'usr/bin/retrorun-device').read_bytes()==(build/('retrorun-device-'+device_version)/'.install_pkg/usr/bin/retrorun-device').read_bytes()
runtime_version=re.search(r'^PKG_VERSION="([^"]+)"',(recipes/'retrorun/package.mk').read_text(),re.M).group(1)
for name in ['retrorun-go2','retrorun-sdl2']:
 assert b'pipboy\0' in (root/'usr/bin'/name).read_bytes(), 'FE palette patch missing from '+name
 assert (root/'usr/bin'/name).read_bytes()==(build/('retrorun-'+runtime_version)/'.install_pkg/usr/bin'/name).read_bytes()
result={'status':'verified-artifact-hardware-test-pending','image':img.name,'sha256':digest(img),'compressed_bytes':img.stat().st_size,'raw_bytes':raw.stat().st_size,'source_commit':manifest['git_head'],'source_sha256':manifest['source_sha256'],'launcher_commit':launcher_commit,'payloads':{name:digest(out/name) for name in ['KERNEL','SYSTEM',*dtbs]},'bootloaders':bootloaders,'checks':['gzip and MBR geometry','disk KERNEL/SYSTEM equal update tar','board DTB models and panel timing','extlinux configuration and rotation','board bootloader raw sectors match packaged payloads','actual SYSTEM ELF/core dependency closure','image /bin/sh and /bin/bash resolve to executable shells','Samba, mDNS, SSH controls and Neon Red theme','source manifest unchanged','10 bundled demo previews','frontend defaults and board metadata','no developer SSH key','native firstboot font and renderer','actual initramfs applets extract and verify the GAMES update TAR'],'root_check':rootcheck.strip(),'initramfs_check':earlycheck.strip(),'physical_boot_verified':False}
(report/'verification.json').write_text(json.dumps(result,indent=2)+'\n');raw.unlink();print(json.dumps(result,indent=2))
