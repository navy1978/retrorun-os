#!/bin/bash
# Standalone Mac entry point. No Codex, saved passwords or developer image keys.
set -Eeuo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
mode=${1:-build}
case "$mode" in build|--check|--download-last|--resume) ;; -h|--help) printf 'Uso: %s [--check | --resume ID | --download-last]\nBuild P/M nella VM, verifica e copia in Downloads. La VM resta accesa.\n' "$0"; exit;; *) echo 'Opzione non valida. Usa --help.' >&2;exit 2;; esac
vm_user=${RETRORUN_VM_USER:-navy78}
vm_id=${RETRORUN_VM_ID:-8944AF9B-9640-42AF-A535-ADE9284C37AB}
vm_host=${RETRORUN_VM_HOST:-192.168.64.6}
key=${RETRORUN_VM_KEY:-$HOME/.ssh/id_ed25519_retrorun_test}
client=${RETRORUN_BUILD_CLIENT:-$HOME/Library/Application Support/RetroRunOS-build}
project=/home/navy78/retrorun-os-rg351p
[[ -f $key ]] || { echo "Chiave SSH VM mancante: $key" >&2; exit 2; }
mkdir -p "$client"
# Prevent Mac sleep throughout compilation and transfer; stop only our own helper.
/usr/bin/caffeinate -i -w $$ >/dev/null 2>&1 &
ssh_args=(-i "$key" -o LogLevel=ERROR -o BatchMode=yes -o ConnectTimeout=8 -o StrictHostKeyChecking=yes -o HostKeyAlias="${RETRORUN_VM_HOST_KEY_ALIAS:-192.168.64.6}")
utm=/Applications/UTM.app/Contents/MacOS/utmctl
if [[ -x $utm ]]; then
 if "$utm" list | /usr/bin/awk -v id="$vm_id" '$1==id && $2=="stopped" {found=1} END{exit !found}'; then
  echo 'Avvio della VM Ubuntu arm...'; "$utm" start "$vm_id"
 fi
 addresses=$("$utm" ip-address "$vm_id" 2>/dev/null || true)
 found=$(printf '%s\n' "$addresses" | /usr/bin/awk '/^192\.168\.64\.[0-9]+$/ {print;exit}')
 [[ -z $found ]] || vm_host=$found
fi
remote="$vm_user@$vm_host"
ready=false
for ((attempt=0;attempt<18;attempt++)); do
 if [[ -x $utm ]]; then
  candidate=$("$utm" ip-address "$vm_id" 2>/dev/null | /usr/bin/awk '/^192\.168\.64\.[0-9]+$/ {print;exit}' || true)
  if [[ -n $candidate ]]; then vm_host=$candidate;remote="$vm_user@$vm_host";fi
 fi
 if ssh "${ssh_args[@]}" "$remote" true 2>/dev/null; then ready=true;break;fi
 echo 'Attendo SSH nella VM...';sleep 5
done
$ready || { echo "VM non raggiungibile: $remote. Avvia Ubuntu arm e riprova." >&2;exit 2; }
if [[ $mode == --check ]]; then
 ssh "${ssh_args[@]}" "$remote" 'set -e; cd /home/navy78/retrorun-os-rg351p; sdk="$PWD/build.RetroRunOS-RG351P.aarch64/toolchain"; test -x "$sdk/bin/aarch64-libreelec-linux-gnueabi-g++"; "$sdk/bin/fakeroot" -- sh -c '\''test "$(id -u)" = 0'\''; LD_LIBRARY_PATH="$sdk/lib" "$sdk/bin/python3" -c '\''import jinja2,markupsafe,elftools'\''; echo "VM, SDK, Python e fakeroot: OK"; git status --short; df -h .'
 exit
fi
if [[ $mode == --download-last ]]; then
 stamp=$(ssh "${ssh_args[@]}" "$remote" 'for d in $(find /home/navy78/retrorun-builds -maxdepth 1 -type d -name "20??????-??????" | sort -r); do if test -f "$d/exit-status" && test "$(cat "$d/exit-status")" = 0 && test -f "$d/verification.json"; then basename "$d";break;fi;done')
 [[ -n $stamp ]] || { echo 'Nessuna immagine verificata disponibile.'; exit 2; }
elif [[ $mode == --resume ]]; then
 stamp=${2:?Indica l’ID della build}
else
 source="$client/source"
 if [[ ! -d $source/.git ]]; then git clone --single-branch --branch main https://github.com/navy1978/retrorun-os.git "$source";fi
 [[ -z $(git -C "$source" status --porcelain) ]] || { echo "Checkout Mac modificato: $source. Conservato senza sovrascriverlo.";exit 2; }
 git -C "$source" pull --ff-only origin main
 stamp=$(date +%Y%m%d-%H%M%S)
 incoming="/home/navy78/retrorun-builds/incoming/$stamp"
 bundle="$client/$stamp.bundle"
 git -C "$source" bundle create "$bundle" refs/heads/main
 ssh "${ssh_args[@]}" "$remote" "mkdir -p '$incoming' '/home/navy78/retrorun-builds/$stamp'"
 scp "${ssh_args[@]}" "$bundle" "$remote:$incoming/source.bundle"
 scp "${ssh_args[@]}" "$source/tools/build-retrorun-vm.sh" "$remote:$incoming/runner.sh"
 ssh "${ssh_args[@]}" "$remote" "nohup bash '$incoming/runner.sh' '$incoming/source.bundle' '$stamp' > '/home/navy78/retrorun-builds/$stamp/runner.log' 2>&1 < /dev/null &"
 printf '%s\n' "$stamp" > "$client/last-build"
fi
[[ $stamp =~ ^[0-9]{8}-[0-9]{6}$ ]] || { echo 'ID build non valido.';exit 2; }
report="/home/navy78/retrorun-builds/$stamp"
echo "Build P/M: $stamp. Log VM: $report/build.log"
echo "Se chiudi il Terminale, la build continua. Riprendi con: $0 --resume $stamp"
while true; do
 status=$(ssh "${ssh_args[@]}" "$remote" "if test -f '$report/exit-status'; then cat '$report/exit-status';elif test -f '$report/runner.pid' && ! kill -0 \$(cat '$report/runner.pid') 2>/dev/null;then echo aborted;else echo running;fi") || { echo "Connessione interrotta. Riprendi con --resume $stamp";exit 2; }
 if [[ $status != running ]]; then
  [[ $status == 0 ]] || { ssh "${ssh_args[@]}" "$remote" "tail -35 '$report/build.log'";echo "Build fallita: $report/build.log";exit 1; }
  break
 fi
 ssh "${ssh_args[@]}" "$remote" "test ! -f '$report/build.log' || tail -1 '$report/build.log'"
 sleep 10
done
image=$(ssh "${ssh_args[@]}" "$remote" "cat '$report/image-path.txt'")
[[ $image == /home/navy78/retrorun-os-rg351p/target/*.img.gz ]] || { echo 'Percorso immagine non valido.';exit 2; }
output="$HOME/Downloads/RetroRunOS-RG351PM-$stamp"
mkdir -p "$output"
scp "${ssh_args[@]}" "$remote:$image" "$output/"
for name in SHA256SUMS verification.json source-manifest.json build.log; do scp "${ssh_args[@]}" "$remote:$report/$name" "$output/";done
(cd "$output"; /usr/bin/shasum -a 256 -c SHA256SUMS)
/usr/bin/gzip -t "$output/$(basename "$image")"
printf '\nIMMAGINE PRONTA: %s\n' "$output/$(basename "$image")"
printf 'Verificata e copiata. Nessuna scheda SD è stata scritta.\n'
