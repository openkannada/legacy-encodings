# Changelog

All notable changes to the specification, the tables and the tests are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The specification is a draft; its versions follow the rules in [PROPOSAL.md](PROPOSAL.md#versions-and-governance).

## Unreleased

### Added

- `benchmark/`: 5,032 lines in the 5 layouts from 274 public Karnataka government PDFs of 2001 to 2026, from Internet Archive and Common Crawl copies and the district portals. Each line keeps its glyph codes, page, box and fonts; its expected text is the converter output that 2 OCR models, neither trained on legacy fonts, support when they read the line drawn with the PDF's own font. 4,046 lines are confirmed, 449 likely and 537 unresolved. A stratified sample of 382 lines and an offline review page wait for Kannada readers. The tools that made it are in `benchmark/tools`, with `score.py` for intervals that resample documents.
- `run.py --cases DIR` runs another folder of line files, such as `benchmark/lines`, with an optional 6th column of reading options; `confirmed` and `likely` count as checked statuses.
- The runner also compares text in the canonical form of kannadi's Kannada text normalization profile (`reference/normalize.py`, tested against the profile's vectors), and reports exact and normalized figures side by side. Section 8 says the normalized figure does not count towards conformance. `--layouts` limits a run to the layouts a converter reads.
- Adapters for KaGaPa's KannadaAsciiUnicodeSDK (`adapters/kagapa`), Sanka (`adapters/sanka`) and Sanchaya's kannada-font-converter (`adapters/sanchaya`), all run locally from a checkout.
- `sources/`: the Nudi table checked against Appendix A of the 2003 Unicode proposal L2/03-068 (76 of the 79 code points Unicode assigned as proposed agree; F3 nukta and F1 ೄ are missing from the table, and 73, which the proposal uses for the avagraha, is the mahaprana stroke) and against the characters the KGP keyboard types in jquery.ime (76 of 78 read; the same 2 gaps).
- The Kuvempu Tantramsha fonts of Kannada University (sanchaya/kuvempu-fonts) are in the Nudi layout or have no Kannada, so they need no new layout (`sources/README.md`).
- A quick start with the reference reader and how to measure a converter in the README; `CITATION.cff` and `SECURITY.md`.

### Changed

- Benchmark: 128 expected texts take their joiners from the codes (section 5.5), such as ಅಂತರ್‌ವಿಷಯ for ಅಂತರ‍್ವಿಷಯ, where the page draws ರ with a visible virama before a full ವಿ. OCR cannot see a joiner, so no status changes: 64 of the lines are confirmed, 19 likely and 45 unresolved. `tools/truth.py` now lets the codes decide between agreeing outputs that differ only in a joiner, where it left the line unresolved.
- Reading (section 5.5): a visible virama typed before a consonant the layout draws as a subscript, or before any consonant after ರ on its own, is written as virama + ZWNJ, the Unicode spelling of an explicit virama, and ರ drawn in full with a subscript is written as ರ + ZWJ + virama. Section 9 says how a writer writes both back. The reference reader implements the rules, `tools/edge_cases.py` tests them with 6 new rules and a short list of picked inputs that random ones rarely reach (82 cases for 41 rules), and the tables, cases and adapter are synced with kannadi a9110a9, where 20 test lines gain a joiner.
- Reading (section 5.5): a `sign` entry of 2 or more sign codes is a sign join, whose parts join in a syllable's vowel signs even when a subscript, a space read with the next entry or the arkavattu was typed between them. A syllable is also malformed when it has the same modifier twice in a row, or a vowel sign and a virama. The reference reader implements all 3, and `tools/edge_cases.py` tests them; the edge cases were drawn again for 35 rules (70 cases), and the generator tries 200,000 inputs so the joins are reached. This matches kannadi from 24ccf0a.
- Tables copied from kannadi 24ccf0a: Akruti reads the subscripts ರ (5A) and ತೖ (E8) after a space or no-break space, as typed in the Acts of 2001 to 2003 (ನಿಷ್ಕಿ ್ರಯ for ನಿಷ್ಕ್ರಿಯ); Kan-Eng has ಯೆ on both circle glyphs (`F9 E1 E5 E1`, `8C E1 E5 E1`), as in ಯೋಜನೆಯೆಂದು in a 2002 budget paper, whose page draws ಯೆ. Each table also carries its license header. The conformance cases are unchanged, as kannadi's test lines have not changed since e350d5d.
- Unicode Kannada passes through a conversion unreported (section 3.2): the Kannada block, the dandas, ZWNJ and ZWJ, which no layout uses as glyph codes. Section 5.1 no longer gives ಕ as an unknown character, and a zero before a Unicode Kannada letter becomes ಂ (section 5.6). This matches kannadi from fded282. Input given as glyph codes is unaffected, so the conformance results do not change.
- The Shree-Lipi conformance lines are 140 lines written for kannadi and encoded with its table, in place of 130 lines of Udayavani newspaper pages. A new status, `written`, marks them, and the headline figures count it with `verified` and `read`. Cases copied from kannadi e350d5d.
- Licenses: tables, schema, tools, tests, the reference reader, the conformance runner and the adapters are under MIT OR Apache-2.0, and the prose under CC BY 4.0, with "The Open Kannada Authors" as copyright holder. `NOTICE.md` names the license of every directory, `REUSE.toml` that of every file, and `TRADEMARKS.md` says how the names may be used.
- Contributions are signed off under the Developer Certificate of Origin. CI checks the `Signed-off-by` line of each commit in a pull request, and runs `reuse lint`.
- The README leads with the benchmark and kannadi's results; `PROPOSAL.md` shows the steps done so far.

### Fixed

- Benchmark: 66 lines that were Latin text in fonts with stripped names, read as Nudi, Akruti or Shree-Lipi from their codes, are taken out: names such as NAGARAJ KANDAGALLA from a KPSC eligibility list (all 50 of its lines, so the document goes too), GOVERNMENT OF KARNATAKA, NSS/NCC/NYKS, Yes/No/ NA, (iii) two women; and rows of X. All were unresolved. `tools/extract.py` now skips a line found from its codes when every code is below 0x80, which no Kannada line in the benchmark has. 18 of the lines were in the reader sample, which now has 382.
- Nudi table copied from kannadi a9110a9: code 8A reads as the en dash U+2013, as in 2011–2012 in budget papers. Nudi B-Akshara: code 88 reads as ಊ, as in ಊರಿನ. Both were unknown, and 2 lines of each join the cases.
- Kan-Eng table copied from kannadi ab6fc8d: code 9A reads as ಗಿ, a second code of the glyph at 7B, where it read as ಗ. Words such as ಖಾಸಗಿ and ಮಾನಸಿಕವಾಗಿ lost their ಿ with no report. The Kan-EngPraja glyph at 9A is the same as the one at 7B, and the 17 benchmark lines that use 9A read as ordinary words only with ಗಿ. The conformance cases, copied from the same commit, gain 5 Kan-Eng lines with 9A (787 lines). The benchmark's expected texts for those 17 lines were chosen again with it. 16 get kannadi's corrected text: 11 unresolved lines become confirmed, 4 become likely, and 1 likely line becomes confirmed. Kan-Eng goes from 451 confirmed, 25 likely and 38 unresolved to 463, 28 and 23.
- The Sanchaya adapter now passes byte values to every table but Nudi's. It decoded all input as Windows-1252, so codes 80 to 9F missed Sanchaya's byte-keyed Shree-Lipi, Akruti and Kan-Eng tables and passed through unconverted; on the conformance lines its Shree-Lipi exact figure goes from 45.0% to 69.3%, and Kan-Eng from 6.8% to 7.6%. The benchmark's Shree-Lipi and Kan-Eng candidates were made with the old adapter.
- The benchmark's Shree-Lipi and Kan-Eng expected texts were chosen again with the fixed Sanchaya adapter. 5 Kan-Eng lines change: 4 unresolved lines become confirmed and 1 becomes likely, and 2 of them get a new expected text (Kan-Eng goes from 447 confirmed, 24 likely and 43 unresolved to 451, 25 and 38). No Shree-Lipi line changes.
- `--layouts` with an unknown id is an error, and a run limited by it is not assessed for conformance.

## 0.1.0 (draft) - 2026-11-17

### Added

- Specification draft: layout tables, reading rules, reports, layout detection from font names and from text, and an outline of writing back.
- Tables for 5 layouts (nudi, akruti, shree-lipi, nudi-b, kan-eng), copied from kannadi at commit c786820, as TSV and JSON, with a JSON Schema.
- Font-name rules with 47 examples.
- Conformance: 772 lines from public documents in 5 layouts, 64 edge cases that reach 32 rules of the reading and detection steps, a runner with a line-based JSON protocol, a differential tester, a Python reference reader written from the specification, and an adapter for kannadi. The reference reader and kannadi give the same response to every request.
- Detection accuracy measured from whole lines and from 8, 16 and 32 codes (section 7.3).
