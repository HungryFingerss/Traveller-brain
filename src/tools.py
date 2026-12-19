import sys
from pathlib import Path

# The brain's eyes: three read-only tools over the wiki. Plain code, no model.
# Each tool returns text, because its result goes straight back into the next prompt.

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
SKIP = ("index.md", "log.md", "index_full.md")   # the model already has the index, the log is only noise,
                                                  # and index_full.md is mini plan 4b's copy of the old index
SEARCH_CAP = 30                   # at most this many lines from search
BACKLINKS_CAP = 60                # and from backlinks


def page_title(content):
    for line in content.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return None


def load_pages():
    # Every page, read once: {title: {"path": "people/ravi.md", "content": "...", "names": ["ravi", "ravikumar", "r"]}}
    # "names" = the title plus every "Also called:" name, in lowercase, so case never matters.
    pages = {}
    for file in sorted(WIKI.rglob("*.md")):
        path = file.relative_to(WIKI).as_posix()
        if path in SKIP:
            continue
        content = file.read_text(encoding="utf-8")
        title = page_title(content) or file.stem
        names = [title]
        for line in content.splitlines():
            if line.startswith("Also called:"):
                names += [name.strip() for name in line[len("Also called:"):].split(",") if name.strip()]
        pages[title] = {"path": path, "content": content, "names": [name.lower() for name in names]}
    return pages


def find_title(pages, name):
    # "Divi", "[[Divya]]", "divya", "people/divya.md" -> "Divya". None if nothing matches.
    key = name.strip().strip("[]").strip().lower().removeprefix("wiki/")
    for title, page in pages.items():
        if key in page["names"] or key == page["path"].lower():
            return title
    return None


def capped(lines, limit, hint):
    shown = lines[:limit]
    if len(lines) > limit:
        shown.append(f"({len(lines) - limit} more lines not shown; {hint})")
    return "\n".join(shown)


def read_page(pages, name):
    # The whole page, found by its title or any "Also called:" name.
    title = find_title(pages, name)
    if title is None:
        return f'no page called "{name}"; use a title or name from the index'
    return f'{pages[title]["path"]}\n{pages[title]["content"]}'


def backlinks(pages, name):
    # Every line on another page that links to [[name]], with the name of the page it's on.
    title = find_title(pages, name)
    if title is None:
        return f'no page called "{name}"; use a title or name from the index'
    link = f"[[{title}]]"
    lines = []
    for other, page in pages.items():
        if other == title:
            continue
        for line in page["content"].splitlines():
            if link in line:
                lines.append(f"[[{other}]]: {line.strip()}")
    if not lines:
        return f"no page links to {link}"
    return capped(lines, BACKLINKS_CAP, "use search with more words to narrow it down")


def search(pages, words):
    # Every line that contains ALL the words (case doesn't matter), with the name of its page.
    terms = words.lower().split()
    if not terms:
        return "search needs at least one word"
    lines = []
    for title, page in pages.items():
        for line in page["content"].splitlines():
            low = line.lower()
            if all(term in low for term in terms):
                lines.append(f"[[{title}]]: {line.strip()}")
    if not lines:
        return f"no line contains all of: {words}"
    return capped(lines, SEARCH_CAP, "use more specific words")


TOOLS = {"read_page": read_page, "backlinks": backlinks, "search": search}


if __name__ == "__main__":
    # Quick look at what the tools return: python src/tools.py
    sys.stdout.reconfigure(encoding="utf-8")
    pages = load_pages()
    print(f"{len(pages)} pages loaded\n")
    print('--- read_page("Divi"), first 4 lines')
    print("\n".join(read_page(pages, "Divi").splitlines()[:4]))
    print('\n--- read_page("nobody")')
    print(read_page(pages, "nobody"))
    print('\n--- backlinks("Ravi"): how many lines, first 3')
    lines = backlinks(pages, "Ravi").splitlines()
    print(len(lines), "lines")
    print("\n".join(line[:150] for line in lines[:3]))
    print('\n--- search("ragi mudde")')
    print("\n".join(line[:150] for line in search(pages, "ragi mudde").splitlines()))
