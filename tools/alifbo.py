"""Rewrites Uzbek Latin text in the new alphabet (sh, ch, oʻ, gʻ become ş, ç, ö, ğ). Tags, links and names stay as they are.

    python3 tools/alifbo.py FILE...     # HTML or Markdown, in place
    python3 tools/alifbo.py --test
"""
import pathlib
import re
import sys

KEEP = r"<(?:style|script)\b.*?</(?:style|script)>|<[^>]*>|`[^`]*`|\]\([^)]*\)|https?://\S+|\b(?:English|Text search|Arch Linux|fish|dictionary)\b"
PAIRS = [("O[ʻ‘'’]", "Ö"), ("o[ʻ‘'’]", "ö"), ("G[ʻ‘'’]", "Ğ"), ("g[ʻ‘'’]", "ğ"), ("S[hH]", "Ş"), ("sh", "ş"), ("C[hH]", "Ç"), ("ch", "ç")]


def convert(text):
    out, pos = [], 0
    for m in re.finditer(KEEP + r"|\Z", text, re.S):
        part = text[pos:m.start()]
        for old, new in PAIRS:
            part = re.sub(old, new, part)
        out += [part, m.group()]
        pos = m.end()
    return "".join(out)


def test():
    assert convert("Oʻzbekcha gʻoya, Chiziqli ish") == "Özbekça ğoya, Çiziqli iş"
    assert convert("Maʼlumot, tilʼ") == "Maʼlumot, tilʼ"
    assert convert('<a href="/cpp-boshlash/">C++ boshlash</a>') == '<a href="/cpp-boshlash/">C++ boşlaş</a>'
    assert convert("Alacritty, fish; Arch Linux") == "Alacritty, fish; Arch Linux"
    assert convert("GitHub’da https://a.uz/shu") == "GitHub’da https://a.uz/shu"
    print("ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test()
    else:
        for name in sys.argv[1:]:
            p = pathlib.Path(name)
            p.write_text(convert(p.read_text("utf-8")), "utf-8")
