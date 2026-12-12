# Netflix — Reference Screenshots

Screenshots of the **real Netflix UI** used as the visual target for
[`netflix.css`](../../netflix.css). Agents compare these against live
SELection screenshots (with the skin injected) when validating fidelity.

## Organization and naming

Screenshots are grouped by device and screen. Filenames use lowercase English
and hyphens so they are easy to scan and sort:

- `desktop/` — browser captures of Netflix on desktop
- `mobile/` — Netflix mobile app captures
- `profiles/` — profile picker
- `player/` — playback screen and controls
- `title/` — title details, split by trailer, about, episodes, and similar titles

Use descriptive names such as `home-hero.png`, `home-rows.png`,
`title-details.png`, and `player-osd.png` within those folders. Keep related
screens together; add a short suffix when a screen captures a distinct state.

## Notes

- Keep screenshots reasonably sized (full-window captures are fine).
- These are reference material only — never ship them as part of the skin.
- Test screenshots of SELection itself still go to `%TEMP%` and are deleted
  afterwards (see `.github/instructions/vscode.instructions.md`); only Netflix reference prints live here.
