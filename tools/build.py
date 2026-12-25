"""Draws the profile banner and the social preview of each repository. Needs Chromium and the Red Hat fonts (OFL).

    python3 tools/build.py            # everything, in parallel
"""
import base64, html, pathlib, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROJECTS = ROOT.parent
CHROME = shutil.which("chromium") or shutil.which("google-chrome-stable")
AMBER, TEAL, VIOLET, BLUE, PINK = "#e39a1f", "#1fb8a6", "#8b5cf6", "#4f7cff", "#ec4899"
FONT = "font-family:'Red Hat Display',sans-serif"
MONO = "font-family:'Red Hat Mono',monospace"


def uri(p):
    kind = "svg+xml" if p.suffix == ".svg" else p.suffix[1:]
    return f"data:image/{kind};base64," + base64.b64encode(p.read_bytes()).decode()


def ikat(cols, rows, cell, colors, base, fade=0.45, gap=2):
    """Stepped chevrons, as in Uzbek adras cloth: plain geometry, one colour per project."""
    out, period = [], 12
    for x in range(cols):
        near = min(1, x / (cols * fade))  # threads thin out to the left, so the text side stays calm
        for y in range(rows):
            step = y + abs(x % period - period // 2)
            woven = step % 4 != 3 and (x * 7 + y * 13) % 17 < near * 17
            fill, op = (colors[step // 4 % len(colors)], 1) if woven else (base, round(near, 2))
            out.append(f'<rect x="{x*cell}" y="{y*cell}" width="{cell-gap}" height="{cell-gap}" rx="2" fill="{fill}" opacity="{op}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{cols*cell}" height="{rows*cell}">{"".join(out)}</svg>'


def icons():
    """Copies of the project icons; Registr gets a light tile, its dark letter is lost on GitHub's dark theme."""
    for repo, (_, _, icon, _, _) in CARDS.items():
        svg = (PROJECTS / icon).read_text("utf-8")
        if repo == "registr":
            inner = svg[svg.index(">", svg.index("<svg")) + 1:svg.rindex("</svg>")]
            svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96"><rect x="3" y="3" width="90" height="90" rx="21" fill="#f4f6f8"/>'
                   f'<g transform="translate(16 16)">{inner}</g></svg>\n')
        (ROOT / "assets" / f"{repo}.svg").write_text(svg, "utf-8")


def shoot(body, out, w, h, scale):
    with tempfile.TemporaryDirectory() as d:
        page = pathlib.Path(d, "p.html")
        page.write_text(f'<!doctype html><meta charset=utf-8><style>*{{box-sizing:border-box;margin:0}}body{{width:{w}px;height:{h}px;overflow:hidden;{FONT}}}</style>{body}', "utf-8")
        subprocess.run([CHROME, "--headless", "--no-sandbox", "--hide-scrollbars", f"--user-data-dir={d}/u", f"--window-size={w},{h}",
                        f"--force-device-scale-factor={scale}", "--default-background-color=00000000", f"--screenshot={out}", page.as_uri()],
                       check=True, capture_output=True, timeout=60)
    print(out.relative_to(ROOT), out.stat().st_size // 1024, "KB")


def banner(theme):
    dark = theme == "dark"
    bg, ink, soft, cell = ("#10161f", "#f0f3f6", "#a3afbd", "#1a2330") if dark else ("#f4f6f8", "#14202b", "#51606f", "#e6eaee")
    art = ikat(29, 15, 16, [AMBER, TEAL, VIOLET, BLUE], cell)
    body = f'''<div style="position:relative;width:880px;height:240px;background:{bg};border-radius:14px;overflow:hidden">
<div style="position:absolute;right:0;top:0;height:240px">{art}</div>
<div style="position:absolute;left:44px;top:62px">
<div style="font-size:60px;line-height:64px;font-weight:800;letter-spacing:-1.8px;color:{ink}">Adxamjon</div>
<div style="font-size:23px;line-height:32px;font-weight:500;color:{soft};margin-top:12px">Open tools for 1C and Rust</div></div></div>'''
    shoot(body, ROOT / "assets" / f"banner-{theme}.png", 880, 240, 2)


def shot(path, w, pos="0 0", size="cover", h=440):
    return f'<div style="width:{w}px;height:{h}px;border-radius:12px 0 0 0;background:url({uri(PROJECTS / path)}) {pos}/{size} no-repeat;box-shadow:0 0 0 1px #ffffff22,0 24px 60px #0008"></div>'


def bars(rows, color):
    top = max(v for _, v in rows)
    return '<div style="width:560px;padding-top:6px">' + "".join(
        f'<div style="margin-bottom:22px"><div style="display:flex;justify-content:space-between;font-size:25px;font-weight:600;color:#dfe5eb"><span>{html.escape(n)}</span><span style="{MONO}">{v}×</span></div>'
        f'<div style="height:16px;border-radius:4px;background:#1f2a38;margin-top:8px"><div style="height:16px;border-radius:4px;width:{100*v/top:.1f}%;background:{color}"></div></div></div>' for n, v in rows) + "</div>"


def weft_art():
    code = [("Window", " {"), ("  Column", " {"), ("    Text", ' { text: "Value: {count}" }'), ("    Button", " {"),
            ("      text", ': "+"'), ("      onClicked", ": count += 1"), ("    }", ""), ("  }", ""), ("}", "")]
    lines = "".join(f'<div><span style="color:#b79cff">{html.escape(a)}</span>{html.escape(b)}</div>' for a, b in code)
    return f'<div style="width:600px;height:440px;border-radius:12px 0 0 0;background:#0a0f16;box-shadow:0 0 0 1px #ffffff22;padding:34px 32px;white-space:pre;{MONO};font-size:23px;line-height:38px;color:#dfe5eb">{lines}</div>'


CARDS = {
    "registr": ("Registr", "Runs 1C configurations without the 1C platform", "registr/docs/logo/registr.svg", AMBER,
                lambda: shot("registr/docs/screens/object.png", 620, "0 0", "900px")),
    "weft": ("Weft", "A UI language for Rust, compiled to one native program", "weft/assets/icon.svg", VIOLET, weft_art),
    "algo-skill": ("algo-skill", "Algorithms for Claude, chosen by measurement", "algo-skill/assets/icon.svg", BLUE,
                   lambda: bars([("Matrix multiplication, f32", 100), ("tanh in a loop", 59), ("Linear recurrence, k = 1024", 49), ("Search in a sorted array, up to", 24)], BLUE)),
    "1studio": ("1Studio", "One program for 1C work: bases, releases, converter, code checks", "1Studio/assets/icon.svg", TEAL,
                lambda: shot("1Studio/docs/img/editor/02-module.png", 620, "-250px -88px", "1440px")),
    "ui-catalog": ("UI Catalog", "Twelve interface styles for egui apps, dark and light", "ui-catalog/assets/icon.svg", PINK,
                   lambda: shot("ui-catalog/docs/media/liquid_glass-dark.webp", 620, "0 0", "cover")),
}


def social(repo):
    name, line, icon, color, art = CARDS[repo]
    tile = "background:#f4f6f8;padding:16px;border-radius:22px;" if repo == "registr" else ""
    bottom = 0 if repo != "algo-skill" else 84
    body = f'''<div style="position:relative;width:1280px;height:640px;background:#10161f;color:#f0f3f6;overflow:hidden">
<div style="position:absolute;left:0;top:0;width:1280px;height:48px;overflow:hidden">{ikat(80, 3, 16, [color], "#1a2330", 0.8)}</div>
<img src="{uri(PROJECTS / icon)}" style="position:absolute;left:72px;top:128px;width:104px;height:104px;{tile}">
<div style="position:absolute;left:72px;top:262px;width:510px"><div style="font-size:76px;line-height:80px;font-weight:800;letter-spacing:-2px">{name}</div>
<div style="font-size:31px;line-height:42px;font-weight:500;color:#b4bfcb;margin-top:18px">{line}</div></div>
<div style="position:absolute;left:72px;bottom:48px;{MONO};font-size:22px;color:#8a97a6">github.com/adxamjon97/{repo}</div>
<div style="position:absolute;right:{0 if repo != "algo-skill" else 72}px;bottom:{bottom}px">{art()}</div></div>'''
    shoot(body, ROOT / "social" / f"{repo}.png", 1280, 640, 1)


if __name__ == "__main__":
    icons()
    with ThreadPoolExecutor(6) as ex:
        jobs = [ex.submit(banner, t) for t in ("dark", "light")] + [ex.submit(social, r) for r in CARDS]
        for j in jobs:
            j.result()
