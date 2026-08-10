# Spike

# OJ PDF Structure Recovery — Spike

Spike testing whether the structure of the EU Official Journal PDF can be recovered using deterministic rules alone.

* **Scope:** Article 6 of the EU AI Act
* **PDF extraction:** `pymupdf4llm`
* **Parsing:** regex/rule-based
* **Recovered structure:** articles, paragraphs, lettered points, parent-child relationships
* **Cross-references:** detects references to Articles and Annexes
* **Validation:** checks IDs, hierarchy, numbering, expected text and references

### Run

```bash
pip install pymupdf4llm
python spike.py ai_act.pdf
```

**Status:** Experimental proof of concept.
