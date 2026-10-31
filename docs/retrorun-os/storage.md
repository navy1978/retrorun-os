# Desktop-readable storage and first-start status

New images use a dedicated exFAT GAMES partition. Alpha2 successfully created
GAMES on the physical RG351MP, but normal boot exposed a missing `blkid`
executable in the initramfs. Alpha3 includes that command and validates its
presence at image build time. Alpha4 then exposed BusyBox standalone ash choosing
its own `blkid` applet, which does not implement the value-only options expected
by the mount hook. Alpha5 explicitly invokes `/usr/sbin/blkid` for both probes.
Two real RG351MP restarts passed, including one after retiring the temporary
GAMES recovery service. No partition or game data was reformatted for the update.
Existing alpha1 cards are not migrated in place.

## Layout and desktop paths

| Area | Layout |
| --- | --- |
| Bootloader reservation | First 16 MiB, preserved |
| Partition 1: RETRORUN | 256 MiB FAT32 boot files |
| Partition 2: STORAGE | Fixed 1 GiB ext4 for configuration, caches and updated cores |
| Partition 3: GAMES | Remaining aligned capacity, exFAT; at least 1 MiB unused tail |

GAMES is created during the first boot on RG351MP, followed by an automatic
reboot. A second reboot may be needed if the kernel cannot immediately discover
the new partition. Boot the freshly flashed card once before expecting GAMES to
appear in a desktop card reader. Normal boots do not format or resize anything.

GAMES contains only the reviewed ROM-system directories plus shared user data:

| Desktop path on GAMES | Stable console path |
| --- | --- |
| `gb`, `nes`, `dreamcast`, etc. | `/storage/roms/<system>` |
| `bios` | `/storage/bios` |
| `saves` | `/storage/saves` |
| `screenshots` | `/storage/screenshots` |

The last three console paths are relative symlinks **on ext4**, pointing inside
`/storage/roms`. No symlinks or executable permissions are required on exFAT.
Artwork and gamelist XML remain beside ROMs. The generated `systems.list` creates
13 ROM/save system directories; unsupported AmberELEC folders and its legacy
`update` directory are not provisioned. Stable cores remain read-only under
`/system/cores`; optional overrides stay on ext4 under `/storage/cores`.
Existing ext4 prototypes retain their original directories/configuration. Setup
never replaces a pre-existing data directory with a symlink.

## Optional second SD on RG351MP

Insert or remove the second card only while the device is powered off.
At boot, a second SD takes priority over the boot-card GAMES partition, using
AmberELEC's p3, p1, then whole-device order. exFAT and ext4 are supported; an
existing card does not need a particular label. No second card is formatted,
resized, merged with the first card, or populated with copied game data.

The selected card is mounted at `/storage/roms` (`/roms`). ROMs, BIOS, saves and
screenshots therefore follow that card; device settings and account configuration
remain on the boot card. Without SD2, the boot-card GAMES partition is used.
If a present SD2 is unsupported or cannot be mounted read-write, GUI startup is
blocked while configured network/SSH recovery remains available. Power off and
remove/fix the card to recover; do not unplug it while games are running.
There is no supported hot-swap mode or automatic migration of existing saves.
The first-boot partitioning transaction always targets the owned boot card,
even when a second card is inserted.

See [source analysis and validation](second-sd-analysis.md). Hardware validation
with two physical cards remains pending.

## Implementation and ownership

The RG351MP kernel already enables `CONFIG_EXFAT_FS=y`. The existing `exfat`
package at `66747e2df0771b23ea30cbef3767f2b72488e914` supplies native formatting and
checking tools through its no-FUSE patch. The inherited EXFAT option remains off
to avoid also installing the overlapping exfatprogs suite. No new daemon, FUSE
process, thread or per-frame work is introduced.

The libc-only `retrorun-storage-plan` reads a short factory descriptor and MBR.
The descriptor is plain data, never shell code:

```text
RRGS1 <decimal MBR disk signature> <p1 start> <p1 count> <p2 start> <p2 count>
```

`new DISK MARKER` refuses any existing third partition. `resume DISK MARKER`
inspects only an exactly matching third partition. Both modes validate disk
identity, boot/storage types and geometry, 512-byte logical sectors, MBR capacity,
minimum 256 MiB GAMES space and an aligned tail. They reject GPT, an unexpected
fourth partition, malformed/truncated descriptors and symlink inputs. The helper
opens inputs read-only and does not authorize formatting by itself.

`scripts/mkimage` seeds identical `.please_resize_me` and
`.retrorun-storage-layout` descriptors in the fixed ext4 partition. The RG351MP
first-boot service checks the device model and that mounted boot/storage belong
to the same card. It durably records ownership before adding partition 3:

1. `armed`: geometry validated, transaction owns the planned partition.
2. `formatting`: flushed before invoking the formatter.
3. `formatted`: filesystem checked and ready for a mount test.

An already-valid owned exFAT volume is checked and retained. Foreign filesystem
or label, failed checks, unexpected geometry, and unrecognized partial formatting
after the formatting phase stop initialization without reformatting. Partial
formats may require manual recovery; this deliberately avoids a destructive retry.
The kernel's partition start **and** size must match before formatting. If it
needs another boot to discover them, ownership survives that reboot.

After a successful mount test, the resize trigger is removed and synced before
the phase journal is removed. The permanent layout descriptor remains. The
initramfs then selects the games volume using the OS hook described below,
bypassing the legacy TF2 scan. Normal startup performs bounded device probes,
without fsck or ROM scans.

If initialization/mounting fails, base account/network/SSH setup remains available
when networking is configured. `games-ready` prevents GUI startup and ROM
provisioning underneath an unmounted directory. Recovery diagnostics are available
in the service journal. The transaction is specific to fresh images; it does not
shrink, migrate or reformat an existing expanded alpha1 data partition.

## Verification and build

Run the disposable-fixture tests on macOS or Linux, without root:

```sh
python3 -m unittest discover -s tests/retrorun-os  -v
```

They cover native geometry refusal, interruption/retry phases, foreign or damaged
filesystems, stale kernel geometry, repeat initialization, missing mounts/SSH
recovery, relative data symlinks and preservation of legacy files. External
partition/format commands in transaction unit tests are sandboxed stubs.

Additionally, the actual RG351MP passed a complete transaction against a sparse
RAM-file loop disk with real parted, FAT/ext4/exFAT tools, mounted partitions,
kernel exFAT, provisioning twice, write/unmount/read-only-remount/readback and a
repeat initialization that did nothing. Only fixture paths/device patterns were
adapted; reboot was stubbed. All temporary mounts/files/loop devices were removed.
No real SD repartitioning, formatting, reboot or flashing occurred during testing.
These checks do not substitute for physical power-cut testing or desktop access.

Build the complete candidate on the existing SDK-backed Linux VM:

```sh
cd /home/navy78/retrorun-os
RETRORUN_OS_SDK=/path/to/compatible/toolchain \
./tools/build-retrorun-os.sh
```

Hardware acceptance still required: boot the corrected image, check GAMES in
macOS/Windows/Linux, copy ROM/artwork, launch/return,
verify saves after reboot, then measure normal boot time. exFAT does not provide
POSIX permissions or filesystem journaling. A valid fallback image and backups
remain necessary when exercising interrupted writes or power loss.


## First-start screen

A factory-only `.retrorun-firstboot-pending` marker survives the storage reboot
and is removed after supported game folders are ready. The transient native
`retrorun-firstboot` program draws version, detected device, intended image
model/architecture, image type/profile and device match, followed by the current
setup stage. The numeric bar represents setup stages, not elapsed time or copied
bytes. Unknown progress uses `-` and displays “Working - please wait”.

The renderer writes one framebuffer update per stage and exits. It uses libc and
the existing OFL-licensed Terminus bitmap font, without SDL, a resident service
or timer. It currently supports the RG351MP 640×480 framebuffer. A failed stage
stays visible, with journal diagnostics and SSH recovery retained. Normal boots
without the pending marker do not launch this program. Device mismatch is also
rejected by the storage backend before partition operations; the screen itself
does not authorize formatting.
