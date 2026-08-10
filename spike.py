"""
Spike: can the OJ PDF structure be recovered by rules alone?
Scope: Article 6. Run: python spike.py ai_act.pdf
"""
import re, sys, unicodedata
import pymupdf4llm

MD    = re.compile(r"[#*_]")
NOISE = re.compile(r"^(EN|OJ L,.*|ELI:.*|\d{1,3}/\d{2,3})$")
ART   = re.compile(r"^Article\s+(\d+)$")
PARA  = re.compile(r"^(\d{1,2})\.\s+(.+)")
POINT = re.compile(r"^-\s*\(([a-z])\)\s+(.+)")
REF   = re.compile(r"Annex\s+([IVXLC]+)|Article\s+(\d+)")

def clean(line):
    return re.sub(r"\s+", " ", MD.sub("", line)).strip()

def normalize(t):
    t = unicodedata.normalize("NFKC", t)
    t = re.sub(r"(\w)-\s+(\w)", r"\1\2", t)
    return re.sub(r"\s+", " ", t).strip()

def refs(t):
    return sorted({f"annex_{a}" if a else f"art_{n}" for a, n in REF.findall(t)})

def parse(lines):
    units, art, art_path, para, para_path, last = [], None, None, None, None, None
    for raw in lines:
        line = clean(raw)
        if not line or NOISE.match(line):
            continue                                    # running header / footer
        if m := ART.match(line):
            art, art_path = f"art_{m.group(1)}", f"Article {m.group(1)}"
            para = para_path = None
            last = {"id": art, "path": art_path, "cls": "article",
                    "parent": None, "text": ""}
            units.append(last)
        elif not art:
            continue                                    # before the first article
        elif m := PARA.match(line):
            para, para_path = f"{art}_{m.group(1)}", f"{art_path}({m.group(1)})"
            last = {"id": para, "path": para_path, "cls": "article",
                    "parent": art, "text": normalize(m.group(2))}
            units.append(last)
        elif m := POINT.match(line):
            if not para:
                continue
            last = {"id": f"{para}_{m.group(1)}",
                    "path": f"{para_path}({m.group(1)})", "cls": "article",
                    "parent": para, "text": normalize(m.group(2))}
            units.append(last)
        elif last and not last["text"]:
            last["text"] = normalize(line)              # article title line
        elif last:
            # unnumbered subparagraph or continuation: belongs to the current unit
            last["text"] = normalize(last["text"] + " " + line)
    for u in units:
        u["refs"] = refs(u["text"])
    return units

def check(units):
    ids = [u["id"] for u in units]
    assert len(ids) == len(set(ids)), "duplicate unit_id"
    known = set(ids)
    for u in units:
        assert u["parent"] is None or u["parent"] in known, f"orphan {u['id']}"
    nums = [int(u["id"].split("_")[2]) for u in units if re.match(r"art_\d+_\d+$", u["id"])]
    assert nums == list(range(1, len(nums) + 1)), f"non-contiguous numbering: {nums}"

if __name__ == "__main__":
    lines = pymupdf4llm.to_markdown(sys.argv[1]).splitlines()

    start = next(i for i, l in enumerate(lines) if "Irrespective of whether an AI system" in l)
    end   = next(i for i, l in enumerate(lines[start:], start) if clean(l) == "Article 7")
    art6  = [l for l in lines if clean(l) == "Article 6"][-1:] + lines[start - 2:end]

    units = parse(art6)
    check(units)

    print(f"{len(units)} units parsed\n")
    for u in units:
        print(f"{u['id']:<12} {u['path']:<20} refs={str(u['refs']):<28} {u['text'][:60]}")

    by_id = {u["id"]: u for u in units}
    assert "art_6_3_a" in by_id, "lettered points not recovered"
    assert "narrow procedural task" in by_id["art_6_3_a"]["text"]
    assert "annex_III" in by_id["art_6_2"]["refs"], "cross-reference not captured"
    assert "conformity assessment" not in normalize(by_id["art_6_3_a"]["text"])
    print("\nspan verification + cross-reference: OK")