import re
import subprocess
import sys
import time
from pathlib import Path

# Ingest every journal day in date order, one commit each, by running ingest.py once per day.
#   python src/ingest_all.py              every day not yet in wiki/log.md
#   python src/ingest_all.py 2026-10-02   the same, but stop after 2 October
# It stops at the first day that fails, so you can look before anything is built on a broken page.
# Run it again after a fix: days already in log.md are skipped, so it starts from the failed day.

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"
LOG = ROOT / "wiki" / "log.md"


def main():
    args = sys.argv[1:]
    if len(args) > 1 or (args and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args[0])):
        sys.exit("usage: python src/ingest_all.py [LAST_DATE]")
    last_date = args[0] if args else None

    dates = sorted(file.stem for file in RAW.glob("*.md"))     # "2026-10-01", ... (YYYY-MM-DD sorts like text)
    log = LOG.read_text(encoding="utf-8")
    started = time.time()
    done = []

    for date in dates:
        if last_date and date > last_date:
            break
        if f"raw/{date}.md" in log:
            continue                                            # already ingested
        print(f"\n########## {date} ##########", flush=True)
        # the same as typing: python src/ingest.py <date>
        result = subprocess.run([sys.executable, str(ROOT / "src" / "ingest.py"), date], cwd=ROOT)
        if result.returncode != 0:
            print(f"\nstopped at {date}. Ingested before it in this run: {', '.join(done) or 'none'}")
            sys.exit(1)
        done.append(date)

    minutes = (time.time() - started) / 60
    print(f"\ningested {len(done)} days in {minutes:.0f} min: {', '.join(done) or 'nothing to do'}")


if __name__ == "__main__":
    main()
