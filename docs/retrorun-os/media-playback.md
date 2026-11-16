# RG351MP media playback

The launcher keeps its SDL controller mapping while an external mpv process owns
the display/audio. Player control and the small information/loading panel use
mpv JSON IPC; no libmpv, new decoder implementation, webview or Lua is required.

For RG351MP, the 10 November test image packages MPP 1.1.0, FFmpeg Rockchip
6.1 and the existing mpv 0.35 source with RKMPP device-context compatibility
fixes. See [exact sources and validation limits](media-candidate/README.md).
FFmpeg enables the Rockchip MPP package and libdrm. The
vendor 4.4 kernel exposes `/dev/vpu_service`; the pinned MPP source supports both
this legacy interface and RK3326. Only RG351MP is covered by the current test-image procedure.
mpv enables EGL/DRM GPU output, allowing DRM PRIME decoded frames to reach the
GPU without a software copy. The legacy-GBM patch makes newer modifier entry
points optional, retaining the existing non-modifier surface path for vendor
Mali. Do not replace device Mali libraries with a different build to satisfy
these symbols.

The launcher requests `--vo=gpu --gpu-context=drm --hwdec=rkmpp`. Unsupported
codecs fall back to software decoding through mpv. `RETRORUN_MPV_SOFTWARE=1`
retains the old plain DRM output as an explicit recovery path (without OSD).
The small OSD is rendered by mpv, avoiding simultaneous SDL/KMS ownership.

Verified on RG351MP kernel 4.4.189 with generated content: MPP decoded 150 H.264
1080p frames; the full player reported `Using hardware decoding (rkmpp)` and
`VO: [gpu] 1920x1080 drm_prime[nv12]`, ALSA audio, and normal exit. One IPC sample
reported zero decoder drops, one output drop and A/V difference 0.000083 seconds.
This is a sample, not a guarantee for all live streams or codec profiles.
Two scripted B-exit cycles restored identical 640×480 launcher list/selection
pixels. The OSD was inspected at native resolution with synthetic channel/battery
data; the actual launcher samples the real battery using its existing backend.

The pinned mpv 0.35 source still needs a separate maintenance and security review
before 1.0. The packaged November test image includes the newer decoder stack
without runtime overlays; clean-card hardware verification remains required.
