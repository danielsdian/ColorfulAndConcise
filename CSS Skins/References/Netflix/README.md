# Netflix — Reference Screenshots

Screenshots of the **real Netflix UI** used as the visual target for
[`netflix.css`](../../netflix.css). Agents compare these against live
SELection screenshots (with the skin injected) when validating fidelity.

## Naming convention

Use lowercase, hyphenated names describing the screen:

- `home-hero.png` — home page with featured hero
- `home-rows.png` — home page media rows / cards
- `title-page.png` — title detail page
- `player-osd.png` — video player with on-screen controls
- `search.png` — search page / input
- `mobile-home.png` — mobile home (if applicable)

## Notes

- Keep screenshots reasonably sized (full-window captures are fine).
- These are reference material only — never ship them as part of the skin.
- Test screenshots of SELection itself still go to `%TEMP%` and are deleted
  afterwards (see `AGENTS.md` §5); only Netflix reference prints live here.
