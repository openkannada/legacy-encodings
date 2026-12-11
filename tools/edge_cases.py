#!/usr/bin/env python3
"""Builds conformance/edge-cases.tsv: inputs that reach every reading rule.

  edge_cases.py -- COMMAND ...

Each rule of the reference reader is broken in turn, and random inputs are read
with the broken reader until 2 are found whose result changes; a rule that random
inputs do not reach takes them from a short list of picked inputs. COMMAND, a
converter behind the conformance protocol, gives the expected result for each.
"""

import json
import random
import subprocess
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "reference"))

import kle  # noqa: E402

SEED = 7
TRIES = 200000
PER_RULE = 2

# (section of the specification, the rule, the code that implements it, how to break it)
RULES = [
    ("5.2", "longest entry", "                best = (e, n)", "                best = best or (e, n)"),
    ("5.2", "white space starts no match outside a syllable", "if match and is_white_space(code_char(codes[i])) and syllable is None:", "if False:"),
    ("5.3", "a second virama is rejected", "            if self.virama:\n                return False", "            if False:\n                return False"),
    ("5.3", "a second arkavattu is rejected", "            if self.arka:\n                return False", "            if False:\n                return False"),
    ("5.3", "a mahaprana stroke on another letter is reported", "        if first not in ASPIRATES:\n            return False", "        if first not in ASPIRATES:\n            return True"),
    ("5.3", "a mahaprana stroke with nothing to turn is left out", "                unknown.extend(range(i, i + n))\n        elif syllable is not None:", "                unknown.extend(range(i, i + n))\n                out.append(glyphs)\n        elif syllable is not None:"),
    ("5.3", "a second nukta is rejected", "            if self.nukta:\n                return False", "            if False:\n                return False"),
    ("5.4", "a stray nukta is written", '            elif kind == "nukta":\n                stray = NUKTA', "            elif False:\n                stray = NUKTA"),
    ("5.3", "a subscript that carries a vowel sign signs the syllable", "            if sign:\n                self.signed = True", "            if sign:\n                self.signed = False"),
    ("5.3", "ignore entries write nothing", '        elif kind == "ignore":', "        elif False:"),
    ("5.3", "a literal closes the syllable", '        elif kind == "literal":\n            close()\n', '        elif kind == "literal":\n'),
    ("5.3", "rejected codes are kept", "                syllable.rejected += glyphs", "                pass"),
    ("5.4", "a stray sign is written", '            if kind in ("sign", "mod") and value:', '            if kind == "mod" and value:'),
    ("5.4", "a stray subscript is written with viramas", '            elif kind == "ottu":', "            elif False:"),
    ("5.5", "the cluster takes consonants joined by the virama", "        while end + 1 < len(letter) and", "        while False and end + 1 < len(letter) and"),
    ("5.5", "a final ra stays after the subscripts", "        if end >= 3 and letter[end - 2] == VIRAMA and letter[end - 1] == RA:", "        if False:"),
    ("5.5", "the arkavattu is written first", '        s = (RA + VIRAMA if self.arka else "") + letter[:1]', '        s = letter[:1] + (RA + VIRAMA if self.arka else "")'),
    ("5.5", "the nukta follows the first letter", '+ letter[:1] + (NUKTA if self.nukta else "") + letter[1:end]', "+ letter[:end]"),
    ("5.5", "the syllable is normalized to NFC", '        s = unicodedata.normalize("NFC", s)', "        pass"),
    ("5.5", "a shape that needs a sign is malformed without one", "        valid = not (self.needs_sign and not self.signed)", "        valid = True"),
    ("5.5", "2 vowel signs are malformed", "        valid = valid and vowel_signs <= 1", "        valid = valid"),
    ("5.5", "sign joins join vowel sign parts typed apart", "            signs = signs.replace(joined, sign)", "            pass"),
    ("5.5", "a vowel sign with a virama is malformed", "        valid = valid and not (self.virama and vowel_signs)", "        valid = valid"),
    ("5.5", "a repeated modifier is malformed", '        valid = valid and not any(a == b and char_class(a) == "modifier" for a, b in zip(self.mods, self.mods[1:]))', "        valid = valid"),
    ("5.5", "marks on a vowel letter are malformed", "        valid = valid and not (on_vowel and (self.arka or self.signed or self.ottus))", "        valid = valid"),
    ("5.5", "a nukta not on a consonant is malformed", 'or char_class(letter[:1] or " ") != "consonant"))', "or False))"),
    ("5.5", "a nukta on ra drawn in full is malformed", "(self.nukta and (full_ra or", "(self.nukta and (False or"),
    ("5.5", "the malformed range includes the rejected codes", "        out.append(s + syllable.rejected)\n        if not valid:\n            malformed.append((start, length()))", "        out.append(s)\n        if not valid:\n            malformed.append((start, length()))\n        out.append(syllable.rejected)"),
    ("5.6", "zero as anusvara", '                if zero_as_anusvara and c == "0" and starts', '                if False and c == "0" and starts'),
    ("5.6", "zero as anusvara needs a letter or base next", '                if zero_as_anusvara and c == "0" and starts and', '                if zero_as_anusvara and c == "0" and'),
    ("5.6", "zero as anusvara needs a letter character before", "prev is not None and is_letter_char(prev)", "True"),
    ("5.6", "Kannada digits", "                    out.append(chr(0x0CE6 + int(c)))", "                    out.append(c)"),
    ("5.6", "passing characters are not reported", "                if not is_passing(c):", "                if True:"),
    ("3.3", "only syllables are normalized", '    return Result("".join(out), unknown, malformed)', '    return Result(unicodedata.normalize("NFC", "".join(out)), unknown, malformed)'),
    ("5.2", "every white-space code starts no match outside a syllable", "if match and is_white_space(code_char(codes[i])) and syllable is None:", "if match and codes[i] == 0x20 and syllable is None:"),
    ("5.5", "modifiers come after the virama", '        s += letter[end:] + signs + (VIRAMA if self.virama else "") + self.mods', '        s += letter[end:] + signs + self.mods + (VIRAMA if self.virama else "")'),
    ("5.6", "the zero lookahead skips the white-space refusal", "            nxt = table.longest_entry(codes, i + 1)", "            nxt = None if i + 1 < len(codes) and is_white_space(code_char(codes[i + 1])) else table.longest_entry(codes, i + 1)"),
    ("5.6", "a vowel sign counts as a letter character", '    return char_class(c) in ("vowel", "consonant", "vowel-sign")', '    return char_class(c) in ("vowel", "consonant")'),
    ("5.5", "a visible virama before a consonant drawn as a subscript keeps a ZWNJ", "            if lone_ra or head in table.subscripts:", "            if False:"),
    ("5.5", "a visible virama after ra alone keeps a ZWNJ before any consonant", "            if lone_ra or head in table.subscripts:", "            if head in table.subscripts:"),
    ("5.5", "ra alone has no virama before it", "and not before[:-2].endswith((VIRAMA, ZWJ))", ""),
    ("5.5", "an arkavattu puts ra first for the ZWNJ", "            if syllable.arka:\n                head = RA", "            if False:\n                head = RA"),
    ("5.5", "only a consonant letter takes the ZWNJ", '        if follows_virama and char_class(head or " ") == "consonant":', "        if follows_virama:"),
    ("5.5", "ra drawn in full with a subscript keeps a ZWJ", "        if full_ra:\n            s += ZWJ", "        if False:\n            s += ZWJ"),
    ("7.2", "malformed syllables count against a layout", "        return (len(r.unknown) + len(r.malformed), latin, r.text.count(VIRAMA))", "        return (len(r.unknown), latin, r.text.count(VIRAMA))"),
    ("7.2", "fewer Latin letters wins a tie", "        latin = sum(c.isascii() and c.isalpha() for c in r.text)", "        latin = 0"),
    ("7.2", "fewer viramas wins a tie", "        return (len(r.unknown) + len(r.malformed), latin, r.text.count(VIRAMA))", "        return (len(r.unknown) + len(r.malformed), latin, 0)"),
]

SOURCE = (ROOT / "reference" / "kle.py").read_text(encoding="utf-8")


def mutant(old, new):
    if SOURCE.count(old) != 1:
        raise SystemExit(f"rule code not found exactly once: {old!r}")
    module = types.ModuleType("kle_mutant")
    module.__dict__["__file__"] = str(ROOT / "reference" / "kle.py")
    exec(compile(SOURCE.replace(old, new), "kle_mutant", "exec"), module.__dict__)
    return module


# Inputs for rules random inputs rarely reach: ರ alone and a subscript ರ with a
# visible virama before ಜ and ಶ, which Kan-Eng has no subscript for, ರ alone before
# ಶ in Nudi B-Akshara, a visible virama before ಜ and ಶ with an arkavattu, and in
# Nudi the nukta on ರ drawn in full, on a vowel and twice, mahaprana strokes, and a
# vowel letter after ರ with a visible virama.
PICKED = [
    ("kan-eng", [0xC4, 0xDD, 0xA2], {"zero_as_anusvara": True, "kannada_digits": False}),
    ("kan-eng", [0xDA, 0xEB, 0xDD, 0xA2], {"zero_as_anusvara": True, "kannada_digits": False}),
    ("kan-eng", [0xDA, 0xEB, 0xDD, 0xCB], {"zero_as_anusvara": True, "kannada_digits": False}),
    ("kan-eng", [0xDA, 0xDD, 0xA2, 0xC0], {"zero_as_anusvara": True, "kannada_digits": False}),
    ("kan-eng", [0xDA, 0xDD, 0xCB, 0xC0], {"zero_as_anusvara": True, "kannada_digits": False}),
    ("nudi-b", [0xA4, 0xD0, 0xFD, 0xC6, 0xD0], {"zero_as_anusvara": True, "kannada_digits": False}),
    ("nudi", [0x67, 0xC0, 0xF3, 0xCC], {"zero_as_anusvara": True, "kannada_digits": False}),
    ("nudi", [0x4F, 0xF3], {"zero_as_anusvara": True, "kannada_digits": False}),
    ("nudi", [0x50, 0xC0, 0xF3, 0xF3], {"zero_as_anusvara": True, "kannada_digits": False}),
    ("nudi", [0x20, 0xF3, 0x50, 0xC0], {"zero_as_anusvara": True, "kannada_digits": False}),
    ("nudi", [0x50, 0x73, 0xC0], {"zero_as_anusvara": True, "kannada_digits": False}),
    ("nudi", [0x20, 0x73, 0x50, 0xC0], {"zero_as_anusvara": True, "kannada_digits": False}),
    ("nudi", [0x67, 0xEF, 0x43], {"zero_as_anusvara": True, "kannada_digits": False}),
    ("nudi", [0x67, 0xEF, 0x45], {"zero_as_anusvara": True, "kannada_digits": False}),
]


def random_inputs(tables):
    rng = random.Random(SEED)
    keys = {lid: [list(k) for k in t.entries] for lid, t in tables.items()}
    for _ in range(TRIES):
        layout = rng.choice(kle.ORDER)
        codes, last = [], []
        for _ in range(rng.randint(1, 10)):
            pick = rng.random()
            if pick < 0.1 and last:
                codes += last
            elif pick < 0.7:
                last = rng.choice(keys[layout])
                codes += last
            elif pick < 0.82:
                codes.append(rng.randint(0, 255))
            elif pick < 0.9:
                codes.append(rng.choice([0x20, 0x20, 0x20, 0x09, 0x0A, 0xA0]))
            else:
                codes.append(rng.choice([0x30, 0x31, 0x39]))
        options = {"zero_as_anusvara": rng.random() > 0.1, "kannada_digits": rng.random() < 0.1}
        yield layout, codes, options


def outcome(module, tables, layout, codes, options, detect):
    """The result of reading with `module`, whose own Table class reads `tables`."""
    if detect:
        return module.detect(codes, tables)
    r = module.read(codes, tables[layout], **options)
    return (r.text, r.unknown, r.malformed)


def query(command, reqs):
    proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
    out = []
    for req in reqs:
        proc.stdin.write(json.dumps(req) + "\n")
        proc.stdin.flush()
        line = proc.stdout.readline()
        if not line:
            raise SystemExit(f"the converter stopped at {req['id']}")
        out.append(json.loads(line))
    proc.stdin.close()
    proc.wait()
    return out


def main(argv):
    if argv[:1] != ["--"] or len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    tables = kle.load_tables()
    inputs = list(random_inputs(tables))
    picked = []
    for section, rule, old, new in RULES:
        broken = mutant(old, new)
        broken_tables = broken.load_tables()
        detect = section == "7.2"
        found = 0
        for layout, codes, options in inputs + PICKED:
            if detect and len(codes) > 6:
                continue
            if outcome(kle, tables, layout, codes, options, detect) != outcome(broken, broken_tables, layout, codes, options, detect):
                picked.append((section, rule, layout, codes, options, detect))
                found += 1
                if found == PER_RULE:
                    break
        if found < PER_RULE:
            raise SystemExit(f"no input reaches rule {rule!r}")
    reqs = []
    for n, (section, rule, layout, codes, options, detect) in enumerate(picked):
        hexes = " ".join(f"{c:02X}" for c in codes)
        if detect:
            reqs.append({"id": f"edge-{n:03}", "op": "detect", "codes": hexes})
        else:
            reqs.append({"id": f"edge-{n:03}", "op": "read", "layout": layout, "codes": hexes, "options": options})
    answers = query(argv[1:], reqs)
    lines = [
        "# Edge cases: inputs that reach every reading rule of sections 5 and 7.2, chosen by",
        "# tools/edge_cases.py, with the expected result from kannadi.",
        "# Columns: id, op, layout, options, codes, expected (JSON), section, rule.",
    ]
    for (section, rule, layout, codes, options, detect), req, ans in zip(picked, reqs, answers):
        expected = {k: v for k, v in ans.items() if k != "id"}
        opts = "" if detect else ",".join(k for k, v in sorted(options.items()) if v)
        lines.append("\t".join([
            req["id"], req["op"], "" if detect else layout, opts, req["codes"],
            json.dumps(expected, ensure_ascii=False, sort_keys=True), section, rule,
        ]))
    (ROOT / "conformance" / "edge-cases.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(picked)} edge cases for {len(RULES)} rules")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
