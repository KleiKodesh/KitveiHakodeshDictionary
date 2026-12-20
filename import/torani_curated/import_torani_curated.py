"""Adds the curated Torani-dictionary words that Dictionary.db lacked.

Input: entries.jsonl (committed here; one word per line: word, missing_from_dictionary, entries[text, confidence]).
Writes new headwords to source/words.tsv and their senses to source/senses/source_none.tsv
(sense.source_id NULL on purpose: no source label is shown).
Kept: words missing from the dictionary, entries with confidence high / source-stated / verified.
Dropped: unverified, ambiguous, grammar-only, prefix-only, form-only and name-only entries.
An entry text "a / b / c" becomes one sense per reading, in that order.

Run: python import/torani_curated/import_torani_curated.py   (then python build.py, python verify.py)
Idempotent: rows it wrote earlier are rebuilt from entries.jsonl.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
import tsv  # noqa: E402

KEEP = {"high", "source-stated", "verified", "verified (2 sources)"}


def kept(confidence):
    return confidence in KEEP


def main():
    words_path = os.path.join(ROOT, "source", "words.tsv")
    senses_path = os.path.join(ROOT, "source", "senses", "source_none.tsv")
    rows = list(tsv.read(words_path))
    # words/senses this script added earlier are dropped first, so a rerun gives the same result
    prev = set()
    if os.path.exists(senses_path):
        prev = {r["headword"] for r in tsv.read(senses_path)}
    existing = {r["headword"]: int(r["id"]) for r in rows if r["headword"] not in prev}
    other_senses = []
    next_sense = 0
    for name in os.listdir(os.path.join(ROOT, "source", "senses")):
        if name == "source_none.tsv":
            continue
        for r in tsv.read(os.path.join(ROOT, "source", "senses", name)):
            next_sense = max(next_sense, int(r["id"]))
    next_word = max(existing.values())
    new_words, new_senses = {}, []
    with open(os.path.join(HERE, "entries.jsonl"), encoding="utf-8") as f:
        for line in f:
            o = json.loads(line)
            if not o["missing_from_dictionary"] or o["word"] in existing:
                continue
            texts = []
            for e in o["entries"]:
                if not kept(e["confidence"]):
                    continue
                for t in e["text"].split(" / "):
                    t = t.strip()
                    if t and t not in texts:
                        texts.append(t)
            if not texts:
                continue
            next_word += 1
            new_words[o["word"]] = next_word
            for t in texts:
                next_sense += 1
                new_senses.append((next_sense, o["word"], None, t))
    all_words = [(int(r["id"]), r["headword"]) for r in rows if r["headword"] not in prev]
    all_words += [(i, w) for w, i in new_words.items()]
    all_words.sort()
    tsv.write(words_path, ["id", "headword"], all_words)
    tsv.write(senses_path, ["id", "headword", "nikud", "text"], new_senses)
    print(f"new words: {len(new_words)}, new senses: {len(new_senses)}")


if __name__ == "__main__":
    main()
