import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import doctext
import images


def run(*command):
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout


# Dùng hồ sơ LibreOffice riêng để không đụng phiên người dùng đang mở
def convert(source, target_format, work, pdf_import=False):
    timeout_seconds = 300
    profile = f"-env:UserInstallation={(work / 'profile').as_uri()}"
    options = ["--infilter=writer_pdf_import"] if pdf_import else []
    subprocess.run(["soffice", profile, "--headless", *options, "--convert-to", target_format,
                    "--outdir", work, source], check=True, capture_output=True, timeout=timeout_seconds)
    target = work / f"{source.stem}.{target_format}"
    if not target.exists():
        raise SystemExit(f"conversion to {target_format} failed: {source.name}")
    return target


# Tạo đủ cả bản PDF và DOCX từ file gốc
def both_formats(source, work):
    suffix = source.suffix.lower()
    if suffix not in (".pdf", ".doc", ".docx"):
        raise SystemExit(f"unsupported format: {suffix}")
    local = work / f"document{suffix}"
    shutil.copyfile(source, local)
    if suffix == ".pdf":
        return local, convert(local, "docx", work, pdf_import=True)
    docx = local if suffix == ".docx" else convert(local, "docx", work)
    return convert(docx, "pdf", work), docx


def main(source, work):
    low_text, page_dpi = 40, "110"
    work.mkdir(parents=True, exist_ok=True)
    if any(work.iterdir()):
        raise SystemExit(f"work dir is not empty: {work}")
    pdf, docx = both_formats(source, work)

    page_texts = run("pdftotext", "-layout", pdf, "-").split("\f")[:-1]
    (work / "text.txt").write_text("".join(f"=== PAGE {n}\n{t}\n" for n, t in enumerate(page_texts, 1)))
    notes = doctext.notes_text(docx)
    if notes:
        (work / "notes.txt").write_text(notes)

    (work / "pages").mkdir()
    run("pdftoppm", "-r", page_dpi, "-png", pdf, work / "pages" / "p")
    page_files = sorted((work / "pages").iterdir())
    images.sheets(page_files, work / "sheets")
    pictures = images.extract(pdf, work / "images")
    (work / "images.txt").write_text("\n".join(images.stack(pictures, work / "stacks")))

    missing, extra = doctext.diff_chars(doctext.body_text(docx), "".join(page_texts))
    print(run("pdfinfo", pdf))
    print("pages rendered:", len(page_files), "| distinct images:", len(pictures))
    print("text.txt characters:", sum(map(len, page_texts)), "| notes.txt:", bool(notes))
    print("missing in docx:", dict(missing), "| extra in docx:", dict(extra))
    print("low-text pages:", [n for n, t in enumerate(page_texts, 1) if len("".join(t.split())) < low_text])
    print("written links (may be cut at line breaks):", doctext.written_links("".join(page_texts)))
    print("embedded links:", run("pdfinfo", "-url", pdf).strip())


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: prepare.py <file.pdf|doc|docx> <new-empty-work-dir>")
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
