# /// script
# requires-python = ">=3.11"
# ///
"""Validate data/ and regenerate README.md (the topic list), lists/, and references.bib.

Each pillar gets a page, lists/<pillar title>.md, with its short list; entries marked
`longlist = true` go to lists/long-list.md instead. references.bib holds every entry.

Usage:
    uv run scripts/build.py          # rewrite README.md, lists/, and references.bib
    uv run scripts/build.py --check  # exit 1 if any is stale or the data is invalid
"""

from __future__ import annotations

import datetime as dt
import re
import sys
import tomllib
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAXONOMY = ROOT / "data" / "taxonomy.toml"
PAPERS = ROOT / "data" / "papers"  # one <pillar id>.toml per pillar
README = ROOT / "README.md"
LISTS = ROOT / "lists"  # one page per pillar, plus the long list; generated only
LONGLIST = LISTS / "long-list.md"
BIB = ROOT / "references.bib"

REQUIRED = {"title", "venue", "year", "url", "added"}
OPTIONAL = {"section", "authors", "org", "cite", "arxiv", "code", "docs", "project", "bibkey", "bibtex", "longlist"}
BIBKEY = re.compile(r"^[a-z][a-z0-9]*\d{4}[a-z0-9]+$")
BIB_SKIP_WORDS = {"a", "an", "the", "is", "on", "of", "towards", "toward"}
ARXIV_ID = re.compile(r"arxiv\.org/abs/(\d{4}\.\d{4,5}|[a-z-]+(?:\.[A-Z]{2})?/\d{7})$")
EXTRA_LINKS = [("arxiv", "arXiv"), ("code", "Code"), ("docs", "Docs"), ("project", "Project")]
# Short enough to stay on one line in GitHub's page column.
MAX_DESCRIPTION = 100
ARXIV_ABS = re.compile(r"^https://arxiv\.org/abs/(\d{4}\.\d{4,5}|[a-z-]+(\.[A-Z]{2})?/\d{7})$")
PILLAR_ID = re.compile(r"^[a-z]+$")
SECTION_ID = re.compile(r"^[a-z]+-[a-z0-9-]+$")
# A pillar stays one flat list until it is worth splitting; then it gets 2 to 4 sections.
MAX_SECTIONS = 4
SURNAME_PARTICLES = {"da", "das", "de", "del", "della", "der", "di", "dos", "du", "la", "le", "ten", "ter", "van", "von"}
NAME_SUFFIXES = {"jr", "jr.", "sr", "sr.", "ii", "iii", "iv"}
GENERATED = "<!-- Generated from data/ by scripts/build.py. Do not edit by hand. -->"
# Headings the long list writes itself. Pillar and section anchors must not collide with them,
# and no pillar page may take the long list's file name.
STATIC_HEADINGS = {"Long List", "Contents"}
LONGLIST_HEAD = f"""{GENERATED}

# Long List

Papers we track beyond the [topic lists](../README.md), under the same sections, newest&nbsp;first.

## Contents
"""


def slug(text: str) -> str:
    text = re.sub(r"[^\w\- ]", "", text.lower())
    return text.replace(" ", "-")


def md_escape(text: str) -> str:
    return re.sub(r"([\\`*_\[\]<>])", r"\\\1", text)


def md_url(url: str) -> str:
    """Percent-encode parentheses, which some DOIs contain and Markdown links end on."""
    return url.replace("(", "%28").replace(")", "%29")


def nbsp(text: str) -> str:
    return text.replace(" ", "&nbsp;")


def no_widow(text: str) -> str:
    """Join the last two words so a wrapped line never ends with a single word."""
    head, _, last = text.rpartition(" ")
    return f"{head}&nbsp;{last}" if head else text


def load() -> tuple[list[dict], list[dict], list[str]]:
    errors: list[str] = []
    pillars = tomllib.loads(TAXONOMY.read_text())["pillar"]

    anchors = {slug(h) for h in STATIC_HEADINGS}
    sections_of: dict[str, set[str]] = {}
    for pillar in pillars:
        pid = pillar["id"]
        if not PILLAR_ID.match(pid) or pid in sections_of:
            errors.append(f"taxonomy: pillar id {pid!r} must be one unique lowercase word")
        if slug(pillar["title"]) in anchors:
            errors.append(f"taxonomy: pillar {pillar['title']!r} collides with another heading")
        anchors.add(slug(pillar["title"]))
        sections = pillar.get("section", [])
        if len(sections) == 1 or len(sections) > MAX_SECTIONS:
            errors.append(f"taxonomy: pillar {pid!r} has {len(sections)} sections; use none, or 2 to {MAX_SECTIONS}")
        sections_of[pid] = {s["id"] for s in sections}
    all_sections = [s for p in pillars for s in p.get("section", [])]
    for item in [*pillars, *all_sections]:
        if len(item["description"]) > MAX_DESCRIPTION:
            errors.append(f"taxonomy: description of {item['title']!r} is {len(item['description'])} characters, limit {MAX_DESCRIPTION}")
    seen_sections: set[str] = set()
    for pillar in pillars:
        for section in pillar.get("section", []):
            sid = section["id"]
            if not sid.startswith(f"{pillar['id']}-") or not SECTION_ID.match(sid):
                errors.append(f"taxonomy: section id {sid!r} must look like {pillar['id']}-name")
            if sid in seen_sections or sid in anchors:
                errors.append(f"taxonomy: section id {sid!r} is not unique")
            seen_sections.add(sid)

    entries: list[dict] = []
    for path in sorted(PAPERS.glob("*.toml")):
        if path.stem not in sections_of:
            errors.append(f"{path.name}: no pillar with id {path.stem!r} in taxonomy.toml")
            continue
        for e in tomllib.loads(path.read_text()).get("entry", []):
            e["pillar"] = path.stem
            e["file"] = path.name
            entries.append(e)

    seen_urls: dict[str, str] = {}
    seen_titles: dict[str, str] = {}
    seen_keys: dict[str, str] = {}
    this_year = dt.date.today().year
    for e in entries:
        name = e.get("title", "<untitled>")
        where = f"{e['file']}: {name!r}"
        fields = e.keys() - {"pillar", "file"}
        if missing := REQUIRED - fields:
            errors.append(f"{where}: missing {', '.join(sorted(missing))}")
            continue
        if unknown := fields - REQUIRED - OPTIONAL:
            errors.append(f"{where}: unknown field {', '.join(sorted(unknown))}")
        if ("authors" in e) == ("org" in e):
            errors.append(f"{where}: set exactly one of authors or org")
        if "authors" in e and (not e["authors"] or not all(isinstance(a, str) and a.strip() for a in e["authors"])):
            errors.append(f"{where}: authors must be a non-empty list of names")
        sections = sections_of[e["pillar"]]
        if sections and e.get("section") not in sections:
            errors.append(f"{where}: pillar {e['pillar']!r} is split; set section to one of {', '.join(sorted(sections))}")
        elif not sections and "section" in e:
            errors.append(f"{where}: pillar {e['pillar']!r} has no sections; drop section")
        if not isinstance(e["year"], int) or not 1950 <= e["year"] <= this_year + 1:
            errors.append(f"{where}: year must be an integer between 1950 and {this_year + 1}")
        if not isinstance(e["added"], dt.date):
            errors.append(f"{where}: added must be a date like 2026-10-31")
        for key in ("url", "arxiv"):
            if "arxiv.org" in e.get(key, "") and not ARXIV_ABS.match(e[key]):
                errors.append(f"{where}: arXiv links use the versionless abstract page, https://arxiv.org/abs/NNNN.NNNNN (or cs/NNNNNNN)")
        if "arxiv" in e and ARXIV_ABS.match(e["url"]):
            errors.append(f"{where}: url is already the arXiv page; drop arxiv")
        for key in ["url"] + [k for k, _ in EXTRA_LINKS]:
            if key in e and not e[key].startswith("https://"):
                errors.append(f"{where}: {key} must start with https://")
        if e["title"].endswith("."):
            errors.append(f"{where}: title ends with a period")
        if "longlist" in e and e["longlist"] is not True:
            errors.append(f"{where}: longlist must be true; omit it to keep the entry in the README")
        if "bibtex" in e and not e["bibtex"].lstrip().startswith("@"):
            errors.append(f"{where}: bibtex must be a complete BibTeX entry starting with @")
        if "bibtex" in e and not bibkey(e):
            errors.append(f"{where}: could not read the key from bibtex")
        elif "bibtex" not in e and not BIBKEY.match(bibkey(e)):
            errors.append(f"{where}: bibtex key {bibkey(e)!r} must look like smith2026title; set bibkey")
        for seen, key, label in [
            (seen_urls, e["url"], "url"),
            (seen_titles, e["title"].casefold(), "title"),
            (seen_keys, bibkey(e), "bibtex key"),
        ]:
            if key in seen:
                errors.append(f"{where}: same {label} as {seen[key]!r}")
            seen[key] = name
    for pillar in pillars:
        if not isinstance(pillar.get("intro", ""), str):
            errors.append(f"taxonomy: intro of {pillar['title']!r} must be a string")
        start = pillar.get("start", [])
        if not isinstance(start, list) or len(set(start)) != len(start):
            errors.append(f"taxonomy: start of {pillar['title']!r} must be a list of distinct BibTeX keys")
            continue
        for key in start:
            e = next((x for x in entries if bibkey(x) == key), None)
            if not e or e["pillar"] != pillar["id"] or e.get("longlist"):
                errors.append(f"taxonomy: start of {pillar['title']!r} names {key!r}, which is not a short-list entry of this pillar")
    return pillars, entries, errors


def surname(name: str) -> str:
    tokens = name.split()
    while len(tokens) > 1 and tokens[-1].lower() in NAME_SUFFIXES:
        tokens.pop()
    start = len(tokens) - 1
    while start > 1 and tokens[start - 1].lower() in SURNAME_PARTICLES:  # the first token is the given name
        start -= 1
    return " ".join(tokens[start:])


def cite(e: dict) -> str:
    """Author part of an inline citation: Smith, Smith and Lee, or Smith et al."""
    if "cite" in e:
        return e["cite"]
    if "org" in e:
        return e["org"]
    names = [surname(a) for a in e["authors"]]
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return f"{names[0]} et al."


def ascii_word(text: str) -> str:
    folded = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", folded.lower())


def bibkey(e: dict) -> str:
    """surname + year + first significant title word, e.g. tsapelas2026nousdb."""
    if "bibtex" in e:
        match = re.match(r"\s*@\w+\s*\{\s*([^,\s]+)\s*,", e["bibtex"])
        return match.group(1) if match else ""
    if "bibkey" in e:
        return e["bibkey"]
    if "org" in e:
        who = e["org"].split()[0]
    else:
        who = surname(e["authors"][0]) if e.get("authors") else ""
    words = [w for w in (ascii_word(t) for t in re.split(r"[\s:\-]+", e["title"])) if w]
    first = next((w for w in words if w not in BIB_SKIP_WORDS), words[0] if words else "")
    return f"{ascii_word(who)}{e['year']}{first}"


def bib_escape(text: str) -> str:
    return re.sub(r"([&%$#_])", r"\\\1", text)


def render_bib_entry(e: dict) -> str:
    if "bibtex" in e:
        return e["bibtex"].strip()
    if "org" in e:
        author = f"{{{bib_escape(e['org'])}}}"
    else:
        author = " and ".join(bib_escape(a) for a in e["authors"])
    fields = [("author", author), ("title", f"{{{bib_escape(e['title'])}}}"), ("year", str(e["year"]))]
    if arxiv := ARXIV_ID.search(e.get("arxiv", e["url"])):
        fields += [("eprint", arxiv.group(1)), ("archivePrefix", "arXiv")]
    else:
        fields.append(("howpublished", bib_escape(e["venue"])))
    fields.append(("url", e["url"]))
    body = ",\n".join(f"  {name:<13} = {{{value}}}" for name, value in fields)
    return f"@misc{{{bibkey(e)},\n{body}\n}}"


def render_bib(grouped) -> str:
    """One block per README section, under a comment header naming it."""
    blocks = ["% Generated from data/papers/*.toml by scripts/build.py. Do not edit by hand."]
    rule = "% " + "=" * 76
    for pillar, sections in grouped:
        for section, members in sections:
            name = f"{pillar['title']}: {section['title']}" if section else pillar["title"]
            blocks.append(f"{rule}\n% {name}\n{rule}")
            blocks += [render_bib_entry(e) for e in members]
    return "\n\n".join(blocks) + "\n"


def render_entry(e: dict, bullet: str = "-") -> str:
    """One line: venue and year, the linked title, the authors, then any extra links.

    The parts after the title are joined with non-breaking spaces, so a wrapped line
    never leaves the title's last word or a lone link behind.
    """
    venue = f"**{nbsp(md_escape(e['venue']))}&nbsp;{e['year']}**"
    links = "".join(f"&nbsp;·&nbsp;[{label}]({md_url(e[key])})" for key, label in EXTRA_LINKS if key in e)
    return f"{bullet} {venue} · [{md_escape(e['title'])}]({md_url(e['url'])})&nbsp;·&nbsp;{nbsp(md_escape(cite(e)))}{links}"


def newest_first(entries: list[dict]) -> list[dict]:
    return sorted(entries, key=lambda e: (-e["year"], -e["added"].toordinal(), e["title"].casefold()))


def group(pillars: list[dict], entries: list[dict]) -> list[tuple[dict, list[tuple[dict | None, list[dict]]]]]:
    """Pillars with their non-empty sections, each section's entries newest first.

    A pillar without sections is one flat list, returned as a single section of None.
    """
    out = []
    for pillar in pillars:
        members = [e for e in entries if e["pillar"] == pillar["id"]]
        if "section" not in pillar:
            sections = [(None, newest_first(members))] if members else []
        else:
            sections = []
            for section in pillar["section"]:
                in_section = [e for e in members if e["section"] == section["id"]]
                if in_section:
                    sections.append((section, newest_first(in_section)))
        out.append((pillar, sections))
    return out


def render_contents(grouped) -> str:
    lines = []
    for pillar, sections in grouped:
        if not sections:
            continue
        lines.append(f"- [{pillar['title']}](#{slug(pillar['title'])})")
        lines += [f"  - [{s['title']}](#{s['id']})" for s, _ in sections if s]
    return "\n".join(lines)


def render_sections(sections, level: str) -> list[str]:
    lines = []
    for section, members in sections:
        if section:
            lines += ["", f'{level} <a id="{section["id"]}"></a>{section["title"]}', "", no_widow(section["description"])]
        lines.append("")
        lines += [render_entry(e) for e in members]
    return lines


def render_list(grouped) -> str:
    """The long list: each pillar under its own heading, its sections one level down."""
    blocks = []
    for pillar, sections in grouped:
        if sections:
            lines = [f"## {pillar['title']}", "", no_widow(pillar["description"]), *render_sections(sections, "###")]
            blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def page_path(pillar: dict) -> Path:
    return LISTS / f"{slug(pillar['title'])}.md"


def render_page(pillar: dict, start: list[dict], sections, more: bool) -> str:
    """A pillar's page: the papers to read first, its short list, then a pointer to the long list."""
    lines = [GENERATED, "", f"# {pillar['title']}", "", no_widow(pillar["description"])]
    if "intro" in pillar:
        lines += ["", no_widow(pillar["intro"])]
    if start:
        lines += ["", "## Start Here", "", "Read these first, in this&nbsp;order.", ""]
        lines += [render_entry(e, f"{i}.") for i, e in enumerate(start, 1)]
    lines += render_sections(sections, "##")
    if more:
        lead = "More papers on this topic are" if sections else "Papers on this topic are"
        lines += ["", f"{lead} in the [long&nbsp;list]({LONGLIST.name}#{slug(pillar['title'])})."]
    return "\n".join(lines) + "\n"


def render_topics(pillars: list[dict]) -> str:
    return "\n".join(
        f"- [{p['title']}]({page_path(p).relative_to(ROOT)}) - {no_widow(p['description'])}" for p in pillars
    )


def fill(readme: str, name: str, body: str) -> str:
    pattern = re.compile(rf"(<!-- BEGIN {name} -->\n).*?(<!-- END {name} -->)", re.S)
    if not pattern.search(readme):
        raise SystemExit(f"README.md: missing <!-- BEGIN {name} --> / <!-- END {name} --> markers")
    content = f"{body}\n" if body else ""
    return pattern.sub(lambda m: m.group(1) + content + m.group(2), readme)


def main() -> int:
    check = "--check" in sys.argv[1:]
    pillars, entries, errors = load()
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    by_key = {bibkey(e): e for e in entries}
    start = {pillar["id"]: [by_key[key] for key in pillar.get("start", [])] for pillar in pillars}
    first = {bibkey(e) for chosen in start.values() for e in chosen}
    short = group(pillars, [e for e in entries if not e.get("longlist") and bibkey(e) not in first])
    long = group(pillars, [e for e in entries if e.get("longlist")])
    in_long = {pillar["id"] for pillar, sections in long if sections}
    pages = {
        page_path(pillar): render_page(pillar, start[pillar["id"]], sections, pillar["id"] in in_long)
        for pillar, sections in short
        if start[pillar["id"]] or sections or pillar["id"] in in_long
    }
    topics = [pillar for pillar, _ in short if page_path(pillar) in pages]
    readme = fill(README.read_text(), "TOPICS", render_topics(topics))
    longlist = f"{LONGLIST_HEAD}\n{render_contents(long)}\n\n{render_list(long)}\n"
    bib = render_bib(group(pillars, entries))

    outputs = {README: readme, **pages, LONGLIST: longlist, BIB: bib}
    # Pages left behind by a renamed or emptied pillar.
    leftover = [p for p in sorted(LISTS.glob("*.md")) if p not in outputs and p.read_text().startswith(GENERATED)]
    if check:
        stale = [str(p.relative_to(ROOT)) for p, text in outputs.items() if not p.exists() or p.read_text() != text]
        stale += [str(p.relative_to(ROOT)) for p in leftover]
        if stale:
            print(f"{', '.join(stale)} out of date. Run `make` and commit the result.", file=sys.stderr)
            return 1
        return 0
    LISTS.mkdir(exist_ok=True)
    for path, text in outputs.items():
        path.write_text(text)
    for path in leftover:
        path.unlink()
    n_long = sum(1 for e in entries if e.get("longlist"))
    print(f"lists/: {len(pages)} topic pages with {len(entries) - n_long} entries, long list: {n_long}, references.bib: {len(entries)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
