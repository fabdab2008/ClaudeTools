#!/usr/bin/env python3
"""
pdf2md - PDF to Markdown converter

Features
  convert   Convert a single PDF to Markdown
  batch     Convert up to 5 PDFs in one run
  split     Split a large PDF into N partitions (or fixed-size chunks),
            optionally converting each partition to Markdown

Install:  pip install pymupdf pymupdf4llm
Usage:    python pdf2md.py convert report.pdf
          python pdf2md.py batch a.pdf b.pdf c.pdf -o out/
          python pdf2md.py split big.pdf --parts 4
          python pdf2md.py split big.pdf --pages-per-part 50 --to-markdown
          python pdf2md.py            (no arguments -> interactive menu)
"""

import argparse
import sys
from pathlib import Path

try:
    import pymupdf
    import pymupdf4llm
except ImportError:
    sys.exit("Missing dependencies. Run: pip install pymupdf pymupdf4llm")

MAX_BATCH = 5


# --------------------------------------------------------------------------- #
# Core functions
# --------------------------------------------------------------------------- #
def validate_pdf(path: Path) -> Path:
    """Raise a readable error if the path is not a usable PDF."""
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")
    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Not a PDF file: {path}")
    return path


def convert_pdf(pdf_path, out_dir=None, pages=None, images=False, ocr=False) -> Path:
    """Convert one PDF to Markdown. Returns the path of the .md file.

    pages  : optional list of 0-based page numbers to convert.
    images : if True, extract embedded images next to the .md file.
    ocr    : if True, OCR pages that need it (scanned PDFs; slower, needs Tesseract).
    """
    pdf_path = validate_pdf(Path(pdf_path))
    out_dir = Path(out_dir) if out_dir else pdf_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    md_path = out_dir / f"{pdf_path.stem}.md"

    kwargs = {"show_progress": False, "use_ocr": ocr}
    if pages is not None:
        kwargs["pages"] = pages
    if images:
        img_dir = out_dir / f"{pdf_path.stem}_images"
        img_dir.mkdir(exist_ok=True)
        kwargs.update(write_images=True, image_path=str(img_dir))

    text = pymupdf4llm.to_markdown(str(pdf_path), **kwargs)
    if not text.strip():
        print(f"  warning: no text found in {pdf_path.name} "
              f"(scanned PDF? try --ocr)")
    md_path.write_text(text, encoding="utf-8")
    return md_path


def batch_convert(pdf_paths, out_dir=None, images=False, ocr=False):
    """Convert up to MAX_BATCH PDFs. Returns (succeeded, failed) lists."""
    pdf_paths = [Path(p) for p in pdf_paths]
    if not pdf_paths:
        raise ValueError("No PDFs given.")
    if len(pdf_paths) > MAX_BATCH:
        raise ValueError(
            f"Batch mode accepts at most {MAX_BATCH} PDFs "
            f"(you gave {len(pdf_paths)})."
        )

    succeeded, failed = [], []
    for i, p in enumerate(pdf_paths, 1):
        print(f"[{i}/{len(pdf_paths)}] {p.name}")
        try:
            succeeded.append(convert_pdf(p, out_dir, images=images, ocr=ocr))
        except Exception as exc:  # keep going; report at the end
            print(f"  failed: {exc}")
            failed.append((p, str(exc)))
    return succeeded, failed


def compute_ranges(total_pages, parts=None, pages_per_part=None):
    """Return a list of (start, end) 0-based inclusive page ranges."""
    if (parts is None) == (pages_per_part is None):
        raise ValueError("Give exactly one of --parts or --pages-per-part.")

    if parts is not None:
        if parts < 1:
            raise ValueError("--parts must be at least 1.")
        if parts > total_pages:
            raise ValueError(
                f"Cannot make {parts} parts from a {total_pages}-page PDF."
            )
        base, extra = divmod(total_pages, parts)  # spread remainder evenly
        ranges, start = [], 0
        for i in range(parts):
            size = base + (1 if i < extra else 0)
            ranges.append((start, start + size - 1))
            start += size
        return ranges

    if pages_per_part < 1:
        raise ValueError("--pages-per-part must be at least 1.")
    return [
        (s, min(s + pages_per_part, total_pages) - 1)
        for s in range(0, total_pages, pages_per_part)
    ]


def split_pdf(pdf_path, out_dir=None, parts=None, pages_per_part=None):
    """Split a PDF into partitions. Returns list of new PDF paths."""
    pdf_path = validate_pdf(Path(pdf_path))
    out_dir = Path(out_dir) if out_dir else pdf_path.parent / f"{pdf_path.stem}_parts"
    out_dir.mkdir(parents=True, exist_ok=True)

    with pymupdf.open(pdf_path) as src:
        if src.needs_pass:
            raise ValueError("PDF is password-protected.")
        ranges = compute_ranges(src.page_count, parts, pages_per_part)
        width = len(str(len(ranges)))
        outputs = []
        for n, (start, end) in enumerate(ranges, 1):
            name = f"{pdf_path.stem}_part{str(n).zfill(width)}_p{start + 1}-{end + 1}.pdf"
            out_path = out_dir / name
            with pymupdf.open() as part:
                part.insert_pdf(src, from_page=start, to_page=end)
                part.save(out_path, garbage=3, deflate=True)
            print(f"  part {n}/{len(ranges)}: pages {start + 1}-{end + 1} -> {out_path.name}")
            outputs.append(out_path)
    return outputs


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def build_parser():
    p = argparse.ArgumentParser(
        prog="pdf2md", description="PDF to Markdown converter"
    )
    sub = p.add_subparsers(dest="command")

    c = sub.add_parser("convert", help="convert a single PDF")
    c.add_argument("pdf")
    c.add_argument("-o", "--out-dir", help="output folder (default: next to the PDF)")
    c.add_argument("--images", action="store_true", help="extract embedded images")
    c.add_argument("--ocr", action="store_true", help="OCR scanned pages (slower)")

    b = sub.add_parser("batch", help=f"convert up to {MAX_BATCH} PDFs")
    b.add_argument("pdfs", nargs="+")
    b.add_argument("-o", "--out-dir", help="output folder (default: next to each PDF)")
    b.add_argument("--images", action="store_true", help="extract embedded images")
    b.add_argument("--ocr", action="store_true", help="OCR scanned pages (slower)")

    s = sub.add_parser("split", help="split a large PDF into partitions")
    s.add_argument("pdf")
    s.add_argument("-o", "--out-dir", help="output folder (default: <name>_parts/)")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("-n", "--parts", type=int, help="number of partitions")
    g.add_argument("-p", "--pages-per-part", type=int, help="pages in each partition")
    s.add_argument("--to-markdown", action="store_true",
                   help="also convert every partition to Markdown")
    s.add_argument("--ocr", action="store_true", help="OCR scanned pages (slower)")
    return p


def run(args):
    if args.command == "convert":
        md = convert_pdf(args.pdf, args.out_dir, images=args.images, ocr=args.ocr)
        print(f"Done: {md}")

    elif args.command == "batch":
        ok, bad = batch_convert(args.pdfs, args.out_dir, images=args.images, ocr=args.ocr)
        print(f"\n{len(ok)} converted, {len(bad)} failed")
        for md in ok:
            print(f"  ok: {md}")
        for pdf, err in bad:
            print(f"  failed: {pdf} ({err})")
        if bad:
            return 1

    elif args.command == "split":
        pieces = split_pdf(args.pdf, args.out_dir,
                           parts=args.parts, pages_per_part=args.pages_per_part)
        print(f"Created {len(pieces)} partitions in {pieces[0].parent}")
        if args.to_markdown:
            print("Converting partitions to Markdown...")
            for piece in pieces:
                print(f"  {convert_pdf(piece, piece.parent, ocr=args.ocr)}")
    return 0


def interactive():
    print("PDF -> Markdown\n  1) Convert one PDF\n  2) Batch convert (max 5)\n  3) Split a PDF")
    choice = input("Choose 1/2/3: ").strip()
    if choice == "1":
        return run(argparse.Namespace(
            command="convert", pdf=input("PDF path: ").strip().strip('"'),
            out_dir=None, images=False, ocr=False))
    if choice == "2":
        raw = input(f"PDF paths (up to {MAX_BATCH}, comma-separated): ")
        pdfs = [x.strip().strip('"') for x in raw.split(",") if x.strip()]
        return run(argparse.Namespace(command="batch", pdfs=pdfs,
                                      out_dir=None, images=False, ocr=False))
    if choice == "3":
        pdf = input("PDF path: ").strip().strip('"')
        with pymupdf.open(pdf) as d:
            print(f"This PDF has {d.page_count} pages.")
        n = int(input("How many partitions? "))
        md = input("Also convert partitions to Markdown? (y/n): ").lower() == "y"
        return run(argparse.Namespace(command="split", pdf=pdf, out_dir=None,
                                      parts=n, pages_per_part=None, to_markdown=md, ocr=False))
    print("Invalid choice.")
    return 1


def main():
    if len(sys.argv) == 1:
        return interactive()
    args = build_parser().parse_args()
    if not args.command:
        build_parser().print_help()
        return 1
    try:
        return run(args)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
