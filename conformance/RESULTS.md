# Results

Measured on 17 November 2026 with the cases copied from kannadi e350d5d and the tables and adapter at kannadi c786820. Between those commits, kannadi's tables changed only in their license comment lines, and its test lines only for Shree-Lipi. Rerun on 18 November 2026 with the adapter at kannadi fded282, which passes Unicode Kannada through (section 3.2): the reference reader and kannadi still give the same response to all 3,767 requests and to 16,500 random sequences, and both still conform. Every input is glyph codes, so the new rule is not exercised.

Rerun on 2 December 2026 with the tables and adapter at kannadi 24ccf0a: sign joins and 2 new malformed cases (section 5.5), a Kan-Eng ಯೆ on either circle and 4 Akruti rows for subscripts typed after a space. The edge cases were drawn again for 35 rules. The reference reader and kannadi give the same response to all 3,773 requests and to 82,500 random sequences, and both conform.

Rerun on 11 December 2026 with the tables, cases and adapter at kannadi ab6fc8d: Kan-Eng code 9A reads as ಗಿ in place of ಗ, and 5 Kan-Eng lines with 9A join the cases. The reference reader and kannadi give the same response to all 3,794 requests and to 82,500 random sequences, and both conform.

Rerun on 11 December 2026 with the tables, cases and adapter at kannadi a9110a9: a visible virama before a full consonant reads with a ZWNJ, and ರ drawn in full with a subscript reads as ರ + ZWJ + virama (section 5.5). 20 test lines gain a joiner. Nudi code 8A reads as the en dash and Nudi B-Akshara code 88 as ಊ, and 2 lines of each join the cases. The edge cases were drawn again for 41 rules, 6 of them for the joiners. The reference reader and kannadi give the same response to all 3,826 requests and to 82,500 random sequences, and both conform.

Rerun on 11 December 2026 with the tables, cases and adapter at kannadi eb58d28: the Nudi table reads F3 as the nukta and F1 as ೄ, and a mahaprana stroke with no letter to turn is reported and left out of the text (sections 4.3 and 5.3). No test line changes. The edge cases were drawn again for 47 rules, 6 of them new, with 1 more picked input for a rule the new random inputs no longer reach. The reference reader and kannadi give the same response to all 3,838 requests and to 82,500 random sequences, and both conform.

Rerun on 12 December 2026 with the tables and adapter at kannadi 1a3f0b5 and the cases unchanged: ಆ with the single subscript ಯ, as in ಆ್ಯಸಿಡ್, is a valid syllable (section 5.5). No test line changes. The edge cases were drawn again for 48 rules, 1 of them new. The reference reader and kannadi give the same response to all 3,840 requests and to 82,500 random sequences, and both conform. The figures below are from this run.

## Reference reader and kannadi

The Python reference reader (`reference/kle.py`), written from the specification, and kannadi give the same response to every request: 3,840 of 3,840, counting text, unknown positions, malformed ranges, detected layouts and font answers. On random code sequences with random options (`differential.py`, 5 seeds of 3,000 sequences per layout), 82,500 of 82,500 responses are the same. Both conform to section 8.

| Layout | Lines | Exact | Exact, normalized | Character accuracy | Normalized | Clean | Layout found, whole line | First 8 codes | First 16 codes | First 32 codes |
|---|---|---|---|---|---|---|---|---|---|---|
| nudi | 14 | 14 (100.0%) | 14 (100.0%) | 100.00% | 100.00% | 14 | 100.0% | 100.0% of 14 | 100.0% of 14 | 100.0% of 14 |
| nudi, all statuses | 211 | 211 (100.0%) | 211 (100.0%) | 100.00% | 100.00% | 210 | 100.0% | 99.1% of 211 | 100.0% of 211 | 100.0% of 211 |
| akruti | 125 | 125 (100.0%) | 125 (100.0%) | 100.00% | 100.00% | 125 | 100.0% | 93.5% of 124 | 99.2% of 119 | 100.0% of 105 |
| shree-lipi | 140 | 140 (100.0%) | 140 (100.0%) | 100.00% | 100.00% | 140 | 100.0% | 95.7% of 140 | 100.0% of 140 | 100.0% of 125 |
| nudi-b | 192 | 192 (100.0%) | 192 (100.0%) | 100.00% | 100.00% | 192 | 100.0% | 81.7% of 191 | 95.4% of 175 | 99.0% of 98 |
| kan-eng | 123 | 123 (100.0%) | 123 (100.0%) | 100.00% | 100.00% | 123 | 100.0% | 85.4% of 123 | 96.0% of 101 | 97.6% of 41 |

A snippet column counts the lines longer than the snippet.

Font names: 47 of 47. Edge cases: 96 of 96.

### Reading these figures

- The text figures cannot measure kannadi's accuracy: its tables were corrected until it read these lines as they were read against the glyphs, the Shree-Lipi lines were encoded with its own table, and the pending and unchecked Nudi lines are its own output. With the edge cases and the random sequences, they show that the specification describes kannadi completely for input given as glyph codes, and they set the bar for other converters. Accuracy in the usual sense waits for a Kannada reader's check.
- The 1 Nudi line that is not clean has a glyph, F5, whose meaning is an open question in kannadi's corpus.
- Detection is measured fairly: the method does not use the expected text.

### Detection from short text

From a whole line, the layout is right for all 791 lines. From the first 8 codes, about 2 or 3 syllables, these are the mistakes, as the right layout and the one chosen:

| Right layout | Chosen | Snippets |
|---|---|---|
| nudi-b | akruti | 27 |
| nudi-b | nudi | 6 |
| kan-eng | akruti | 9 |
| kan-eng | nudi-b | 4 |
| kan-eng | nudi | 3 |
| akruti | nudi | 5 |
| others | | 15 |

At 16 codes, 13 snippets are wrong, 11 of them read as Akruti; at 32 codes, 2 are. Shree-Lipi is right from the first 8 codes for 134 of its 140 lines. With the newspaper lines this file used before, it was right for 128 of 130; the written lines begin with other syllables, and 4 of the 6 misses read as Akruti. The bilingual layouts are the hard ones: a few of their syllables often also read cleanly as Akruti.

"Exact, normalized" and "Normalized" compare both texts in the canonical form of the Kannada text normalization profile. For kannadi and the reference reader they equal the exact figures, since kannadi writes canonical text.

## Other converters

Any converter can be measured by writing a small program for the protocol in [README.md](README.md). Adapters for KaGaPa's KannadaAsciiUnicodeSDK and for Sanka are in `adapters/`; their figures are not published here.
