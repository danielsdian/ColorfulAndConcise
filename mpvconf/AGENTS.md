# mpv Configuration Instructions

These rules apply to all files in this directory.

## mpv / libmpv Profiles (`mpvconf/`)

- Do not guess option names or values. For an option, profile condition or shader hook not already used here, search the official mpv manual (<https://mpv.io/manual/stable/>) for it.
- For practical configuration examples and profile patterns, consult <https://deepwiki.com/dyphire/mpv-config/2.1-mpv-configuration-(mpv.conf)>.
- **`mpvconf/alienware/`:** Tuned for dedicated GPU (`RTX 4070 8GB`, `vo=gpu-next`, `gpu-api=d3d11`), custom GLSL shader chain (`01_CfL_Prediction.glsl` → `02_FSRCNNX_x2_16-0-4-1.glsl` → `03_SSimDownscaler.glsl`), multi-display conditional profiles, and `scripts/auto-shader-fallback.lua`.
- **`mpvconf/lenovo/`:** Keep lightweight for integrated graphics without heavy neural shader overhead.
- The shaders are third-party copies pinned in `.github/scripts/upstream.json`: never edit them by hand. A new shader needs an entry there (`validate.py upstream`), besides `THIRD_PARTY_NOTICES.md` and `REUSE.toml`.
- All `.lua` scripts must compile cleanly under **Lua 5.4** (`luac -p`).
