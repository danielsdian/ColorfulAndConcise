# Accessibility

**Colorful & Concise** provides custom stream formatters, CSS themes, and `mpv` player configurations for AIOStreams and desktop media playback. Everyone who uses or contributes to this project should be able to browse catalogs, read stream details, and control playback comfortably.

This document outlines our accessibility goals, what contributors should check before submitting changes, how to report barriers, and known limitations in the current files.

## Priorities

We focus on practical usability improvements across visual themes and metadata templates:

- **Readable Contrast & Hierarchy:** Maintaining clear text contrast and visual separation on dark backgrounds in the CSS skins (`CSS Skins/*.css`) and formatter layouts.
- **Keyboard & Focus Visibility:** Preserving visible focus outlines and predictable navigation order when moving through tabs, catalogs, and web player controls with a keyboard. Every CSS skin draws a 2px white focus ring on every control reached by keyboard or remote (catalog cards keep their own ring).
- **Reduced Motion:** When the operating system asks for reduced motion (`prefers-reduced-motion: reduce`), every CSS skin turns off transitions, animations, and the hover/focus zoom on cards and player controls.
- **Scannable Metadata:** Keeping stream titles, resolution tags, audio formats, and language indicators structured in both English and Brazilian Portuguese without overlapping text on smaller screens.

We use WCAG 2.1 Level AA contrast and focus guidelines as an aspirational design target when updating CSS themes, rather than a verified conformance claim.

## Contributor expectations

When submitting Pull Requests that affect visual presentation or user-facing text:

- **CSS Changes (`CSS Skins/`):** Verify that text remains legible against dark surfaces, interactive controls stay reachable via keyboard (`Tab` / `Enter`), and layout adjustments do not clip elements on desktop or mobile viewports.
- **Formatter Changes (`*.json`):** Ensure labels remain clear and avoid unnecessary visual clutter that obscures essential stream details (resolution, audio, or language).
- **Pull Request Evidence:** Describe how the change was tested (browser, viewport size, or client) and include before-and-after screenshots for visual adjustments when possible.

## Reporting accessibility issues

If you encounter a barrier—such as unreadable text, clipped controls, broken keyboard navigation, or confusing formatter output—please open an issue using our [Bug Report](https://github.com/danielsdian/ColorfulAndConcise/issues/new?template=bug_report.yml) template.

To help us reproduce and fix the issue quickly, please include:

- The affected file or view (for example, `CSS Skins/netflix.css` or `Sterzeck_formatter_ptbr.json`)
- What you were trying to do and what happened instead
- Your browser, operating system, client app, and any assistive technology used

Screenshots or screen recordings are optional, and you never need to disclose personal or disability information to report a barrier.

### Severity

During triage, the maintainer assigns severity based on how strongly the issue affects completing a task:

- **High:** Blocks navigation, hides essential playback or menu controls, or makes core stream information unreadable.
- **Medium:** Causes overlapping text, unclear focus states, or partial clipping that requires extra steps or workarounds.
- **Low:** Minor spacing issues, visual polish, or non-blocking label verbosity.

### How we respond

- **Acknowledgement:** You will receive an initial response within **72 hours** confirming receipt of your report.
- **Updates & Workarounds:** We provide status updates at least once a week while investigating a fix and share immediate workarounds (such as disabling a custom CSS override) whenever available.
- **Verification:** Once a fix is pushed to `main`, we will comment on the issue so you can verify whether the barrier is resolved in your environment.

## Ownership and maintenance

This repository is maintained by `@danielsdian`. Accessibility considerations are reviewed whenever major changes are introduced to a CSS skin or formatter template, and this document is reviewed periodically as new configurations are added.

## Supported environments

Current themes and configurations are manually tested in the following environments:

- **Desktop Web:** Google Chrome and Microsoft Edge on Windows 11 (mouse and keyboard navigation)
- **Mobile Viewports:** Responsive browser viewports in AIOStreams / SELection
- **Desktop Media Player:** `mpv` on Windows 11 with keyboard shortcuts

Dedicated screen reader software and TV remote/D-pad combinations have not yet undergone formal evaluation.

## Known limitations

- **Formatter symbol and icon density:** `Sterzeck_formatter.json` and `Sterzeck_formatter_ptbr.json` use compact icons and visual separators to fit stream metadata onto small screens, which may sound verbose when read aloud by screen readers. *Workaround:* For a plainer readout, use the emoji-free English formatter (`Formatter/Sterzeck_formatter_mono.json`) or one of AIOStreams' built-in plain-text presets.
- **Custom CSS layout assumptions:** Each skin is designed for `top-tabs` navigation (the TV apps' side rail is styled too) and its recommended palette and catalog shape (see the README compatibility guide); other navigation layouts or uncommon screen ratios may experience clipped elements. *Workaround:* Remove or disable the custom CSS skin in AIOStreams settings to restore the default interface.
- **No formal assistive-technology audit:** Screen readers (such as NVDA, VoiceOver, or TalkBack) have not been systematically tested against the custom CSS overrides.

## Feedback and improvements

Suggestions for improving this accessibility statement or making the project easier to use are always welcome. You can share ideas through our [Feature or Release Group Request](https://github.com/danielsdian/ColorfulAndConcise/issues/new?template=feature_request.yml) template or open a Pull Request directly. For active barriers, please use the reporting process above.
