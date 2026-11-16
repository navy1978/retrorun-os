# RG351MP media candidate — 9 November 2026

The following stack was built separately and tested on RG351MP. The 10 November test-image recipes now package this stack directly under
`distributions/RetroRunOS/packages/{rkmpp,ffmpeg,mpv}`. The image still requires
clean-card hardware acceptance; it is not a universal stream compatibility claim.
Do not mix these libraries into an already-running player or upgrade MPP alone
under the old FFmpeg: that combination stalled in hardware decode tests.

| Component | Exact source revision | Downloaded source archive SHA-256 |
| --- | --- | --- |
| rockchip-linux/mpp, tag 1.1.0 | c08762ebfadeb4e986d2fed993bc7a54862d3ebe | 82da3d7ea5926021d48fcaf56cde2e6cb39c3eaad11e06f3cf2a9bfbb3133852 |
| nyanmisaka/ffmpeg-rockchip, 6.1 branch | 797387de1c9caa9170100d7217ee093d1897f750 | b416221effba60e0408a2c72884f7c7b16eb253357054e4fcd1fdd578f407e94 |
| mpv-player/mpv | 05bc366d18c72e94ee07448e2cfa28102e9c0766 | bb3563fb8c8a544ba1c31e43e751bf76156d5f13206b56f27d831b97ae634c7f |

Obtain the source archives from the named upstream GitHub repositories at those
immutable commits and verify hashes. Retain upstream notices/licenses and the
existing OS mpv compatibility patches. Apply the adjacent patch to mpv's
`video/decode/vd_lavc.c` before rebuilding against the new FFmpeg/MPP headers.
No custom decoder queue/backpressure patches from earlier experiments are used.

The patch prefers the codec's RKMPP hardware-device context when both context
methods are advertised, and keeps it separate from the renderer's DRM PRIME
interop context when their types differ. It does not add a CPU frame pass.

Build constraints used for the candidate:

- Existing aarch64 OS SDK/sysroot; `-mno-outline-atomics` for vendor userspace.
- Full MPP codec build, shared library. The SDK lacked `linux/dma-buf.h`; use the
  matching target kernel's UAPI header in a private build include directory,
  without modifying the SDK, installed system headers or kernel.
- FFmpeg shared, network/OpenSSL/zlib/bzip2/libdrm/rkmpp, no RGA or autodetected
  host libraries. Full software decoders retained. Diagnostic PNG/PCM encoders
  and MPEG-TS/Matroska/hash/null/image muxers were enabled for local comparisons.
- Rebuild the same mpv with DRM/EGL/GPU, SDL2 and ALSA; no Lua/JavaScript,
  libplacebo, libavdevice or libarchive. Pass the target sysroot explicitly to
  compiler and linker. Keep the existing GCC 15 union-padding compatibility flag.
- Stage the player and its MPP/FFmpeg libraries together in an isolated prefix.
  Set its library path only for this player, never system-wide.
- Deploy the launcher and matching frontend-backend ABI 7 together. The buffer
  controller belongs to that backend; a GUI-only update is insufficient.

Measured checks: an 88-second GPU zero-copy 1080p sample run ended normally without
software fallback; 24 IPC samples from that run recorded no dropped frames and
near-zero A/V offset. All 176 shared software/hardware frames in one packetized
comparison matched at the same PTS (hardware returned 10 additional pictures).
A separate 60-frame sample matched the software reference exactly. HEVC Main
8-bit was checked separately; this does not certify 10-bit/HDR or all codecs.
The user accepted VOD/live playback and the refined buffer controller. One later
live observation recorded 23 samples with hardware decode, no cache pauses or
frame drops and absolute A/V offset below 1 ms. This short observation does not
prove that adaptive buffering caused the improvement or that every stream works.

Before release: validate the complete packaged dependency closure and licenses,
and test longer live/VOD
sessions, corrupted/discontinuous inputs and other supported formats. Build and
physically verify a complete image; the temporary runtime overlay is insufficient.
Do not distribute captured subscription streams, source URLs or credentials.

The MPP packaging patch fixes debug-flag removal so it cannot truncate a
`-gnueabi` toolchain path. It changes build configuration only. Media builds
retain ordinary floating-point semantics instead of the global fast-math profile.
