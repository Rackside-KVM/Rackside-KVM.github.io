#!/usr/bin/env python3
"""Writes the user guides: docs/ (English) and pt/docs/ (Portuguese), from docs/user in the OS repository.

    python3 docs.py [<docs/user folder of the OS repository>]

The folder defaults to ../Rackside-RM10/docs/user, a checkout beside this one. The guides are written
there, versioned with the firmware; this script only turns them into pages, in the design of the
"Website: docs page" board of the project's design canvas. For each guide it writes:

- <slug>.html, the page for people;
- <slug>.md, the same guide in Markdown with absolute links, for AI assistants;

install.sh, the installer for GL.iNet's firmware (scripts/installer in the OS repository), and, for
the whole site, llms.txt (the list of guides, https://llmstxt.org) and llms-full.txt (every
English guide in one file), and docs/search-<lang>.json for the search box.

Plain Python: the Markdown it reads is the small part the guides use (front matter, headings,
paragraphs, lists, tables, quotes, code, links, images, bold).
"""
import json
import re
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path

from build import BRAND, T as SITE, ver as asset_ver

N = BRAND["name"]
SITE_URL = BRAND["site"].rstrip("/")
REPO = BRAND["repo"]
SRC_IN_REPO = "docs/user"  # where the guides live in the OS repository

L = {
    "en": dict(base="/docs/", other="pt", docs="Docs", search="Search the docs", no_results="Nothing found.",
               results="{n} results", toc="On this page", ai="For AI assistants", ai_md="This page as Markdown",
               ai_llms="llms.txt (every guide)", prev="Before", next="Next", ver="For version {v}",
               edit="Improve this page on GitHub", menu="Guides", groups_label="Guides", skip="Skip to content",
               home_title="Start here"),
    "pt": dict(base="/pt/docs/", other="en", docs="Guia", search="Buscar no guia", no_results="Nada encontrado.",
               results="{n} resultados", toc="Nesta página", ai="Para assistentes de IA", ai_md="Esta página em Markdown",
               ai_llms="llms.txt (todos os guias)", prev="Antes", next="Próximo", ver="Para a versão {v}",
               edit="Melhore esta página no GitHub", menu="Guias", groups_label="Guias", skip="Pular para o conteúdo",
               home_title="Comece aqui"),
}


# ---------------------------------------------------------------- reading


def front_matter(text):
    """(fields, body) of a guide that starts with a --- block of `key: value` lines."""
    if not text.startswith("---\n"):
        return {}, text
    head, body = text[4:].split("\n---\n", 1)
    fields = {}
    for line in head.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fields[k.strip()] = v.strip()
    return fields, body.lstrip("\n")


def slug_of(name):
    return "index" if name == "README.md" else name[:-3]


def groups_of(body):
    """The guide list of the start page: (group heading, [file names]) for each ## with a list of links."""
    groups, current = [], None
    for line in body.splitlines():
        if line.startswith("## "):
            current = (line[3:].strip(), [])
            groups.append(current)
        elif current is not None:
            m = re.match(r"- \[[^\]]+\]\(([\w-]+\.md)\)", line)
            if m:
                current[1].append(m.group(1))
    return [g for g in groups if g[1]]


def version(src):
    """X.Y of the newest release tag reachable in the OS repository, or None."""
    try:
        tag = subprocess.run(["git", "-C", str(src), "describe", "--tags", "--abbrev=0"],
                             capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None
    m = re.match(r"v?(\d+)\.(\d+)", tag)
    return f"{m.group(1)}.{m.group(2)}" if m else None


# ---------------------------------------------------------------- links


def target(href, lang, md=False):
    """Where a link of a guide goes on the site. Guides become pages (or .md copies), the pictures go to
    /docs/images, anything else in the OS repository goes to GitHub."""
    if re.match(r"[a-z]+:", href) or href.startswith("#"):
        return href
    path, _, frag = href.partition("#")
    frag = f"#{frag}" if frag else ""
    depth = 1 if lang == "pt" else 0  # pt guides sit one folder down in docs/user/pt
    parts = [p for p in path.split("/") if p not in ("", ".")]
    up = 0
    while parts and parts[0] == "..":
        parts.pop(0)
        up += 1
    if up == 0 or (up == 1 and depth == 1):
        rest = "/".join(parts)
        if up == 1 or rest.startswith("images/"):
            return f"/docs/{rest}" if rest.startswith("images/") else f"/docs/{rest}"
        if rest.endswith(".md"):
            page = slug_of(rest)
            base = L[lang]["base"]
            if md:
                return f"{SITE_URL}{base}{page}.md{frag}"
            return f"{base}{'' if page == 'index' else page + '.html'}{frag}"
        return f"{L[lang]['base']}{rest}{frag}"
    # Out of docs/user: the file in the repository.
    inside = SRC_IN_REPO.split("/") + (["pt"] if depth else [])
    inside = inside[: len(inside) - up]
    return f"{REPO}/blob/main/{'/'.join(inside + parts)}{frag}"


def absolute(url):
    return SITE_URL + url if url.startswith("/") else url


# ---------------------------------------------------------------- Markdown


def inline(text, lang):
    """Inline Markdown: code, images, links, bold, italics. Everything else is escaped."""
    out, i = [], 0
    pat = re.compile(r"`([^`]+)`|!\[([^\]]*)\]\(([^)]+)\)|\[([^\]]+)\]\(([^)]+)\)|\*\*(.+?)\*\*|(?<![\w*])_(.+?)_(?!\w)")
    for m in pat.finditer(text):
        out.append(escape(text[i:m.start()]))
        if m.group(1) is not None:
            out.append(f"<code>{escape(m.group(1))}</code>")
        elif m.group(3) is not None:
            out.append(f'<img src="{escape(target(m.group(3), lang))}" alt="{escape(m.group(2))}" loading="lazy">')
        elif m.group(5) is not None:
            href = target(m.group(5), lang)
            ext = ' rel="noopener"' if href.startswith("http") and not href.startswith(SITE_URL) else ""
            out.append(f'<a href="{escape(href)}"{ext}>{inline(m.group(4), lang)}</a>')
        elif m.group(6) is not None:
            out.append(f"<b>{inline(m.group(6), lang)}</b>")
        else:
            out.append(f"<em>{inline(m.group(7), lang)}</em>")
        i = m.end()
    out.append(escape(text[i:]))
    return "".join(out)


def anchor(text, seen):
    a = re.sub(r"[^\w\s-]", "", text.lower(), flags=re.UNICODE)
    a = re.sub(r"[\s_]+", "-", a).strip("-") or "section"
    base, n = a, 2
    while a in seen:
        a, n = f"{base}-{n}", n + 1
    seen.add(a)
    return a


def blocks(body):
    """Split the body in blocks: (kind, lines)."""
    lines = body.splitlines()
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append(("code", lines[i + 1:j]))
            i = j + 1
            continue
        if line.startswith("#"):
            out.append(("h", [line]))
            i += 1
            continue
        kind = ("quote" if line.startswith(">") else "table" if line.startswith("|")
                else "ul" if re.match(r"- ", line) else "ol" if re.match(r"\d+\. ", line) else "p")
        j = i + 1
        while j < len(lines) and lines[j].strip() and not lines[j].startswith(("#", "```")):
            nxt = lines[j]
            if kind == "p" and (nxt.startswith((">", "|")) or re.match(r"(- |\d+\. )", nxt)):
                break
            if kind in ("ul", "ol") and not (nxt.startswith(" ") or re.match(r"(- |\d+\. )", nxt)):
                break
            if kind == "quote" and not nxt.startswith(">"):
                break
            if kind == "table" and not nxt.startswith("|"):
                break
            j += 1
        out.append((kind, lines[i:j]))
        i = j
    return out


def items(lines):
    """The items of a list, each joined from its first line and the indented lines after it."""
    out = []
    for line in lines:
        m = re.match(r"(- |\d+\. )(.*)", line)
        if m:
            out.append(m.group(2))
        else:
            out[-1] += " " + line.strip()
    return out


def render(body, lang):
    """(title, html of the article body, [(anchor, heading)] of the ## headings, plain text for search)."""
    html, toc, seen, title, plain = [], [], set(), "", []
    for kind, lines in blocks(body):
        if kind == "h":
            level = len(lines[0]) - len(lines[0].lstrip("#"))
            text = lines[0][level:].strip()
            plain.append(text)
            if level == 1:
                title = text
                continue
            a = anchor(text, seen)
            m = re.match(r"(\d+)\. (.*)", text)
            inner = (f'<span class="num" aria-hidden="true">{m.group(1)}</span><span><span class="sr">{m.group(1)}. </span>{inline(m.group(2), lang)}</span>'
                     if m else inline(text, lang))
            if level == 2:
                toc.append((a, text))
            html.append(f'<h{level} id="{a}"{" class=\"numbered\"" if m else ""}>{inner}</h{level}>')
        elif kind == "p":
            text = " ".join(l.strip() for l in lines)
            plain.append(text)
            m = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", text)
            if m:
                html.append(f'<figure class="shot"><div class="frame"><img src="{escape(target(m.group(2), lang))}" alt="{escape(m.group(1))}" '
                            f'width="456" height="180" loading="lazy"></div><figcaption>{escape(m.group(1))}</figcaption></figure>')
            else:
                lead = ' class="lead"' if not any(x.startswith(("<p", "<h", "<ul", "<ol")) for x in html) else ""
                html.append(f"<p{lead}>{inline(text, lang)}</p>")
        elif kind in ("ul", "ol"):
            its = items(lines)
            plain.extend(its)
            if kind == "ol":
                lis = "".join(f'<li><span class="num" aria-hidden="true">{n}</span><div>{inline(t, lang)}</div></li>'
                              for n, t in enumerate(its, 1))
                html.append(f'<ol class="steps">{lis}</ol>')
            else:
                html.append("<ul>" + "".join(f"<li>{inline(t, lang)}</li>" for t in its) + "</ul>")
        elif kind == "quote":
            text = " ".join(l.lstrip(">").strip() for l in lines)
            plain.append(text)
            m = re.match(r"\*\*(.+?)\*\*\s*(.*)", text)
            head = f"<b>{inline(m.group(1), lang)}</b>" if m else ""
            rest = m.group(2) if m else text
            html.append(f'<aside class="note"><span class="led g" aria-hidden="true"></span><div>{head}<p>{inline(rest, lang)}</p></div></aside>')
        elif kind == "table":
            rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines]
            head, rows = rows[0], [r for r in rows[2:]]
            plain.extend(" ".join(r) for r in rows)
            th = "".join(f'<th scope="col">{inline(c, lang)}</th>' for c in head)
            trs = "".join("<tr>" + "".join(
                (f'<th scope="row">{inline(c, lang)}</th>' if k == 0 else f"<td>{inline(c, lang)}</td>") for k, c in enumerate(r)) + "</tr>"
                for r in rows)
            html.append(f'<div class="tablewrap"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
        elif kind == "code":
            html.append(f"<pre><code>{escape(chr(10).join(lines))}</code></pre>")
    return title, "\n".join(html), toc, re.sub(r"[*`_>#|\[\]()]", " ", " ".join(plain))


def markdown_copy(fields, body, lang):
    """The guide for AI assistants: front matter kept, every link and picture absolute."""
    def fix(m):
        bang, text, href = m.group(1), m.group(2), m.group(3)
        url = target(href, lang, md=not bang)
        return f"{bang}[{text}]({absolute(url)})"
    body = re.sub(r"(!?)\[([^\]]*)\]\(([^)]+)\)", fix, body)
    head = "".join(f"{k}: {v}\n" for k, v in fields.items())
    return f"---\n{head}---\n\n{body}"


# ---------------------------------------------------------------- pages


def page(lang, guide, guides, groups, ver):
    l, t = L[lang], SITE[lang]
    e = escape
    other = L[l["other"]]
    here = guide["slug"]
    url = lambda g, la=lang: f"{L[la]['base']}{'' if g == 'index' else g + '.html'}"
    landing = "/" if lang == "en" else "/pt/"
    nav = "".join(f'<a href="{landing}#{i}">{e(n)}</a>' for i, n in t["nav"])
    nav += f'<a href="{l["base"]}" aria-current="page">{e(l["docs"])}</a>'
    en_url, pt_url = url(here, "en"), url(here, "pt")
    seg = (f'<a href="{en_url}" hreflang="en" lang="en" aria-current="{str(lang == "en").lower()}">EN</a>'
           f'<a href="{pt_url}" hreflang="pt-BR" lang="pt-BR" aria-current="{str(lang == "pt").lower()}">PT</a>')

    side = []
    for heading, files in groups:
        links = "".join(
            f'<a href="{url(slug_of(f))}"{" aria-current=\"page\"" if slug_of(f) == here else ""}><span class="led" aria-hidden="true"></span>{e(guides[slug_of(f)]["title"])}</a>'
            for f in files)
        side.append(f'<div class="grp"><span class="lbl">{e(heading)}</span>{links}</div>')
    home = (f'<a href="{l["base"]}"{" aria-current=\"page\"" if here == "index" else ""}><span class="led" aria-hidden="true"></span>'
            f'{e(guides["index"]["title"])}</a>')
    side_html = side[0].replace('</span>', '</span>' + home, 1) + "".join(side[1:])

    order = ["index"] + [slug_of(f) for _, files in groups for f in files]
    k = order.index(here)
    prev = order[k - 1] if k > 0 else None
    nxt = order[k + 1] if k + 1 < len(order) else None
    pager = ""
    if prev or nxt:
        pager = '<nav class="pager" aria-label="' + e(l["groups_label"]) + '">'
        pager += (f'<a href="{url(prev)}"><span class="lbl">‹ {e(l["prev"])}</span>{e(guides[prev]["title"])}</a>' if prev else "<span></span>")
        pager += (f'<a class="nx" href="{url(nxt)}"><span class="lbl">{e(l["next"])} ›</span>{e(guides[nxt]["title"])}</a>' if nxt else "")
        pager += "</nav>"

    group = next((h for h, files in groups if f"{here}.md" in files), None)
    crumb = f'<a href="{l["base"]}">{e(l["docs"])}</a>' + (f'<span aria-hidden="true">›</span><span>{e(group)}</span>' if group else "")
    tape = f'<span class="tape">{e(l["ver"].format(v=ver))}</span>' if ver else ""
    toc = "".join(f'<a href="#{a}">{e(h)}</a>' for a, h in guide["toc"])
    toc_block = (f'<nav class="toc-list" aria-label="{e(l["toc"])}"><span class="lbl">{e(l["toc"])}</span><div class="list">{toc}</div></nav>'
                 if toc else "")
    toc_mobile = f'<details class="jump"><summary>{e(l["toc"])}</summary><div class="list">{toc}</div></details>' if toc else ""
    md_url = f"{l['base']}{here}.md"
    edit = (f'<a href="{REPO}/blob/main/{SRC_IN_REPO}/{"pt/" if lang == "pt" else ""}{guide["file"]}" rel="noopener">{e(l["edit"])}</a> · '
            if BRAND.get("repo_public") else "")

    return f"""<!DOCTYPE html>
<html lang="{"en" if lang == "en" else "pt-BR"}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(guide["title"])} · {e(N)}</title>
<meta name="description" content="{e(guide["description"])}">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#121110">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="alternate" hreflang="en" href="{SITE_URL}{en_url}">
<link rel="alternate" hreflang="pt-BR" href="{SITE_URL}{pt_url}">
<link rel="alternate" type="text/markdown" href="{md_url}">
<link rel="stylesheet" href="/assets/site.css?v={asset_ver('site.css')}">
<script src="/assets/docs.js" defer></script>
</head>
<body class="docs" data-lang="{lang}" data-results="{e(l["results"])}" data-none="{e(l["no_results"])}">
<a class="skip" href="#main">{e(l["skip"])}</a>
<header class="top">
<div class="wrap">
<a class="logo" href="{landing}"><img src="/assets/mark.svg" alt="" width="46" height="25"><span>{e(N)}</span></a>
<nav class="nav" aria-label="{e(t['nav_label'])}">{nav}</nav>
<div class="seg" role="group" aria-label="{e(t['lang_label'])}">{seg}</div>
<a class="btn sec small" href="{REPO}">GitHub</a>
</div>
</header>

<div class="doclay">
<details class="side" open>
<summary class="menu">{e(l["menu"])}</summary>
<div class="side-in">
<div class="search" role="search">
<label class="sr" for="q">{e(l["search"])}</label>
<input id="q" type="search" placeholder="{e(l["search"])}" autocomplete="off" spellcheck="false">
<kbd aria-hidden="true">/</kbd>
</div>
<div class="results" id="results" hidden><p class="count" id="count" aria-live="polite"></p><div id="hits"></div></div>
<nav class="guides" aria-label="{e(l["groups_label"])}">{side_html}</nav>
</div>
</details>

<main id="main">
<article class="doc">
<div class="crumb">{crumb}{tape}</div>
<h1>{e(guide["title"])}</h1>
{toc_mobile}
{guide["html"]}
{pager}
<p class="edit">{edit}<a href="{md_url}">{e(l["ai_md"])}</a></p>
</article>
</main>

<aside class="toc">
{toc_block}
<div class="ai"><span class="lbl">{e(l["ai"])}</span><a href="{md_url}">{e(l["ai_md"])}</a><a href="/llms.txt">{e(l["ai_llms"])}</a></div>
</aside>
</div>

<footer class="foot">
<div class="wrap">
<span class="name">{e(N)}</span>
<a href="{l["base"]}">{e(t['nav_docs'])}</a>
<a href="{REPO}">{e(t['f_source'])}</a>
<a href="{REPO}/releases">{e(t['f_releases'])}</a>
<a href="{REPO}/blob/main/LICENSE.md">{e(t['f_license'])}</a>
<span class="note">{e(t['f_note'])}</span>
</div>
</footer>
</body>
</html>
"""


def load(folder, lang):
    guides = {}
    for f in sorted(folder.glob("*.md")):
        fields, body = front_matter(f.read_text(encoding="utf-8"))
        title, html, toc, plain = render(body, lang)
        guides[slug_of(f.name)] = dict(file=f.name, slug=slug_of(f.name), fields=fields, body=body,
                                       title=fields.get("title", title), description=fields.get("description", ""),
                                       html=html, toc=toc, plain=plain)
    return guides


def main():
    root = Path(__file__).resolve().parent
    src = Path(sys.argv[1] if len(sys.argv) > 1 else root.parent / "Rackside-RM10" / SRC_IN_REPO).resolve()
    if not (src / "README.md").is_file():
        sys.exit(f"{src}: not the docs/user folder of the OS repository")
    ver = version(src)
    # The installer for GL.iNet's firmware, filled from the OS repository's config (scripts/installer).
    subprocess.run([str(src.parent.parent / "scripts" / "installer" / "make.sh"), str(root / "install.sh")], check=True)
    llms, full = [], []
    for lang, folder in (("en", src), ("pt", src / "pt")):
        if not (folder / "README.md").is_file():
            print(f"no {lang} guides in {folder}, skipped")
            continue
        out = root / L[lang]["base"].strip("/")
        if out.exists():
            shutil.rmtree(out)
        out.mkdir(parents=True)
        guides = load(folder, lang)
        groups = groups_of(guides["index"]["body"])
        missing = [f for _, fs in groups for f in fs if slug_of(f) not in guides]
        if missing:
            sys.exit(f"{lang}: the start page lists guides that do not exist: {missing}")
        index = []
        for slug, g in guides.items():
            name = "index" if slug == "index" else slug
            (out / f"{name}.html").write_text(page(lang, g, guides, groups, ver), encoding="utf-8")
            (out / f"{name}.md").write_text(markdown_copy(g["fields"], g["body"], lang), encoding="utf-8")
            index.append(dict(t=g["title"], d=g["description"], u=L[lang]["base"] + ("" if slug == "index" else slug + ".html"),
                              h=[h for _, h in g["toc"]], x=g["plain"][:6000]))
        (root / "docs" / f"search-{lang}.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        if lang == "en":
            for heading, files in [("Start", ["README.md"])] + groups:
                llms.append(f"\n## {heading}\n")
                for f in files:
                    g = guides[slug_of(f)]
                    llms.append(f"- [{g['title']}]({SITE_URL}/docs/{g['slug']}.md): {g['description']}")
                    full.append(markdown_copy(g["fields"], g["body"], lang))
        print(f"wrote {len(guides)} {lang} guides in {out.relative_to(root)}")
    shutil.copytree(src / "images", root / "docs" / "images", dirs_exist_ok=True)
    head = (f"# {N}\n\n> Open firmware for the GL.iNet Comet Pro (GL-RM10) KVM over IP, built on PiKVM: no cloud, "
            f"a front touch screen, A/B updates with a trial start, signed releases, always reversible.\n\n"
            f"User guides for people who use the device. Each one is Markdown at the address below; the same guides "
            f"in Portuguese are under {SITE_URL}/pt/docs/. Source and releases: {REPO}. Every guide in one file: "
            f"{SITE_URL}/llms-full.txt.\n")
    (root / "llms.txt").write_text(head + "\n".join(llms) + "\n", encoding="utf-8")
    (root / "llms-full.txt").write_text(f"# {N}: user guides\n\n" + "\n\n".join(full), encoding="utf-8")
    print("wrote llms.txt and llms-full.txt")


if __name__ == "__main__":
    main()
