from pathlib import Path

from ingest import INDEX_LINE

# Mini plan 4b: make a thin index from the full one, to see how asking does when the index is only a map.
#   python src/thin_index.py
# Reads wiki/index_full.md (kept as it was) and writes wiki/index.md: the same headings and pages in the same order,
# but each line keeps only the link, the path and the "Also called:" names.
#   full: - [[Ravi]] (people/ravi.md): software tester from Chennai, ...; sunset on Kudle Beach 2026-10-20. Also called: Ravikumar, R
#   thin: - [[Ravi]] (people/ravi.md). Also called: Ravikumar, R

ROOT = Path(__file__).resolve().parent.parent
FULL = ROOT / "wiki" / "index_full.md"
THIN = ROOT / "wiki" / "index.md"


def thin_line(line):
    match = INDEX_LINE.match(line)
    if not match:
        return line                     # headings and blank lines stay as they are
    thin = f"- [[{match.group(1)}]] ({match.group(2)})"
    if "Also called:" in line:
        thin += ". Also called: " + line.split("Also called:", 1)[1].strip()
    return thin


def main():
    lines = [thin_line(line) for line in FULL.read_text(encoding="utf-8").splitlines()]
    THIN.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {THIN.relative_to(ROOT)}: {THIN.stat().st_size} bytes (full: {FULL.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
