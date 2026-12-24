"""Word copies of the round-2 manuscript, for reading in LibreOffice or Word.

    .venv/bin/python src/build_docx.py

Writes revisions.docx (the revised manuscript) and revisions_diff.docx (the same
text with every change since revisions_round1.tex as a tracked insertion or
deletion). Run src/build_diff.py first: the diff is read from revisions_diff.tex.

pandoc does the conversion. Citations are numbered the way the PDF numbers them:
tectonic builds the .bbl, and its order gives each reference its number, so the
Word files and the PDFs cite the same [n]. The Word files are convenience copies;
the PDFs remain the versions of record (layout, line numbers and float placement
differ in Word).
"""
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MACROS = r"""
\providecommand{\linelabel}[1]{}
\renewcommand{\linelabel}[1]{}
\providecommand{\newblock}{}
\providecommand{\natexlab}[1]{#1}
\providecommand{\doi}[1]{doi:#1}
\renewcommand{\doi}[1]{doi:#1}
"""
# latexdiff markup -> underline / strikeout, which TRACK_LUA turns into tracked changes
DIFF_MACROS = r"""
\renewcommand{\DIFadd}[1]{\underline{#1}}
\renewcommand{\DIFdel}[1]{\sout{#1}}
\renewcommand{\DIFaddFL}[1]{\underline{#1}}
\renewcommand{\DIFdelFL}[1]{\sout{#1}}
\renewcommand{\DIFaddbegin}{}
\renewcommand{\DIFaddend}{}
\renewcommand{\DIFdelbegin}{}
\renewcommand{\DIFdelend}{}
\renewcommand{\DIFaddbeginFL}{}
\renewcommand{\DIFaddendFL}{}
\renewcommand{\DIFdelbeginFL}{}
\renewcommand{\DIFdelendFL}{}
"""
TRACK_LUA = """
local function tracked(cls)
  return function(el)
    return pandoc.Span(el.content, pandoc.Attr("", {cls}, {author = "Round 2", date = "2026-12-23T00:00:00Z"}))
  end
end
return {{Underline = tracked("insertion"), Strikeout = tracked("deletion")}}
"""


def read_bbl(tex, tmp):
    """Reference text and short author label for each key, in the order the PDF numbers them."""
    subprocess.run(["tectonic", "--keep-intermediates", "--outdir", str(tmp), tex], cwd=ROOT, check=True,
                   capture_output=True)
    bbl = (tmp / (Path(tex).stem + ".bbl")).read_text()
    refs = []
    for m in re.finditer(r"\\bibitem\[(.*?)\]\{(.*?)\}\n(.*?)(?=\n\n|\n\\end\{thebibliography\})", bbl, re.S):
        label, key, body = m.groups()
        short = label.replace("\n", " ").split("(")[0].replace("~", " ")
        body = re.sub(r"\\penalty0 ?", "", body)
        refs.append((key, short, " ".join(body.split())))
    return refs


def number_list(nums):
    """[3, 4, 5, 9] -> '3–5, 9', as natbib's sort&compress prints it."""
    nums, out, i = sorted(set(nums)), [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(f"{nums[i]}--{nums[j]}" if j - i >= 2 else ", ".join(str(n) for n in nums[i:j + 1]))
        i = j + 1
    return ", ".join(out)


def to_docx(tex, diff=False):
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        refs = read_bbl(tex, tmp)
        num = {k: i for i, (k, _, _) in enumerate(refs, 1)}
        short = {k: s for k, s, _ in refs}
        src = (ROOT / tex).read_text()
        # Cross-references and caption numbers come from the LaTeX build, so they match the PDF.
        aux = (tmp / (Path(tex).stem + ".aux")).read_text()
        label = dict(re.findall(r"\\newlabel\{([^}]*)\}\{\{([^}]*)\}", aux))

        def number_caption(m):
            keys = [k for k in re.findall(r"\\label\{(.*?)\}", m[0]) if k in label]
            if not keys:
                return m[0]
            kind = "Figure" if m[1] == "figure" else "Table"
            return m[0].replace(r"\caption{", r"\caption{%s %s: " % (kind, label[keys[0]]), 1)

        src = re.sub(r"\\begin\{(figure|table)\}.*?\\end\{\1\}", number_caption, src, flags=re.S)
        # pandoc drops a table wrapped in \resizebox
        src = re.sub(r"\\resizebox\{\\linewidth\}\{!\}\{(\\input\{[^}]*\})\}", r"\1", src)
        src = re.sub(r"\\ref\{(.*?)\}", lambda m: label.get(m[1], "??"), src)
        src = re.sub(r"\\includegraphics\[scale=0.06\]\{orcid.pdf\}\\hspace\{1mm\}", "", src)   # icon is a PDF
        src = re.sub(r"\\citep\{(.*?)\}", lambda m: "[" + number_list([num[k.strip()] for k in m[1].split(",")]) + "]",
                     src, flags=re.S)
        src = re.sub(r"\\citet\{(.*?)\}", lambda m: f"{short[m[1].strip()]} [{num[m[1].strip()]}]", src)
        assert "\\cite" not in src.split(r"\begin{document}")[1], "unhandled citation command"
        reflist = "\n\n".join(f"[{num[k]}] {body}" for k, _, body in refs)
        src, n = re.subn(r"\\bibliography\{references_revised\}", lambda m: "\\section*{References}\n\n" + reflist, src)
        assert n == 1
        src = re.sub(r"\\bibliography\{.*?\}", "", src)   # the struck-out round-1 \bibliography in the diff
        # pandoc would read the local arxiv.sty and loop on its \normalsize; it needs none of it
        src = src.replace(r"\usepackage{arxiv}", "")
        src = re.sub(r"\\renewcommand\{\\(shorttitle|headeright|undertitle)\}", r"\\newcommand{\\\1}", src)
        src = src.replace(r"\begin{document}", MACROS + (DIFF_MACROS if diff else "") + r"\begin{document}", 1)
        work = ROOT / f".docx_{Path(tex).stem}.tex"     # in the repo root so \input and figure paths resolve
        work.write_text(src)
        cmd = ["pandoc", work.name, "-f", "latex", "-o", Path(tex).stem + ".docx", "--resource-path=.", "--number-sections"]
        if diff:
            (tmp / "track.lua").write_text(TRACK_LUA)
            cmd += ["--lua-filter", str(tmp / "track.lua")]
        try:
            r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(r.stderr)
            for line in r.stderr.splitlines():
                print("  pandoc:", line)
        finally:
            work.unlink()
    print("wrote", Path(tex).stem + ".docx")


if __name__ == "__main__":
    to_docx("revisions.tex")
    to_docx("revisions_diff.tex", diff=True)
