## 1.6.0

- Mark forced/SDH per subtitle language and tag Open Matte (#151).

## 1.5.0

- Add an emoji-free English formatter (#132).

## 1.4.2

- One audio track per language, no repeated tags, shorter layout (#103).

## 1.4.1

- Show Dolby Vision compatibility ID and level (DV P8.1 L6) (#83).

## 1.4.0

- Drop the SEL tier line (#61).

## 1.3.0

- Confirmed PT-BR audio track SEL tier; formatters list original and preferred language audio, skip commentary (#58).

## 1.2.0

- Use AIOStreams' new formatter fields and quick filter packs; fix the Netflix synopsis selector (#53).

## 1.1.0

- Detect PT-BR dual audio, dub-only and dubbed releases correctly.
- Show the Dolby Vision profile (DV P5/P7/P8) when media info reports it.

## 1.0.0

- Initial release on AIOStreams Community.
- Clean multi-line metadata layout using `{tools.removeLine}` to avoid blank lines.
- Supports Debrid, Usenet, P2P, HTTP, YouTube, and Live indicators, SeaDex badges, and nSe star ratings.
- Displays probed audio/video tracks, HDR/Dolby Vision tags, binary file sizes (`GiB`/`MiB`), bitrate, age indicators, and NZB health status.
