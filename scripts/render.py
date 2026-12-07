#!/usr/bin/env python3
"""Draw the profile artwork in the portfolio's style.

GitHub will not load web fonts inside an SVG, so type is drawn as paths from
glyphs.json (Big Shoulders Display and JetBrains Mono, both OFL).

draw() writes assets/ and fills the BANNER, LINKS, TAPE, STATS and FOOTER
markers in the README. update_oss_prs.py calls it with the live counts.
"""
import hashlib
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "glyphs.json"), encoding="utf-8") as f:
    GLYPHS = json.load(f)

README = "README.md"
RAW = "https://raw.githubusercontent.com/RudraDudhat2509/RudraDudhat2509/main/assets"
CREAM, INK, ORANGE, DIM = "#F0E4CE", "#130F0B", "#FF8A4A", "#8F8270"
# (paper, text) per GitHub theme
THEMES = {"light": (CREAM, INK), "dark": (INK, CREAM)}
W = 1000

NOW = ("TRANSFORMER BLOCK + ROPE", "tokenizer, autograd, attention: done")

# (name, state) mirrors the build ladder on the portfolio
LADDER = [
    ("TOKENIZER", "done"), ("AUTOGRAD", "done"), ("ATTENTION", "done"),
    ("CHAR MLP", "done"), ("TRANSFORMER", "now"), ("KV-CACHE", "next"),
    ("QUANTIZATION", "next"), ("PARALLELISM", "next"), ("VECTOR DB", "next"),
    ("AGENT", "next"),
]

LINKS = [
    ("portfolio", "PORTFOLIO", "https://rudradudhat2509.github.io/"),
    ("notes", "FIELD NOTES", "https://rudradudhat2509.github.io/notes.html"),
    ("linkedin", "LINKEDIN", "https://www.linkedin.com/in/rdudhat-iitbhilai/"),
    ("x", "@RUDRABUILDS", "https://twitter.com/rudrabuilds"),
    ("email", "EMAIL", "mailto:contact.rdudhat@gmail.com"),
]


def width(s, font, size, track=0):
    f = GLYPHS[font]
    k = size / f["upm"]
    return sum(f["g"][c][0] * k + track for c in s) - track


def text(s, font, size, x, y, fill, track=0, anchor="start", extra=""):
    f = GLYPHS[font]
    k = size / f["upm"]
    total = width(s, font, size, track)
    x -= {"start": 0, "middle": total / 2, "end": total}[anchor]
    paths, pen = [], 0
    for c in s:
        adv, d = f["g"][c]
        if d:
            paths.append(f'<path transform="translate({pen:.0f})" d="{d}"/>')
        pen += adv + track / k
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})" '
            f'fill="{fill}" {extra}>{"".join(paths)}</g>')


def svg(h, body, label, css="", w=W):
    motion = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
            f'<style>{css}{motion}</style>{body}</svg>\n')


def monogram(cx, cy, size, fill):
    w, h = GLYPHS["monogram"]["size"]
    k = size / max(w, h)
    return (f'<path transform="translate({cx - w * k / 2:.1f} {cy - h * k / 2:.1f}) '
            f'scale({k:.4f})" fill="{fill}" fill-rule="evenodd" '
            f'd="{GLYPHS["monogram"]["d"]}"/>')


def seal(cx, cy, r, ink):
    ring = "STUDENT · IIT BHILAI ’28 · BUILT BY HAND · KEEP BUILDING · "
    step = 360 / len(ring)
    letters = "".join(
        f'<g transform="rotate({i * step:.2f} {cx} {cy})">'
        f'{text(c, "mono", 11, cx, cy - r, ink, anchor="middle")}</g>'
        for i, c in enumerate(ring)
    )
    return f'<g class="spin">{letters}</g>{monogram(cx, cy, r * 1.25, ink)}'


def hero(paper, ink):
    size = 218
    keep_x = 46 + width("I ", "display", size)
    keep_w = width("KEEP", "display", size)
    build_end = 46 + width("BUILDING", "display", size)
    card_x, card_y = 556, 438
    body = [
        f'<rect width="{W}" height="560" fill="{paper}"/>',
        f'<rect class="slab" x="{keep_x - 20:.0f}" y="28" width="{keep_w + 40:.0f}" '
        f'height="198" fill="{ORANGE}" transform="rotate(-2.5 {keep_x + keep_w / 2:.0f} 127)"/>',
        text("I", "display", size, 46, 218, ink),
        # dark type on the orange slab in both themes
        text("KEEP", "display", size, keep_x, 218, INK),
        # outline type: fat stroke first, paper fill on top hides inner overlaps
        text("BUILDING", "display", size, 46, 400, ink,
             extra=f'stroke="{ink}" stroke-width="52" stroke-linejoin="round"'),
        text("BUILDING", "display", size, 46, 400, paper),
        f'<circle cx="{build_end + 36:.0f}" cy="381" r="19" fill="{ORANGE}"/>',
        seal(868, 128, 82, ink),
        text("RUDRA DUDHAT", "display", 44, 48, 480, ink, track=1),
        text("NAVI MUMBAI · IIT BHILAI ’28", "mono", 14, 50, 510, ink, track=2.2),
        '<g transform="rotate(1.6 750 480)">',
        f'<rect x="{card_x + 9}" y="{card_y + 9}" width="396" height="88" fill="{ORANGE}"/>',
        f'<rect x="{card_x}" y="{card_y}" width="396" height="88" fill="{INK}" '
        f'stroke="{CREAM}" stroke-opacity="{0.35 if paper == INK else 0}"/>',
        text("NOW BUILDING", "mono", 11, card_x + 20, card_y + 22, ORANGE, track=2),
        text(NOW[0], "display", 34, card_x + 20, card_y + 55, CREAM),
        f'<rect class="blink" x="{card_x + 28 + width(NOW[0], "display", 34):.0f}" '
        f'y="{card_y + 29}" width="12" height="28" fill="{ORANGE}"/>',
        text(NOW[1], "mono", 11, card_x + 20, card_y + 75, CREAM),
        "</g>",
    ]
    css = (".spin{transform-origin:868px 128px;animation:spin 40s linear infinite}"
           "@keyframes spin{to{transform:rotate(360deg)}}"
           ".blink{animation:blink 1.1s steps(2,start) infinite}"
           "@keyframes blink{to{visibility:hidden}}")
    return svg(560, "".join(body),
               "I keep building. Rudra Dudhat, Navi Mumbai, IIT Bhilai 2028. "
               "Now building: transformer block with RoPE.", css)


def strip(words, size, y, h, bg, fg, gid, seconds, reverse=False):
    """One scrolling tape. Two copies of the run make the loop seamless."""
    run, x = [], 0
    while x < W + 200:
        for word in words:
            run.append(text(word, "display", size, x, y + h / 2 + size * 0.36, fg))
            x += width(word, "display", size) + 30
            run.append(f'<circle cx="{x:.0f}" cy="{y + h / 2}" r="{size * 0.11:.0f}" '
                       f'fill="{fg}" opacity=".65"/>')
            x += 30
    direction = "reverse" if reverse else "normal"
    css = (f".{gid}{{animation:{gid} {seconds}s linear infinite {direction}}}"
           f"@keyframes {gid}{{to{{transform:translateX(-{x:.0f}px)}}}}")
    body = (f'<rect x="-40" y="{y}" width="{W + 80}" height="{h}" fill="{bg}"/>'
            f'<g class="{gid}"><g id="{gid}">{"".join(run)}</g>'
            f'<use href="#{gid}" x="{x:.0f}"/></g>')
    return body, css


def tapes(merged, paper, ink):
    low, low_css = strip(
        ["TOKENIZER", "AUTOGRAD", "ATTENTION", "KV-CACHE", "QUANTIZATION"],
        40, 108, 58, ink, paper, "low", 38, reverse=True)
    top, top_css = strip(
        [f"{merged} PRS MERGED UPSTREAM", "KEEP BUILDING", "BUILD MY OWN LLM"],
        46, 40, 66, ORANGE, INK, "top", 32)
    body = (f'<g transform="rotate(1.8 500 137)">{low}</g>'
            f'<g transform="rotate(-2.2 500 73)">{top}</g>')
    return svg(196, body, f"{merged} PRs merged upstream. Keep building.",
               top_css + low_css)


def footer():
    body, css = strip(
        ["NRG", "UNCHARTED", "2AM VALORANT", "LATE NIGHT DRIVES", "MCD", "PS5"],
        32, 0, 48, ORANGE, INK, "off", 34)
    return svg(48, body, "Off the clock: NRG, Uncharted, 2am Valorant, "
               "late night drives, McD, PS5.", css)


def header(words, ink):
    end = 2 + width(words, "display", 84)
    body = (text(words, "display", 84, 2, 80, ink)
            + f'<circle cx="{end + 16:.0f}" cy="72" r="8" fill="{ORANGE}"/>')
    return svg(96, body, words.title())


def ladder(paper, ink):
    body = []
    for i, (name, state) in enumerate(LADDER):
        x, y = (i % 5) * 201, (i // 5) * 90
        box = f'x="{x + 1}" y="{y + 1}" width="194" height="80"'
        if state == "done":
            body.append(f'<rect {box} fill="{ink}" stroke="{ink}" stroke-width="2"/>')
            fg = paper
        elif state == "now":
            body.append(f'<rect {box} fill="{ORANGE}" stroke="{ORANGE}" stroke-width="2"/>')
            fg = INK
        else:
            body.append(f'<rect {box} fill="none" stroke="{DIM}" stroke-width="2" '
                        f'stroke-dasharray="7 5"/>')
            fg = DIM
        label = {"done": "DONE", "now": "BUILDING", "next": "NEXT"}[state]
        body.append(text(f"{i + 1:02d}  {label}", "mono", 10, x + 14, y + 24, fg, track=1.6))
        body.append(text(name, "display", 32, x + 14, y + 64, fg))
    done = ", ".join(n.lower() for n, s in LADDER if s == "done")
    return svg(174, "".join(body),
               f"Done: {done}. Building: transformer. Then KV-cache, quantization, "
               "parallelism, vector database, agent.")


def stats(merged, repos, review, ink):
    body = []
    for i, (n, label) in enumerate((
        (merged, "PRS MERGED"), (repos, "REPOS I DON’T OWN"), (review, "STILL IN REVIEW"),
    )):
        x = i * 340
        body.append(text(str(n), "display", 150, x + 2, 128, ORANGE if i == 0 else ink))
        body.append(text(label, "mono", 13, x + 4, 160, ink, track=2))
    return svg(176, "".join(body),
               f"{merged} PRs merged into {repos} repos, {review} still in review.")


def chip(label, ink, solid):
    w = math.ceil(width(label, "mono", 12, 1.8) + 32)
    fill, stroke, fg = (ORANGE, ORANGE, INK) if solid else ("none", ink, ink)
    body = (f'<rect x="1" y="1" width="{w - 2}" height="32" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="2"/>'
            + text(label, "mono", 12, w / 2, 21.5, fg, track=1.8, anchor="middle"))
    return svg(34, body, label, w=w)


def write(name, body):
    with open(f"assets/{name}.svg", "w", encoding="utf-8", newline="\n") as f:
        f.write(body)
    # GitHub caches images by URL, so the URL changes only when the art does.
    return f"{RAW}/{name}.svg?v={hashlib.sha1(body.encode()).hexdigest()[:8]}"


def picture(name, make, alt, attrs='width="100%"'):
    light, dark = (write(f"{name}-{t}", make(*THEMES[t])) for t in ("light", "dark"))
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{dark}">'
            f'<img src="{light}" alt="{alt}" {attrs}></picture>')


def link(href, inner):
    # Unlinked images get a GitHub lightbox link that breaks the theme switch.
    return f'<a href="{href}">{inner}</a>'


def fill(content, tag, markup):
    start, end = f"<!-- {tag}:START -->", f"<!-- {tag}:END -->"
    return re.sub(re.escape(start) + r".*?" + re.escape(end),
                  lambda _: f"{start}\n\n{markup}\n\n{end}", content, flags=re.DOTALL)


def draw(merged, repos, review):
    os.makedirs("assets", exist_ok=True)
    site = "https://rudradudhat2509.github.io/"
    me = "https://github.com/RudraDudhat2509"
    llm = f"{me}/build-your-own-llm"
    prs = ("https://github.com/search?type=pullrequests&q="
           "author%3ARudraDudhat2509+is%3Amerged+-user%3ARudraDudhat2509")
    blocks = {
        "BANNER": link(site, picture(
            "hero", hero,
            "I keep building. Rudra Dudhat, student at IIT Bhilai, writing an LLM "
            "from scratch.")),
        "LINKS": "\n".join(
            link(href, picture(
                f"link-{name}", lambda p, i, n=name, l=label: chip(l, i, n == "portfolio"),
                label, 'height="34"'))
            for name, label, href in LINKS),
        "TAPE": link(prs, picture("tape", lambda p, i: tapes(merged, p, i),
                                  f"{merged} PRs merged upstream")),
        "STATS": link(prs, picture(
            "stats", lambda p, i: stats(merged, repos, review, i),
            f"{merged} PRs merged into {repos} repos, {review} still in review")),
        "LADDER": link(llm, picture(
            "ladder", ladder,
            "Tokenizer, autograd, attention and char MLP done. Transformer block in "
            "progress.")),
        "FOOTER": link(site, f'<img src="{write("footer", footer())}" '
                       'alt="Off the clock: NRG, Uncharted, 2am Valorant" width="100%">'),
    }
    for key, words, href in (
        ("llm", "BUILD MY OWN LLM", llm), ("oss", "OTHER PEOPLE’S CODE", prs),
        ("work", "THINGS THAT WORK", f"{me}?tab=repositories"),
    ):
        blocks[f"H-{key.upper()}"] = link(href, picture(
            f"h-{key}", lambda p, i, w=words: header(w, i), words.title()))

    with open(README, encoding="utf-8") as f:
        content = f.read()
    for tag, markup in blocks.items():
        content = fill(content, tag, markup)
    with open(README, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"drew artwork ({merged} merged, {repos} repos, {review} in review)")
