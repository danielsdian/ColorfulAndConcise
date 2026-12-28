# Third-Party Notices

Original content in this repository (formatters, Stream Expressions, CSS skins, `mpv` configuration, Lua scripts and documentation) is distributed under the [MIT License](LICENSE). The files below come from other projects and keep their own licenses.

| File | Origin | Copyright | License |
| :---- | :---- | :---- | :---- |
| `mpvconf/*/shaders/01_CfL_Prediction.glsl` | [Artoriuz/glsl-chroma-from-luma-prediction](https://github.com/Artoriuz/glsl-chroma-from-luma-prediction) | João Chrisóstomo | MIT (full text in the file header) |
| `mpvconf/alienware/shaders/02_ArtCNN_C4F16.glsl`, `02_ArtCNN_C4F32.glsl` | [Artoriuz/ArtCNN](https://github.com/Artoriuz/ArtCNN) | João Chrisóstomo, Kacper Michajłow | MIT (full text in the file header) |
| `mpvconf/alienware/shaders/02_FSRCNNX_x2_16-0-4-1.glsl` | [igv/FSRCNN-TensorFlow](https://github.com/igv/FSRCNN-TensorFlow) | igv | LGPL-3.0-or-later ([text](LICENSES/LGPL-3.0-or-later.txt)) |
| `mpvconf/alienware/shaders/03_SSimDownscaler.glsl` | igv's [SSimDownscaler gist](https://gist.github.com/igv/36508af3ffc84410fe39761d6969be10), via [iwalton3/default-shader-pack](https://github.com/iwalton3/default-shader-pack) | igv | LGPL-3.0-or-later ([text](LICENSES/LGPL-3.0-or-later.txt)) |
| `mpvconf/*/shaders/02_SGSR.glsl` | Snapdragon Game Super Resolution v1 by Qualcomm, ported to mpv by [agyild](https://gist.github.com/agyild/7715b6b1f38427839d58f80884902cab) | Qualcomm Innovation Center, Inc. | BSD-3-Clause ([text](LICENSES/BSD-3-Clause.txt)) |
| `CSS Skins/netflix.css` and its source `CSS Skins/src/themes/netflix.css` (embedded `@font-face`) | [Inter](https://github.com/rsms/inter) 4.001, Latin subset | The Inter Project Authors | SIL OFL 1.1 ([text](CSS%20Skins/fonts/Inter-OFL.txt)) |

The shaders' pinned revision and SHA-256 are recorded in [`.github/scripts/upstream.json`](.github/scripts/upstream.json). `update-upstream.yml` proposes newer versions in a draft pull request.

The same licensing is recorded in machine-readable form in [`REUSE.toml`](REUSE.toml) ([REUSE 3.3](https://reuse.software/spec-3.3/)), checked in CI by `python .github/scripts/validate.py reuse`.

`LICENSES/LGPL-3.0-or-later.txt` also contains the GNU GPL v3 text, which the LGPL v3 builds on.

`SEL/trash-guides-ptbr.json` adapts the release-group lists from [marcosviniciusi/trash-guides-ptbr](https://github.com/marcosviniciusi/trash-guides-ptbr), credited in the README.
