---
applyTo: "mpvconf/**/*.glsl"
---

Follow [`mpvconf/AGENTS.md`](../../mpvconf/AGENTS.md) and the official [mpv manual](https://mpv.io/manual/stable/#glsl-user-shaders) for GLSL shader syntax, license attribution, and hook/binding conventions. All `.lua` scripts must compile under **Lua 5.4** (`luac -p`). Preserve third-party shader headers (CfL, FSRCNNX, SGSR, SSimDownscaler).