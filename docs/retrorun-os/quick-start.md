# RetroRun OS quick start

1. Choose the image for your handheld from the [device table](../../README.md#device-support).
2. Back up the microSD card, then write the matching `.img.gz` to it with a disk imaging tool. This erases the selected card.
3. Power on with the card inserted. Keep power connected while first start prepares the **GAMES** partition.
4. Add your own games and BIOS files to GAMES. See [systems and folders](systems.md) and [storage](storage.md).

## Connect from a computer

In the launcher open **Tools → Settings → System → Internet connection → Local network**.

- **Samba.** Set the Samba password, then enable Samba. Connect to `smb://<console-ip>/GAMES` with user `games`.
- **Local discovery.** Turn it on to use `smb://<hostname>.local/GAMES` on the local network.
- **SSH / SFTP.** Use `ssh root@<console-ip>`. The same menu lets you change the SSH password or disable SSH and SFTP.

If an issue persists, include the console model, image version, steps and relevant log lines in a [GitHub issue](https://github.com/navy1978/retrorun-os/issues).

## Update an installed system

On an image with update inbox support, copy one trusted RetroRunOS update `.tar`
for your build target to `GAMES/update`. Keep its original filename and reboot
with power connected. The installer checks the two payload checksums and the
target model before writing the firmware. An attempted archive is removed from
the inbox. Use the image build's published checksum to verify the download.

## Launcher music

Open **Tools → Settings → Audio** to change background music, its independent
volume and source priority. Choose a theme soundtrack in **Appearance → Theme track**.
To play your own tracks, copy
MP3, FLAC, Ogg Vorbis, MOD, XM, IT or S3M files to `GAMES/bgm`. The default
priority plays those files first. **UI sounds** controls the sound effects
independently of background music.
