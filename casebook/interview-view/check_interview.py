"""Checks for one interview-view case: heading coverage, numbers, table rows, browser run.

Usage: python3 check_interview.py <slug> [--no-browser]
Reads ../<slug>/casebook.md and ../<slug>/interview-view/*.md, *.html, widgets.json.
Prints a report; exits 1 if any check fails. Heading and number misses need a human look:
the condensed text may carry the item under different words.
"""
import html
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SECTIONS = {"case-brief": "Case brief", "walkthrough": "Design walkthrough", "deep-dives": "Technical deep dives", "quick-review": "Quick review"}


def section(md, title):
    m = re.search(rf"^## {re.escape(title)}\s*$(.*?)(?=^## |\Z)", md, re.S | re.M)
    return m.group(1) if m else ""


def plain(text):
    text = re.sub(r"\]\([^)]*\)", "]", text)             # drop link targets
    text = re.sub(r'(href|src)="[^"]*"', "", text)
    text = re.sub(r"\{#[^}]*\}", "", text)
    text = re.sub(r"</?[A-Za-z!][^<>]*>", " ", text)
    return html.unescape(text)  # so `&#x27;` is not read as the number 27


def numbers(text):
    text = plain(text)
    text = re.sub(r"^#{3,4} \d+\.", "", text, flags=re.M)  # step numbers in headings
    found = set()
    for m in re.finditer(r"\$?\d[\d,]*(?:\.\d+)?", text):
        tok = m.group(0).replace(",", "")
        if tok.lstrip("$") in {"0", "1", "2"}:
            continue
        found.add(tok)
    return found


def headings(text):
    return [re.sub(r"\s*\{#.*\}", "", h).strip() for h in re.findall(r"^#{3,4} (.+)$", text, re.M)]


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def table_rows(text):
    # Source tables are mostly inline HTML; some casebooks use Markdown tables instead.
    html = [len(re.findall(r"<tr>", t)) - 1 for t in re.findall(r"<table>.*?</table>", text, re.S)]
    return html + md_rows(re.sub(r"<table>.*?</table>", "", text, flags=re.S))


def md_rows(text):
    rows, cur = [], 0
    for line in text.split("\n"):
        if line.startswith("|"):
            cur += 1
        elif cur:
            rows.append(cur - 2)
            cur = 0
    if cur:
        rows.append(cur - 2)
    return rows


def main():
    slug = sys.argv[1]
    src = (HERE.parent / slug / "casebook.md").read_text()
    out_dir = HERE.parent / slug / "interview-view"
    ok = True
    for key, title in SECTIONS.items():
        md_path = out_dir / f"{key}.md"
        if not md_path.exists():
            print(f"[{key}] missing")
            ok = False
            continue
        s, o = section(src, title), md_path.read_text()
        on = norm(plain(o)).replace(" ", "")
        miss_h = [h for h in headings(s) if norm(re.sub(r"^\d+\.\s*", "", plain(h))).replace(" ", "") not in on]
        o_nums = {n.replace(",", "") for n in re.findall(r"\$?\d[\d,]*(?:\.\d+)?", plain(o))}
        miss_n = sorted(n for n in numbers(s) if n not in o_nums and n.lstrip("$") not in {x.lstrip("$") for x in o_nums})
        src_rows, out_rows = sorted(table_rows(s), reverse=True), sorted(md_rows(o), reverse=True)
        row_short = [r for r in src_rows if not any(x >= r for x in out_rows)]
        print(f"[{key}] headings {len(headings(s)) - len(miss_h)}/{len(headings(s))}"
              + (f" missing={miss_h}" if miss_h else ""))
        print(f"[{key}] numbers {len(numbers(s)) - len(miss_n)}/{len(numbers(s))}" + (f" missing={miss_n}" if miss_n else ""))
        print(f"[{key}] tables source={src_rows} output={out_rows}" + (f" SHORT={row_short}" if row_short else " ok"))
        ok &= not miss_h and not miss_n and not row_short
    if "--no-browser" not in sys.argv:
        ok &= browser(out_dir)
    sys.exit(0 if ok else 1)


def browser(out_dir):
    from playwright.sync_api import sync_playwright
    good = True
    with sync_playwright() as p:
        b = p.chromium.launch()
        for key in SECTIONS:
            f = out_dir / f"{key}.html"
            if not f.exists():
                continue
            pg = b.new_page(viewport={"width": 1300, "height": 900})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(f.as_uri())
            for wi, w in enumerate(pg.locator(".widget[data-key]").all()):
                scen = w.locator(".w-scen button")
                n = scen.count()
                if n:
                    for i in range(n):
                        scen.nth(i).click()
                        nxt = w.locator(".w-ctrl button", has_text="Next")
                        for _ in range(20):
                            nxt.click()
                        if not w.locator(".w-outcome").is_visible():
                            errs.append(f"scenario {i} outcome hidden at end")
                        w.screenshot(path=str(out_dir / f".shot-{key}-{i}.png"))
                else:
                    for _ in range(3):
                        w.locator(".fc").click()
                        w.locator(".w-ctrl button", has_text="Got it").click()
                    w.screenshot(path=str(out_dir / f".shot-{key}-cards.png"))
            print(f"[{key}] browser errors={errs or 'none'}")
            good &= not errs
        b.close()
    return good


if __name__ == "__main__":
    main()
