// Tests for Regex/preferred-ptbr.json. AIOStreams runs the patterns as
// JavaScript regexes, so they are checked here with Node, the same way:
// "/source/flags" strings, tried in file order, the first match wins.
"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { test } = require("node:test");

const FILE = path.join(__dirname, "..", "..", "..", "Regex", "preferred-ptbr.json");
const DUAL = "PT-BR Dual Áudio";
const DUB = "PT-BR Dublado";

const entries = JSON.parse(fs.readFileSync(FILE, "utf8"));
// Flags AIOStreams accepts, minus "g" and "y", which make test() stateful.
const compiled = entries.map(({ name, pattern }) => {
  const parts = /^\/(.+)\/([imu]*)$/.exec(pattern);
  assert.ok(parts, `${name}: pattern must be written as /source/flags`);
  return { name, regex: new RegExp(parts[1], parts[2]) };
});
const firstMatch = (title) => compiled.find(({ regex }) => regex.test(title))?.name ?? null;

const CASES = {
  [DUAL]: [
    "Duna.Parte.Dois.2024.2160p.UHD.BluRay.REMUX.DV.HDR10+.TrueHD.Atmos.7.1.Dual.Áudio-BiOMA.mkv",
    "Oppenheimer (2023) 1080p WEB-DL Dual Audio Dublado 5.1.mkv",
    "Oppenheimer.2023.1080p.BluRay.DUAL.5.1.DUBLADO-RK.mkv",
    "Dublado.e.Legendado/Filme.2020.720p.DUAL.DUBLADO.mkv",
    "Movie.2021.1080p.WEB-DL.DUAL.PT-BR.H264.mkv",
    "Movie.2021.1080p.WEB-DL.Dual.Audio.PT-BR.EN.mkv",
    "[Fansub] Anime - 01 [1080p][Dual Audio][Portuguese].mkv",
    "Movie.2022.2160p.MULTi.Dublado.DDP5.1.mkv",
    "Movie_2022_DUAL_DUBLADO_1080p.mkv",
    // A bare DUAL tag counts.
    "Movie.2024.1080p.WEB-DL.DUAL.5.1.mkv",
    "Filme.2024.1080p.WEB-DL.DUAL-BiOMA.mkv",
    "Filme (2019) DUAL 720p.mkv",
    "Serie.S02E03.DUAL.mkv",
    "Filme.DUAL.1080p.mkv",
    "The.French.Dispatch.2021.1080p.BluRay.DUAL.mkv",
    // A Brazilian tag wins over a European one in the same name.
    "Movie.2024.1080p.DUAL.PT-BR.PT-PT-GRP",
  ],
  [DUB]: [
    "Frozen.2013.1080p.BluRay.Dublado.mkv",
    "Frozen 2013 720p (DUBLADA).mp4",
    "Show.S01E01.720p.PT-BR.Dubbed.WEB.mkv",
    "Show.S01E01.Audio.Portuguese.1080p.mkv",
    "Movie.2020.Multi-Subs.Dublado.1080p.mkv",
    "Movie.2024.1080p.Dublado.PT-BR.PT-PT-GRP",
  ],
  none: [
    "Dune.Part.Two.2024.2160p.UHD.BluRay.REMUX.TrueHD.Atmos.7.1-FraMeSToR.mkv",
    "Movie.2024.1080p.WEB-DL.Dual.Audio.Hindi.English.mkv",
    "[Group] Anime - 01 [1080p][Dual Audio][PT-BR Subs].mkv",
    "[Group] Anime - 01 [1080p][Dual Audio][Legendado PT-BR].mkv",
    "[Group] Anime - 01 [Dual Audio] Subs PT-BR Dual.mkv",
    "Movie.2024.1080p.WEB-DL.Audio.PT-BR.Legendado.mkv",
    "Movie.2024.1080p.PT-BR.Subs.mkv",
    "Movie.2024.1080p.Portuguese.Brazil.Subtitles.mkv",
    "Filme.2024.1080p.Legendado.mkv",
    "Movie.2024.1080p.WEB-DL.MULTi.VFF.EN.mkv",
    "Dual.Survival.S01E01.720p.HDTV.mkv",
    // "Dual" as a title word is not a tag.
    "Dual.2022.1080p.BluRay.mkv",
    "The.Dual.2022.1080p.WEB-DL.mkv",
    // "Dual Audio" in English with no language named is the anime JA/EN habit.
    "[Group] Anime - 01 [1080p][Dual Audio].mkv",
    "[Group] Anime - 01 [1080p][Dual-Audio].mkv",
    // A DUAL tag that points to other languages, or to PT subtitles only.
    "Movie.2024.1080p.WEB-DL.DUAL.Hindi.English.mkv",
    "Movie.2024.Hindi.1080p.WEB-DL.DUAL.mkv",
    "Movie.2024.1080p.WEB-DL.Hin-Eng.DUAL.mkv",
    "Movie.2024.1080p.WEB-DL.DUAL.ITA.ENG.mkv",
    "Movie.2024.1080p.DUAL.PT-BR.Subs.mkv",
    // European Portuguese only.
    "Movie.2024.1080p.WEB-DL.DUAL.PT-PT-GRP",
    "Movie.2024.1080p.WEB-DL.Dublado.PT-PT-GRP",
    "Movie.2024.1080p.MULTI.PT-PT.Dublado",
    "Movie 2024 1080p Portuguese Portugal Dubbed DUAL",
  ],
};

test("names are unique and non-empty", () => {
  const names = entries.map((entry) => entry.name);
  assert.ok(names.every(Boolean));
  assert.equal(new Set(names).size, names.length);
});

for (const [expected, titles] of Object.entries(CASES)) {
  test(`first match: ${expected}`, () => {
    for (const title of titles) {
      assert.equal(firstMatch(title), expected === "none" ? null : expected, title);
    }
  });
}
