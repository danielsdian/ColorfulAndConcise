# CSS Skins Instructions

These rules apply to all files in this directory.

## Upstream Documentation

- When a selector or theme variable is not already used by a skin, check <https://aiostreams.org/reference/web-app-css/> (AIOStreams web app themes, custom CSS syntax and SELection UI structure).

## Sources and build (all skins)

- The top-level `CSS Skins/<name>.css` files are **built**, committed outputs: do not edit them. Edit `CSS Skins/src/`, run `python .github/scripts/build_skins.py`, and commit sources and outputs together. `validate.py css` fails when they differ.
- `src/base/NN-*.css` holds the rules every skin shares, concatenated in file name order (each file's final newline is not part of the output).
- `src/themes/<name>.css` fills the base: `/* @token name: value */` replaces `{{name}}` (`prefix` of the skin's variables, `accent-name`, `page`, `surface`), and the lines between `/* @slot name */` and `/* @end */` replace that marker line of the base. A slot a theme leaves out is empty.
- Move a rule to the base only when every skin agrees on it (after token replacement). Fix a shared rule once, in the base.
- A block that several skins have, but not all of them, goes in `src/shared/<name>.css`; each of those themes pulls it in with a `/* @include name */` line inside the slot. Shared files may use tokens, but not includes, and every shared file must be included by some skin. Never paste the same block into a second theme: include it. To change it for one skin only, replace that theme's include line with its own copy.
- A new skin is one theme file: copy the closest theme, rename its `prefix`, and change its tokens and slots.
- The Netflix theme ends with the ~48 KB Base64 font (slot `font`): search it with `rg -M 200` and read it by line range.

## CSS Skin Compatibility Matrix (all skins)

Every skin must record its recommended app palette and catalog card shape here and in the README "CSS Skin Compatibility Guide" — do not leave users guessing.

| Skin | App palette | Catalog shape | Navigation |
| :---- | :---- | :---- | :---- |
| Netflix (`netflix.css`) | Crimson preset; the skin sets its own `#E50914` on `#141414`, surfaces `#181818`/`#232323` | Landscape on desktop (wide, 16:9); Poster on mobile (2:3) | Top tabs, Top bar: Bar |
| Apple TV (`apple-tv.css`) | Custom, no preset: Accent `#1f1f1f`, Background `#050a0d` | Poster primary (2:3, generous radius); Landscape secondary (wide, 3:2) | Top tabs, Top bar: Bar |
| Prime Video (`prime-video.css`) | Custom, no preset: Accent `#1a98ff`, Background `#00050d` | Landscape primary (16:9); Poster on mobile (2:3) | Top tabs, Top bar: Bar |
| Disney+ (`disney-plus.css`) | Custom, no preset: Accent `#0063e5`, Background `#17171b` | Landscape primary (16:9); Poster secondary (2:3) | Top tabs, Top bar: Bar |
| HBO Max (`hbo-max.css`) | Custom, no preset: Accent `#ffffff`, Background `#000000` | Poster primary (2:3); Landscape secondary (16:9) | Top tabs, Top bar: Bar |
| Globoplay (`globoplay.css`) | Custom, no preset: Accent `#d1022b`, Background `#1f1f1f` | Poster primary (2:3); Landscape secondary (16:9) | Top tabs, Top bar: Bar |
| Paramount+ (`paramount-plus.css`) | Custom, no preset: Accent `#0064ff`, Background `#000000` | Landscape primary (16:9); Poster secondary (2:3) | Top tabs, Top bar: Bar |

When adding a skin: write `CSS Skins/src/themes/<name>.css` and build it, which creates `CSS Skins/<name>.css` — validation and changelog generation pick it up automatically (`<name>_changelog.md` is created on its first change on `main`; do not create it by hand). Then add its row to this matrix and to the README guide, state the palette/shape in the CSS header comment, and validate live with that exact combination (see the live-validation steps below). Also add it to [`CSS Skins/README.md`](README.md) (a block with the same fields as the others: illustration, File, Look, Player, Links and the raw address; update the skin count there and in the root README), add its illustration to `Screenshots/art/`, `.github/PULL_REQUEST_TEMPLATE.md`, and the skin dropdowns in `.github/ISSUE_TEMPLATE/bug_report.yml` and `feature_request.yml`. Do not commit screenshots of the real services: they are not covered by REUSE.toml and fail `validate.py reuse`. Non-skin CSS must not live at the top level of `CSS Skins/` (use a subfolder), or it will be treated as a skin.

## Accessibility (all skins)

- Every skin ends its styles with the shared accessibility block: a visible `:focus-visible` outline on every control (catalog cards keep their own focus ring) and a `@media (prefers-reduced-motion: reduce)` block that stops transitions, animations, and hover/focus zooms. Keep it after the other rules so it wins (in `netflix.css` it closes section 11, before the font). Never add `outline: 0` or `outline: none` to a `:focus-visible` state, and add any new `transform` hover/focus effect to the reduced-motion block. Never write the word `behavior` anywhere in a skin, not even in `scroll-behavior` or a comment: AIOStreams Community rejects the upload as script-running CSS (`validate.py css` enforces this, along with `expression()`, `-moz-binding` and `javascript:`). See `ACCESSIBILITY.md`.

## TV apps and the version list (all skins)

- The home hero has two layouts. The rotating one is a box; the one that follows the selected card (`[data-ui="hero"][data-follow]`, used on TVs and wide screens) has its artwork behind the whole window. Give hero size, margin, border or `overflow` only to `[data-ui="hero"]:where(:not([data-follow]))`: applied to the follow layout they push the rows off screen and cut the cards. Check both layouts at 1280x720 with `data-tv`. The app pads `[data-page]` itself by the top bar and the floating rail: a rule that removes that padding must also account for `--top-bar` and `--side-bar`, so test with the padding on the `[data-page]` element.
- TV apps set `html[data-tv]` (LG, Samsung, Android TV). Each skin keeps a short TV block just before its accessibility block: no `backdrop-filter` on the skin's own translucent surfaces (list every new blur there), solid fills instead, and a thicker focus outline. Put TV-only motion tweaks inside `@media (prefers-reduced-motion: no-preference)` so the reduced-motion block still wins.
- TV apps default to the side rail (`[data-ui="tv-rail"]`, `html[data-nav="tv-rail"]`), so every skin styles it in section 04, open and closed (the closed docked rail draws icons as spans in an `aria-hidden` column), docked and floating (`data-shape="floating"`). Do not change its widths or `pointer-events`.
- Section 09 styles `version-badge` for any linked badge pack (one height and radius, images fill the frame) and dims `versions-quick-filter[data-empty]`. Style badges there, never by shipping a badge pack.

## Netflix CSS Skin (`CSS Skins/netflix.css`)

- **Goal: emulate the real Netflix UI as faithfully as possible** — palette (`#141414` background, `#181818/#232323` surfaces, `#E50914` red), typography, hero, rows/cards, title page, player/OSD, and dialogs should match Netflix's look and behavior, not merely "look dark". When in doubt, compare against Netflix itself and prefer the Netflix-faithful choice over a generic dark theme.
- Design targets AIOStreams / SELection with **`top-tabs`** navigation (Top bar style: **Bar**) and a dark palette: the skin sets `#E50914` itself; the app's **Crimson** preset is `#8c1d1d` on `#0c0d10`.
- **Recommended setup:** Crimson preset palette + **Landscape** catalogs on desktop (wide 16:9 cards) and **Poster** catalogs on mobile (2:3 cards) — see the compatibility matrix above.
- Verify selector specificity and avoid clipping interactive controls on both desktop and mobile viewports.
- Preserve the app's native profile/menu indicator. Do not add synthetic symbols with `::before`/`::after` to `[data-ui="top-tabs-end"]`; verify any Unicode text in the CSS remains valid UTF-8 to avoid mojibake.
- Typography uses **Inter** (SIL Open Font License 1.1) as the free stand-in for the proprietary Netflix Sans. Keep it to one embedded Base64 WOFF2 `@font-face`: the Latin subset, variable `wght` axis instanced to **400–700**, with `size-adjust: 96.5%` so text width and wrapping stay close to Netflix Sans. This keeps `CSS Skins/netflix.css` far below the AIOStreams Community upload limit of **262,144 bytes**. Keep `--nflx-font` pointed at `"Inter"`, and do not add filesystem font URLs or duplicate font faces. Keep the `@font-face` as the **last section** of the file (section 12): its Base64 line is about 48 KB, so the styles above it stay readable without loading the font data. Agents should read `netflix.css` by section or line range and stop before section 12 unless the task is about the font.
- Never embed Netflix Sans or any other proprietary font: Netflix Sans is copyrighted by Netflix/Dalton Maag and has no license for redistribution. Only add or replace embedded font files when the license explicitly permits web embedding and redistribution with this repository, and keep its license text next to the skin (Inter's is `CSS Skins/fonts/Inter-OFL.txt`) plus a copyright comment above the `@font-face`. Do not embed `NetflixSans-Icon.ttf`, change `[data-ui="brand-logo"]`, or otherwise replace the original AIOStreams logo with Netflix branding.
- Backdrops fill the hero or title card edge-to-edge and clip to its rounded corners. Show the static artwork first, then keep the autoplay trailer inside that same media area when it replaces the artwork; do not let a title trailer cover the whole page.
- When reviewing typography changes, inject the CSS in Edge and verify that `document.fonts` loads the embedded Inter face (400–700) and the computed page font uses `"Inter"`. Compare typography and wrapping against the real Netflix UI on desktop and mobile.
- Before live validation in SELection, open Settings → Interface → Navigation and set **On wide screens** to **Top tabs**, then **Top bar** to **Bar**. The Top bar choice appears after selecting Top tabs. This preference is kept on the device, so use the designated test browser/profile and avoid changing the maintainer's normal profile when possible.
- Validate changes live in the SELection web app before considering them done.
- **Visual comparison:** when validating, capture SELection screenshots (skin injected, saved under `%TEMP%`, as `.github/instructions/vscode.instructions.md` requires) and compare them side-by-side with the real Netflix UI — palette, hero treatment, card shape/radius, typography, spacing, and player/OSD. Report concrete divergences (e.g. hero corner radius, button shape) rather than a generic "looks close".

## Apple TV CSS Skin (`CSS Skins/apple-tv.css`)

- Emulate the real Apple TV UI: charcoal `#1f1f1f` page surfaces, a black top bar with centered navigation and an outlined search field (labelled `Search`, or `Buscar` in Portuguese), white accents, an inset featured hero with wide title backdrops, and generously rounded catalog cards. Preserve the app's native settings and profile actions.
- **Recommended setup:** custom theme with no preset — Accent `#1f1f1f`, Background `#050a0d` (Settings → Theme) — plus **Poster** catalogs as the primary shape (2:3 cards, generous radius); Landscape (wide 3:2) is secondary — see the compatibility matrix above.
- Use the platform system font stack. Do not add embedded fonts or other third-party assets unless their licenses explicitly allow web embedding and redistribution.
- Keep the original AIOStreams brand and all playback controls. Preserve wide-card metadata such as progress and episode details.
- For live review, open the maintainer-provided SELection test URL in Edge with the persistent test profile at `%USERPROFILE%\.playwright-mcp-profile`; don't put the private server URL or login credentials in CSS or committed docs. If the profile's session has expired, authenticate in the browser and keep the credentials out of scripts and files.
- Set **On wide screens** to **Top tabs** and **Top bar** to **Bar** in that test profile. Inject the local stylesheet only for the review; after client-side navigation settles, inject it again if the app replaced the page's style element. Never save the test CSS to the account.
- Compare the home hero and scrolled catalog rows at desktop (`1920x1080`) and mobile (`390x844`); check that title artwork, logos, actions, and navigation stay inside the viewport. Compare the title page and player/OSD against the real Apple TV UI as well. Use a safe test stream for player review when available; otherwise, play real content only with maintainer authorization. If no compatible stream is available, report the player as unvalidated. Save review screenshots only under `%TEMP%`; screenshots of the real services are not committed.
