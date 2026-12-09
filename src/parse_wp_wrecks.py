"""Parse Wikipedia shipwreck list pages into one row per wreck.

Output: data/derived/wp_wrecks_parsed.parquet with columns
  page, year, month, day, ship, flag, desc, loss, links, mechanism
`loss` is the first sentence of the description with the voyage sentence and
references removed; `links` are the wiki link targets inside `loss`, in order.
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "data" / "raw" / "wp_wrecks" / "pages"
OUT = ROOT / "data" / "derived"
OUT.mkdir(parents=True, exist_ok=True)

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
MONTH_RE = "|".join(MONTHS)

REF_RE = re.compile(r"<ref[^>/]*/>|<ref[^>]*>.*?</ref>", re.S)
LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]+))?\]\]")
TEMPLATE_RE = re.compile(r"\{\{[^{}]*\}\}")

# Mechanism rules, applied to the loss sentence in lower case. Order matters:
# collision and fire beat everything, stranding beats foundering because
# "struck a rock and sank" is a stranding loss.
RULES = [
    ("collision", r"collid|collision|run down by|was run into|ran into (?:by )?the|in collision"),
    ("fire", r"\bfire\b|burnt|burned|exploded|explosion"),
    ("stranding", r"ashore|aground|strand|struck (?:a |the )?(?:rock|reef|bank|sand|shoal|bar|ledge|pier|breakwater|cliff)"
                  r"|struck the [A-Z]|wrecked (?:on|at|near|in|upon)|on the rocks|went on (?:shore|the)|ran on|run on|beached"
                  r"|struck (?:on|upon)|onto (?:the )?(?:rock|sand|bank)"),
    ("foundered", r"founder|sank|sunk|capsiz|waterlogged|abandoned|scuttled"),
    ("missing", r"no further trace|presumed .*foundered|was never heard|went missing|disappeared"),
]
RULES = [(k, re.compile(p, re.I)) for k, p in RULES]


def strip_templates(s):
    for _ in range(4):
        s2 = TEMPLATE_RE.sub("", s)
        if s2 == s:
            break
        s = s2
    return s


def loss_sentence(desc):
    d = REF_RE.sub("", desc)
    d = d.replace("''", "")
    # first sentence; protect "St." and initials crudely
    d = re.sub(r"\b(St|Mt|Capt|Co|No)\.", r"\1<dot>", d)
    first = re.split(r"(?<=[a-z\]\)])\.\s", d, maxsplit=1)[0]
    return first.replace("<dot>", ".").strip()


def classify(loss):
    low = loss  # patterns are case-insensitive except "struck the [A-Z]"
    for k, rx in RULES:
        if rx.search(low):
            return k
    if re.search(r"\bwrecked\b|\blost\b", low, re.I):
        return "wrecked_unspecified"
    return "other"


def items(text):
    """Yield (heading_stack, item_text) for each shipwreck list item."""
    pos = 0
    headings = {}
    for m in re.finditer(r"^(={2,4})\s*([^=]+?)\s*\1\s*$|\{\{\s*shipwreck list item", text, re.M):
        if m.group(1):
            headings[len(m.group(1))] = m.group(2)
            for k in list(headings):
                if k > len(m.group(1)):
                    del headings[k]
            continue
        # find matching closing braces
        i, depth = m.start(), 0
        j = i
        while j < len(text):
            if text.startswith("{{", j):
                depth += 1
                j += 2
            elif text.startswith("}}", j):
                depth -= 1
                j += 2
                if depth == 0:
                    break
            else:
                j += 1
        yield dict(headings), text[m.start():j]


def field(item, name):
    m = re.search(r"\|\s*" + name + r"\s*=(.*?)(?=\n\s*\|\s*\w+\s*=|\}\}\s*$)", item, re.S)
    return m.group(1).strip() if m else ""


def date_from(headings, title):
    year = int(re.search(r"(1[5-9]\d\d)", title).group(1))
    month = day = None
    m = re.search(MONTH_RE, title)
    if m:
        month = MONTHS.index(m.group(0)) + 1
    for lvl in sorted(headings):
        h = headings[lvl]
        md = re.match(r"(\d{1,2})\s+(" + MONTH_RE + r")", h)
        if md:
            day, month = int(md.group(1)), MONTHS.index(md.group(2)) + 1
        elif h in MONTHS:
            month = MONTHS.index(h) + 1
    return year, month, day


def main():
    rows = []
    for f in sorted(PAGES.glob("*.wiki")):
        title = f.stem
        text = f.read_text(encoding="utf-8")
        for heads, it in items(text):
            desc = field(it, "desc")
            if not desc:
                continue
            year, month, day = date_from(heads, title)
            loss = loss_sentence(desc)
            loss_plain = strip_templates(loss)
            links = [l.strip() for l, _ in LINK_RE.findall(loss_plain)
                     if not re.match(r"(?i)(file|image|category):", l)]
            readable = LINK_RE.sub(lambda m: m.group(2) or m.group(1), loss_plain)
            rows.append(dict(page=title, year=year, month=month, day=day,
                             ship=re.sub(r"''|\[\[|\]\]", "", field(it, "ship"))[:120],
                             flag=field(it, "flag")[:200], desc=desc[:3000],
                             loss=readable, links="|".join(links),
                             mechanism=classify(readable)))
    df = pd.DataFrame(rows)
    df.to_parquet(OUT / "wp_wrecks_parsed.parquet", index=False)
    print(df.shape)
    print(df.mechanism.value_counts())
    print(df.groupby(df.year // 25 * 25).size())


if __name__ == "__main__":
    main()
