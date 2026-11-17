# Build an RG351P/M image from a Mac

Copy `tools/build-retrorun-macos.sh` to `~/Documents/build_retrorun.os`, mark it executable and run it in Terminal. The standalone command requires Git authentication for the private OS repository, the existing SSH key for the Ubuntu arm UTM VM, and its prepared SDK/cache. It starts the configured VM if needed, updates a separate Mac source clone from private main, transfers an exact Git bundle, fast-forwards the clean canonical P/M VM checkout under a build lock, runs OS tests and builds the image. It does not reset modified worktrees.

The VM job survives an SSH disconnect. `--resume BUILD-ID` resumes monitoring/copying; `--download-last` retrieves the newest verified result. `--check` checks SSH/SDK/fakeroot without building. The script blocks Mac sleep while running. No developer SSH key is embedded and no SD card is flashed. The resulting gzip image, checksum, source manifest, verification JSON and log are copied to a dated folder in Downloads and checked again on the Mac.

The OS source already contains a coherent export of all eight launcher components. Updating a separate launcher checkout alone does not update an image: commit/export/pin that source into OS main first. The historical MP VM checkout is kept separate.

Artifact verification checks actual MBR/FAT payloads, update-tar equality, board DTB/bootloaders, ELF dependencies, embedded initramfs, native firstboot font/rendering, package binaries and source identity. Physical boot remains a separate check.
