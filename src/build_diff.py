"""Build the highlighted-changes manuscript for revision round 2.

    .venv/bin/python src/build_diff.py

Runs latexdiff revisions_round1.tex revisions.tex > revisions_diff.tex and builds
revisions_diff.pdf with tectonic. revisions_round1.tex is the manuscript as
submitted after round 1 (frozen, with its own figures in figures/round1/ and
references_round1.bib). Round 2 needs no response letter, so this script does not
touch letter_linerefs.tex; src/letter_linerefs.py remains the round-1 tool
(original.tex baseline) and should not be rerun, or the round-1 letter's line
numbers would change.
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = "revisions_round1.tex"


def main():
    with open(ROOT / "revisions_diff.tex", "w") as fh:
        subprocess.run(["latexdiff", BASELINE, "revisions.tex"], cwd=ROOT, stdout=fh, check=True,
                       stderr=subprocess.DEVNULL)
    # Struck-out text still refers to the old Results subsection 3.1, whose label is gone.
    diff = ROOT / "revisions_diff.tex"
    text = diff.read_text().replace(r"\ref{sec:contrasts}", "3.1")
    # A struck-out \citep would keep the replaced reference (Miller et al. 2014, [35] in the
    # round-1 list) in the bibliography and shift every later number; print its old number instead.
    assert text.count(r"\citep{miller2014}") == 1
    text = text.replace(r"\citep{miller2014}", "[35]")
    diff.write_text(text)
    subprocess.run(["tectonic", "revisions_diff.tex"], cwd=ROOT, check=True, capture_output=True)
    print("wrote revisions_diff.tex and revisions_diff.pdf (changes since", BASELINE + ")")


if __name__ == "__main__":
    main()
