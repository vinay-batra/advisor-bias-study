"""Build the anonymised code and data archive for blind review.

The submission build says the prompts, seed, responses and code are "in the
anonymised archive submitted as supplementary material". This script makes
that archive and refuses to finish if anything in it could identify the
author. It is the only supported way to make it: a hand-made zip skips the
scan, and the scan is the point.

What it does, in order:

1. Takes the files git tracks at HEAD, never the working tree, so untracked
   scratch files and .env can not ride along. No .git directory goes in, so
   no commit history, author names or emails go in either.
2. Drops the files that exist to identify the author or that a reviewer has
   no use for: the reading PDF (it carries the byline), both PDFs in fact
   (the reviewer already has the submission PDF), the SSRN and venue notes,
   and the LICENSE, which names the copyright holder. A review-only LICENSE
   with no name replaces it.
3. Rewrites paper/shared.tex so the archive's own sources build an anonymous
   paper: the author block becomes "Anonymous" and the reading-build
   repository URL becomes the same archive wording the submission uses.
4. Writes a zip with fixed timestamps and no owner fields, so two runs on the
   same commit give the same bytes and the zip metadata names no one.
5. Scans every file in the zip, PDFs by extracted text and metadata, for the
   identifying strings, which are read at run time from shared.tex's author
   block, git's user and remote settings, the home directory path and the
   SSRN notes. No personal string is written into this file.

    .venv/bin/python scripts/make_anon_archive.py           # writes dist/
    .venv/bin/python scripts/make_anon_archive.py --check   # scan only

The output goes to dist/, which is gitignored. Upload the zip as the
submission's supplementary software on OpenReview.
"""

import argparse
import io
import os
import pathlib
import re
import subprocess
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
NAME = "advisor-bias-study-anon"
ZIP = DIST / f"{NAME}.zip"
HEADFILE = DIST / f"{NAME}.head"

# Files that identify the author by design, or that a reviewer cannot use.
EXCLUDE = {
    "LICENSE",
    "SSRN.md",
    "SUBMISSION.md",
    "paper/main.pdf",
    "paper/main_acl.pdf",
}
# Whole prefixes left out.
EXCLUDE_PREFIX = ("paper/ARR_", "paper/AUTHOR_", "paper/jbef/",
                  "paper/jbef_titlepage", "plans/", "isef/")

REVIEW_LICENSE = """Review copy. Provided to the reviewers, area chairs and
program committee of the venue this paper was submitted to, for the sole
purpose of reviewing the submission. You may download it, run it and inspect
it for that purpose. All other rights are reserved by the author or authors,
who are withheld for blind review. A public licence will accompany the
release made after review.
"""

FIXED_TIME = (1980, 1, 1, 0, 0, 0)


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True,
                          capture_output=True, text=True).stdout


def tracked_files():
    names = git("ls-files", "-z").split("\0")
    return sorted(n for n in names if n)


def keep(name):
    if name in EXCLUDE:
        return False
    return not name.startswith(EXCLUDE_PREFIX)


def head_bytes(name):
    return subprocess.run(["git", "-C", str(ROOT), "show", f"HEAD:{name}"],
                          check=True, capture_output=True).stdout


def anonymise_shared(text):
    text, n = re.subn(r"\\author\{.*?\}\n(?=\\date)",
                      r"\\author{Anonymous}\n", text, flags=re.S)
    if n != 1:
        raise SystemExit("make_anon_archive: could not find the \\author "
                         "block in paper/shared.tex")
    # The reading build's branch is the innermost \else, closed by one \fi
    # per nested conditional (\ifsubmission, then \ifjournal).
    text, n = re.subn(r"\\else%\nat \\url\{[^}]*\}((?:\\fi)+)\}",
                      r"\\else%\nin the anonymised archive submitted as "
                      r"supplementary material\1}", text)
    if n != 1:
        raise SystemExit("make_anon_archive: could not find the reading "
                         "build repository URL in paper/shared.tex")
    return text


def identifying_tokens():
    """Strings that would identify the author, gathered at run time."""
    toks = set()
    shared = (ROOT / "paper" / "shared.tex").read_text()
    m = re.search(r"\\author\{(.*?)\}\n\\date", shared, re.S)
    if not m:
        raise SystemExit("make_anon_archive: no \\author block to read")
    block = m.group(1)
    for email in re.findall(r"[\w.+-]+@[\w.-]+", block):
        toks.add(email.lower())
        local = email.split("@")[0]
        if len(local) >= 4:
            toks.add(local.lower())
    for orcid in re.findall(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]", block):
        toks.add(orcid.lower())
    words = re.sub(r"[\w.+-]+@[\w.-]+|\\[a-zA-Z]+|[{}\\]|orcid\.org/\S+",
                   " ", block)
    for w in re.findall(r"[A-Za-z][A-Za-z'-]{3,}", words):
        toks.add(w.lower())
    # Git identity and the remote's owner.
    for key in ("user.name", "user.email"):
        try:
            val = git("config", key).strip()
        except subprocess.CalledProcessError:
            val = ""
        if val:
            toks.add(val.lower())
            if "@" in val:
                local = val.split("@")[0]
                if len(local) >= 4:
                    toks.add(local.lower())
    for email in set(git("log", "--format=%ae%n%ce").split()):
        local = email.split("@")[0].split("+")[-1]
        if len(local) >= 4 and "noreply" not in local:
            toks.add(local.lower())
    remote = git("remote", "-v")
    for owner in re.findall(r"github\.com[:/]([\w.-]+)/", remote):
        toks.add(owner.lower())
    # The home directory, which absolute paths in outputs would carry.
    home = os.path.expanduser("~")
    toks.add(home.lower())
    toks.add(pathlib.Path(home).name.lower())
    # The author's own preprint: its SSRN abstract id and DOI.
    ssrn = ROOT / "SSRN.md"
    if ssrn.exists():
        for aid in set(re.findall(r"abstract_?id=(\d{6,})",
                                  ssrn.read_text())):
            toks.add(aid)
            toks.add(f"ssrn.{aid}")
    toks = {t for t in toks if len(t) >= 4}
    return toks


def pdf_text(data):
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(data))
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    info = " ".join(str(v) for v in (reader.metadata or {}).values())
    return text + "\n" + info


def scan(zip_path, toks):
    hits = []
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            if info.filename.startswith((".", "/")) or ".." in info.filename:
                hits.append((info.filename, "unsafe path"))
            data = z.read(info)
            texts = [data.decode("utf-8", "ignore")]
            if info.filename.lower().endswith(".pdf"):
                texts.append(pdf_text(data))
            for text in texts:
                low = text.lower()
                for t in toks:
                    if t in low:
                        hits.append((info.filename, t))
            for t in toks:
                if t in info.filename.lower():
                    hits.append((info.filename, f"name contains {t}"))
            if info.comment:
                hits.append((info.filename, "entry comment"))
        if z.comment:
            hits.append(("<zip>", "archive comment"))
    return sorted(set(hits))


def build():
    if git("status", "--porcelain", "--untracked-files=no").strip():
        print("make_anon_archive: note, the working tree has uncommitted "
              "changes; the archive is built from HEAD, not from them.")
    DIST.mkdir(exist_ok=True)
    files = [n for n in tracked_files() if keep(n)]
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED,
                         compresslevel=9) as z:
        for name in files:
            data = head_bytes(name)
            if name == "paper/shared.tex":
                data = anonymise_shared(data.decode()).encode()
            info = zipfile.ZipInfo(f"{NAME}/{name}", FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            info.create_system = 3
            z.writestr(info, data)
        info = zipfile.ZipInfo(f"{NAME}/LICENSE", FIXED_TIME)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        info.create_system = 3
        z.writestr(info, REVIEW_LICENSE)
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="scan an existing dist/ zip without rebuilding")
    args = ap.parse_args()
    if not args.check:
        files = build()
        HEADFILE.write_text(git("rev-parse", "HEAD"))
        print(f"wrote {ZIP.relative_to(ROOT)}: {len(files) + 1} files, "
              f"{ZIP.stat().st_size / 1e6:.1f} MB, from HEAD "
              f"{git('rev-parse', '--short', 'HEAD').strip()}")
    if not ZIP.exists():
        raise SystemExit("make_anon_archive: no archive to check")
    built = HEADFILE.read_text().strip() if HEADFILE.exists() else ""
    if built != git("rev-parse", "HEAD").strip():
        print("make_anon_archive: WARNING, the archive was not built from "
              "the current HEAD; rebuild it before uploading.")
    toks = identifying_tokens()
    hits = scan(ZIP, toks)
    if hits:
        print("make_anon_archive: FAIL, the archive identifies the author:")
        for name, tok in hits:
            print(f"  {name}: {tok}")
        sys.exit(1)
    print(f"anonymised archive clean: {len(toks)} identifying strings "
          "searched for in every file, PDF text and metadata, and file "
          "names; none found")


if __name__ == "__main__":
    main()
