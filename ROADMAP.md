# Roadmap

This roadmap describes what Colorful & Concise intends to do, and not do, over roughly the next year. It is a statement of intent, not a promise; discussion and ideas are welcome in [GitHub Discussions](https://github.com/danielsdian/ColorfulAndConcise/discussions).

## Planned

- **More CSS skins:** new skins faithful to other streaming services' UIs, starting with **Prime Video** and **HBO (Max)**, each with reference screenshots under `CSS Skins/References/<service>/` and the same accessibility guarantees as the existing skins ([Accessibility Statement](ACCESSIBILITY.md)).
- **Apple TV skin screenshots:** add desktop screenshots of `apple-tv.css` to the README, like the Netflix skin has.
- **PT-BR release groups:** keep `SEL/trash-guides-ptbr.json` current as Brazilian release groups appear, change names or disappear, and review the short-tag expressions for false positives.
- **Formatter parity:** keep the English and PT-BR formatters in lockstep and adopt new AIOStreams formatter fields as they are released.
- **mpv profiles:** track new `mpv` / `libmpv` releases and shader updates for the Alienware (dedicated GPU) and Lenovo (integrated GPU) profiles.
- **Project health:** keep the OpenSSF Scorecard high, keep every GitHub Action pinned and hash-locked, and work towards the higher OpenSSF Best Practices badge levels.

## Not Planned

- Versioned releases or packages: every component is served directly from `main` so users always get the latest version.
- Integrations with third-party apps outside AIOStreams and `mpv` (see the retired components in [`AGENTS.md`](AGENTS.md)).
- Bundling proprietary fonts or artwork from the services the skins are inspired by.
