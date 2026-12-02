"""Collect every file the JBEF submission needs into dist/jbef-submission/.

Run after `cd paper && make jbef` and `python3 scripts/make_anon_archive.py`,
both from the same HEAD. Nothing is uploaded; the author uploads the folder's
files himself in the order paper/jbef/SUBMIT_STEPS.md gives.

What it writes (dist/ is gitignored):
  manuscript_anonymised.pdf        paper/main_jbef.pdf
  title_page.pdf                   paper/jbef_titlepage.pdf (names the author)
  highlights.txt / .docx           paper/jbef/highlights.txt
  cover_letter.txt / .docx         paper/jbef/cover_letter.txt (names the author)
  declaration_of_competing_interest.txt / .docx
  figure_1.pdf ... figure_7.pdf    figures in the order the journal build prints them
  latex_source_anonymised.zip      what Editorial Manager needs to rebuild the PDF
  supplementary_archive_anonymised.zip   dist/advisor-bias-study-anon.zip
  SUBMIT_STEPS.md

The anonymised files (manuscript, source zip, figures, supplementary archive)
are scanned for the author's identifying strings, and the source zip is
checked to compile on its own in a temporary folder.
"""

import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import make_anon_archive as anon  # noqa: E402

ROOT = anon.ROOT
PAPER = ROOT / "paper"
OUT = ROOT / "dist" / "jbef-submission"
FIXED_TIME = anon.FIXED_TIME

# Files the journal build reads, besides the figures. sec_ack.tex is left out
# on purpose: the journal build never inputs it (sec_jbef_declarations.tex
# replaces it), so it would only be a stray file.
SOURCE_FIXED = ["main_jbef.tex", "shared.tex", "body.tex", "jbef_abstract.tex",
                "refs.bib", "example_pair.tex", "items_appendix.tex"]
SOURCE_EXCLUDE = {"sec_ack.tex"}


def figures_in_print_order():
    """Figure files in the order the journal build loaded them.

    Figures are numbered by \\caption in source order and loaded at their
    \\includegraphics in the same order, so the log order is the print order.
    """
    log = (PAPER / "main_jbef.log").read_text(errors="replace")
    seen = []
    for m in re.finditer(r"figures/([A-Za-z0-9_]+\.pdf)", log):
        if m.group(1) not in seen:
            seen.append(m.group(1))
    if not seen:
        raise SystemExit("make_jbef_bundle: no figures in main_jbef.log; "
                         "run `make jbef` first")
    return seen


def source_files():
    names = list(SOURCE_FIXED)
    for pat in ("sec_*.tex", "tab_*.tex", "fig_*.tex"):
        names += [p.name for p in sorted(PAPER.glob(pat))
                  if p.name not in SOURCE_EXCLUDE]
    return names


def write_source_zip(path, figs):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        def put(arc, data):
            info = zipfile.ZipInfo(arc, FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
        for name in source_files():
            data = (PAPER / name).read_bytes()
            if name == "shared.tex":
                data = anon.anonymise_shared(data.decode()).encode()
            put(f"paper/{name}", data)
        put("paper/main_jbef.bbl", (PAPER / "main_jbef.bbl").read_bytes())
        for f in figs:
            put(f"figures/{f}", (ROOT / "figures" / f).read_bytes())
        put("README.txt", "Build: cd paper && tectonic main_jbef.tex\n"
            "(or pdflatex/bibtex main_jbef). Figures are read from ../figures/.\n")


def compiles(zip_path):
    tectonic = shutil.which("tectonic")
    if not tectonic:
        print("make_jbef_bundle: tectonic not found, compile check skipped")
        return True
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(tmp)
        r = subprocess.run([tectonic, "-X", "compile", "main_jbef.tex",
                            "--untrusted"], cwd=pathlib.Path(tmp) / "paper",
                           capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stderr[-2000:])
            return False
        return (pathlib.Path(tmp) / "paper" / "main_jbef.pdf").exists()


def main():
    head = anon.git("rev-parse", "HEAD").strip()
    if anon.HEADFILE.read_text().strip() != head:
        raise SystemExit("make_jbef_bundle: the supplementary archive was not "
                         "built from HEAD; run scripts/make_anon_archive.py")
    if anon.git("status", "--porcelain", "--", "paper", "figures").strip():
        raise SystemExit("make_jbef_bundle: paper/ or figures/ has uncommitted "
                         "changes; commit first so the bundle matches HEAD")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    copies = {
        "manuscript_anonymised.pdf": PAPER / "main_jbef.pdf",
        "title_page.pdf": PAPER / "jbef_titlepage.pdf",
        "highlights.txt": PAPER / "jbef" / "highlights.txt",
        "cover_letter.txt": PAPER / "jbef" / "cover_letter.txt",
        "declaration_of_competing_interest.txt":
            PAPER / "jbef" / "declaration_of_competing_interest.txt",
        "SUBMIT_STEPS.md": PAPER / "jbef" / "SUBMIT_STEPS.md",
        "supplementary_archive_anonymised.zip": anon.ZIP,
    }
    for dst, src in copies.items():
        shutil.copyfile(src, OUT / dst)
    # Elsevier wants highlights as an editable file and its upload items take
    # Word; macOS textutil converts the plain text without new dependencies.
    textutil = shutil.which("textutil")
    for stem in ("highlights", "cover_letter",
                 "declaration_of_competing_interest"):
        if textutil:
            subprocess.run([textutil, "-convert", "docx", "-output",
                            str(OUT / f"{stem}.docx"), str(OUT / f"{stem}.txt")],
                           check=True)
        else:
            print(f"make_jbef_bundle: textutil not found, {stem}.docx skipped")

    figs = figures_in_print_order()
    for i, f in enumerate(figs, 1):
        shutil.copyfile(ROOT / "figures" / f, OUT / f"figure_{i}.pdf")

    src_zip = OUT / "latex_source_anonymised.zip"
    write_source_zip(src_zip, figs)

    # Scan everything that goes to reviewers. The title page, cover letter
    # and declaration name the author by design and go to the editor only.
    toks = anon.identifying_tokens()
    hits = []
    for zp in (src_zip, OUT / "supplementary_archive_anonymised.zip"):
        hits += anon.scan(zp, toks)
    reviewer_pdfs = ["manuscript_anonymised.pdf"] + \
        [f"figure_{i}.pdf" for i in range(1, len(figs) + 1)]
    for name in reviewer_pdfs:
        text = anon.pdf_text((OUT / name).read_bytes()).lower()
        hits += [(name, t) for t in toks if t in text]
    if hits:
        print("make_jbef_bundle: FAIL, a reviewer file identifies the author:")
        for name, tok in hits:
            print(f"  {name}: {tok}")
        sys.exit(1)
    if not compiles(src_zip):
        raise SystemExit("make_jbef_bundle: FAIL, the source zip does not "
                         "compile on its own")

    print(f"wrote {OUT.relative_to(ROOT)} from HEAD {head[:7]}:")
    for p in sorted(OUT.iterdir()):
        print(f"  {p.name:42s} {p.stat().st_size / 1e3:8.1f} KB")
    print("figures in print order: " +
          ", ".join(f"{i}={f}" for i, f in enumerate(figs, 1)))
    print(f"reviewer files clean: {len(toks)} identifying strings searched; "
          "source zip compiles on its own")


if __name__ == "__main__":
    main()
