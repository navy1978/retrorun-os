#!/bin/bash
# Run from the Mac launcher via nohup: the build survives a dropped SSH session.
set -Eeuo pipefail
bundle=${1:?Git bundle required}
stamp=${2:?Build identifier required}
[[ $stamp =~ ^[0-9]{8}-[0-9]{6}$ ]] || exit 2
project=${RETRORUN_VM_SOURCE:-/home/navy78/retrorun-os-rg351p}
report="$HOME/retrorun-builds/$stamp"
mkdir -p "$report"
printf '%s\n' "$$" > "$report/runner.pid"
exec > >(tee -a "$report/build.log") 2>&1
finish(){ result=$?; printf '%s\n' "$result" > "$report/exit-status.tmp"; mv "$report/exit-status.tmp" "$report/exit-status"; }
trap finish EXIT
exec 9>"$HOME/retrorun-builds/rg351p-build.lock"
flock -n 9 || { echo 'Una build P/M è già in corso.'; exit 2; }
cd "$project"
[[ -z $(git status --porcelain --untracked-files=normal) ]] || { echo 'Checkout VM modificato: conservato senza sovrascriverlo.'; exit 2; }
git fetch "$bundle" refs/heads/main
git merge --ff-only FETCH_HEAD
sdk="$project/build.RetroRunOS-RG351P.aarch64/toolchain"
[[ -x $sdk/bin/aarch64-libreelec-linux-gnueabi-g++ ]]
"$sdk/bin/fakeroot" -- sh -c 'test "$(id -u)" = 0'
LD_LIBRARY_PATH="$sdk/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" "$sdk/bin/python3" -c 'import jinja2,markupsafe,elftools'
export DISTRO=RetroRunOS PROJECT=Rockchip DEVICE=RG351P ARCH=aarch64
export RETRORUN_OS_SDK="$sdk" THREADCOUNT=3 CONCURRENCY_MAKE_LEVEL=4
export OS_VERSION=1.0 ADDON_VERSION=1.0 LIBREELEC_VERSION=1.0.0-rc.1
export CUSTOM_VERSION="1.0.0-rc.1-rg351pm-$stamp"
export CUSTOM_GIT_HASH
CUSTOM_GIT_HASH=$(git rev-parse HEAD)
unset RETRORUN_OS_SSH_KEY
python3 - "$report/source-manifest.json" <<'PY'
import hashlib,json,pathlib,subprocess,sys
files={}
for name in subprocess.check_output(['git','ls-files','-z']).decode().split('\0'):
 if not name:continue
 p=pathlib.Path(name)
 files[name]='symlink:'+str(p.readlink()) if p.is_symlink() else hashlib.sha256(p.read_bytes()).hexdigest()
m={'git_head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'source_sha256':hashlib.sha256(json.dumps(files,sort_keys=True,separators=(',',':')).encode()).hexdigest(),'files':files}
pathlib.Path(sys.argv[1]).write_text(json.dumps(m,indent=2)+'\n')
print('Sorgenti:',m['git_head'],m['source_sha256'])
PY
python3 -m unittest discover -s tests/retrorun-os -q
./tools/build-retrorun-os.sh
image="$project/target/RetroRunOS-RG351P.aarch64-$CUSTOM_VERSION.img.gz"
[[ -f $image ]]
gzip -t "$image"
python3 tools/verify-retrorun-rg351p-image.py --repo "$project" --report "$report" --image "$image"
(cd "$(dirname "$image")"; sha256sum "$(basename "$image")") > "$report/SHA256SUMS"
printf '%s\n' "$image" > "$report/image-path.txt"
printf 'IMMAGINE VERIFICATA: %s\n' "$image"
