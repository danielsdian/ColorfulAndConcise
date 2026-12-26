# mpv / libmpv (AIOStreams Desktop)

## Profiles

Complete `mpv` configuration profiles tailored for **AIOStreams Desktop** (`0.26.1+` / `libmpv` + `mpv 0.42.0-dev`):

* **`mpvconf/alienware/` (Dedicated GPU — RTX 4070 8GB):**
  * **Default GLSL Chain:** `01_CfL_Prediction.glsl` (Chroma from Luma) → `02_FSRCNNX_x2_16-0-4-1.glsl` (neural luma upscaling) → `03_SSimDownscaler.glsl` (perceptual downscaling), backed by `ewa_lanczos4sharpest` residual scaling and `burkes` 8-bit error-diffusion dithering.
  * **Dynamic Performance Guard (`auto-shader-fallback.lua`):** Monitors frame drops outside seek/buffering grace windows and automatically steps down shader complexity (`Full` → `SGSR + Spline36` → `CfL Only` with the default FSRCNNX chain or ArtCNN C4F16; the heavier ArtCNN C4F32 chain steps to `ArtCNN C4F16` first), while switching to a lightweight pipeline on `≥48fps` streams.
  * **Multi-Display Conditional Profiles:** Automatically adapts HDR tone mapping to each display: the internal QHD+ 240Hz SDR panel (`[panel-hdr-to-sdr]`, 300 nits), the external 1080p SDR monitor (`[philips-236v4-hdr-to-sdr]`, 250 nits), dynamic HDR10+ metadata (`[auto-hdr10plus]`), and the 4K 120Hz TV, which receives HDR output at its own reported peak (`[lg-tv-hdr-atmos]` / `[lg-tv-sdr]`). SDR content keeps mpv's default peak.
* **`mpvconf/lenovo/` (Integrated GPU — Intel Iris Xe):**
  * **Lightweight GLSL Chain:** `01_CfL_Prediction.glsl` → `02_SGSR.glsl` (Snapdragon Game Super Resolution), with `spline36` scaling, single-pass debanding and blue-noise (`fruit`) dithering.
  * **Load Guards:** `[4k-native]` and `[high-fps-guard]` drop shaders and debanding on 4K or `≥48fps` streams; `[hdr-to-sdr]` tone-maps HDR to a 210-nit SDR target, and `[auto-hdr10plus]` uses HDR10+ metadata when present.
* **Third-party shaders:** authors and licenses are listed under [Credits & Acknowledgments](../README.md#-credits--acknowledgments) and in [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md).

## Setup

1. Copy the files from `mpvconf/alienware/` (including `mpv.conf`, `input.conf`, `scripts/`, and `shaders/`) or `mpvconf/lenovo/` (including `mpv.conf`, `input.conf`, and `shaders/`) into your **AIOStreams Desktop** `mpv` folder (**Settings → Player → mpv → mpv configuration** opens it), replacing the default `mpv.conf` the app creates there.
2. Under **Settings → Player → Video**, keep the built-in **Super resolution** and **Anime upscaling** disabled so they do not conflict with the custom GLSL shader chain.
3. _(NVIDIA Control Panel)_ Set **Monitor Technology = Fixed Refresh** for `aiostreams-desktop.exe` to prevent VRR brightness flicker during 24/25fps cinema playback.

## Keybindings

### Alienware Profile

`mpvconf/alienware/input.conf` provides instant runtime shader switching and A/B testing without restarting playback. `Ctrl+<digit>` works on any layout. `Ctrl+Shift+<digit>` is bound through the US layout symbols; on ABNT2, `Shift+6` is a dead key, so use `Ctrl+6`.

| Shortcut | Action | Description |
| :---- | :---- | :---- |
| `Ctrl+Shift+1` | **FSRCNNX 16-0-4-1** _(Default)_ | Activates `CfL_Prediction` + `FSRCNNX_x2_16-0-4-1` + `SSimDownscaler`. |
| `Ctrl+Shift+2` | **ArtCNN C4F16** | Switches to `CfL_Prediction` + `ArtCNN_C4F16` + `SSimDownscaler`. |
| `Ctrl+Shift+3` | **ArtCNN C4F32** | Switches to `CfL_Prediction` + `ArtCNN_C4F32` + `SSimDownscaler`. |
| `Ctrl+Shift+5` | **Purist Baseline (A/B)** | Applies `[purist-reference]` (bilinear scaling, no shaders, no deband, no dither). |
| `Ctrl+Shift+6` | **Restore Custom Pipeline** | Restores the active custom shader and post-processing chain. |
| `Ctrl+Shift+7` | **Reset Auto-Fallback** | Restores the optimal shader tier (`Full` or `High FPS`) after a frame-drop downgrade. |
| `Ctrl+Shift+8` | **Toggle Auto-Fallback** | Enables or disables `auto-shader-fallback.lua` runtime monitoring. |
| `Ctrl+Shift+0` | **HDR Diagnostics** | Shows the active tone mapping, target peak, gamma, HDR10+ detection and Dolby Vision profile (confirms `[auto-hdr10plus]`). |

### Lenovo Profile

`mpvconf/lenovo/input.conf` has no shader switching (the Lenovo chain is fixed); the A/B comparison and diagnostics use the same keys as the Alienware profile:

| Shortcut | Action | Description |
| :---- | :---- | :---- |
| `Ctrl+Shift+5` | **Purist Baseline (A/B)** | Applies `[purist-reference]` (no shaders, no deband). |
| `Ctrl+Shift+6` | **Restore Custom Pipeline** | Restores the custom shader and post-processing chain. |
| `Ctrl+Shift+0` | **HDR Diagnostics** | Same overlay as the Alienware profile (confirms `[auto-hdr10plus]`). |
