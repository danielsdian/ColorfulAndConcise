# Roadmap

This roadmap describes what Colorful & Concise intends to do, and not do, over roughly the next year. It is a statement of intent, not a promise; discussion and ideas are welcome in [GitHub Issues](https://github.com/danielsdian/ColorfulAndConcise/issues).

## Planned

- **CSS skin fidelity:** compare the Paramount+ skin and the Globoplay player with the real services, and keep every skin close as the services change their look, with the same accessibility guarantees ([Accessibility Statement](ACCESSIBILITY.md)).
- **Screenshots:** add the PT-BR template import and the two mpv profiles to [`Screenshots/`](Screenshots/README.md), and recapture the Globoplay skin with its new look.
- **PT-BR release groups:** keep `SEL/trash-guides-ptbr.json` current as Brazilian release groups appear, change names or disappear, and review the short-tag expressions for false positives.
- **Formatter parity:** keep the English and PT-BR formatters in lockstep and adopt new AIOStreams formatter fields as they are released.
- **AIOStreams source review:** regularly review the AIOStreams source, using nightly as the base, for new features the project can use.
- **AIOStreams Community review:** regularly browse the items published on AIOStreams Community for inspiration and new features, respecting their licences.
- **mpv profiles:** track new `mpv` / `libmpv` releases and shader updates for the Alienware (dedicated GPU) and Lenovo (integrated GPU) profiles.
- **Project health:** keep the OpenSSF Scorecard high, keep every GitHub Action pinned and hash-locked, and work towards the higher OpenSSF Best Practices badge levels.

## Not Planned

- Versioned releases or packages: every component is served directly from `main` so users always get the latest version.
- Integrations with third-party apps outside AIOStreams and `mpv` (see the retired components in [`AGENTS.md`](AGENTS.md)).
- Bundling proprietary fonts or artwork from the services the skins are inspired by.
