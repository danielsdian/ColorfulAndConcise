# CSS Skins — Reference Screenshots

Screenshots of the **real services' UIs** used as visual targets for the
skins in [`CSS Skins/`](../). Agents compare these against live SELection
screenshots (with the skin injected) when validating fidelity.

## Organization

One folder per service, grouped by device and screen. Filenames use
lowercase English and hyphens so they are easy to scan and sort:

- `Netflix/desktop/` — browser captures of Netflix on desktop
- `Netflix/mobile/` — Netflix mobile app captures
- `Netflix/profiles/` — profile picker
- `Netflix/player/` — playback screen and controls
- `Netflix/title/` — title details, split by trailer, about, episodes, and similar titles
- `Apple TV/desktop/` — browser captures of Apple TV on desktop
- `Apple TV/title/` — title details, split by hero, trailers, related, and about
- `Apple TV/player/` — playback screen and controls

Use descriptive names such as `home-hero.png`, `home-rows.png`,
`title-details.png`, and `player-osd.png` within those folders. Keep related
screens together; add a short suffix when a screen captures a distinct state.

## Notes

- Keep screenshots reasonably sized (full-window captures are fine).
- These are reference material only — never ship them as part of the skin.
- Test screenshots of SELection itself still go to `%TEMP%` and are deleted
  afterwards (see `.github/instructions/vscode.instructions.md`); only real-service reference prints live here.
