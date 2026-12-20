# ClaudeTools

1. PDF to Markdown converter to reduce token wastage.

# ABOUT PDF TO MARKDOWN CONVERTER

A small, single-file Python tool that converts PDFs to clean Markdown, so you can feed documents to an AI assistant like Claude using far fewer tokens.

- **Convert** one PDF
- **Batch convert** up to 5 PDFs at once
- **Split** a large PDF into as many partitions as you want (and optionally convert each one)

Works offline on Windows, macOS and Linux. Your files never leave your PC.

--

## Why Markdown? (saving Claude tokens)

Every message you send to Claude counts against a token budget (your plan's usage limits and the model's context window). How you hand over a document changes how much of that budget it eats.

A PDF is a layout format, not a text format. When you upload one, the assistant has to deal with more than the words:

- Pages can be processed as text **and** as page images, so you pay for both.
- Headers, footers, page numbers, repeated logos and odd line breaks get carried along as noise.
- Large PDFs can fill the context window quickly, leaving less room for your questions and the answers.

Markdown is plain text that keeps only what matters: headings, paragraphs, lists, tables and emphasis. Converting first usually means:

- **Fewer tokens per document**, so more documents fit in one conversation and your usage limit lasts longer. The saving varies a lot with the PDF (image-heavy and heavily formatted files save the most), so measure on your own files rather than trusting a fixed number.
- **Cleaner structure.** Headings and tables stay machine-readable, which helps the model find and cite the right section.
- **Reusable text.** A `.md` file is easy to search, diff, edit, trim and paste into any tool.
- **Control.** You can delete irrelevant chapters before sending, or use the split feature to send only the part you need.

Rule of thumb: if the question is about the *text* of a document, send Markdown. If it depends on how a page *looks* (charts, diagrams, photos, scanned layouts), keep the original PDF or the relevant page.

---

## What kinds of PDFs it can convert

Works well:

- Text-based PDFs (exported from Word, LaTeX, Google Docs, web pages, e-books)
- Reports, manuals, papers, notes, training material, contracts
- PDFs with headings, bullet lists and ruled (bordered) tables
- Large documents, using the split feature

Works with `--ocr` (slower, needs Tesseract installed):

- Scanned PDFs and photographed pages

Not supported:

- Password-protected PDFs (remove the password first)
- Files that are not PDFs

---

## Features

| Feature | Command | Notes |
|---|---|---|
| Single convert | `convert` | One PDF to one `.md` file |
| Batch convert | `batch` | Up to **5** PDFs per run; one failure does not stop the rest |
| Split | `split` | By number of partitions (`--parts`) or pages per partition (`--pages-per-part`) |
| Split and convert | `split --to-markdown` | Creates the partition PDFs and a `.md` for each |
| Image extraction | `--images` | Saves embedded images next to the `.md` file |
| OCR | `--ocr` | For scanned pages |
| Interactive menu | run with no arguments | Prompts you step by step |

Splitting spreads pages evenly. For example, a 10-page PDF split into 3 parts gives 4, 3 and 3 pages. Output files are named like `report_part2_p4-6.pdf`, so you can see which pages each one holds.

---

## Limitations

- **Scanned PDFs** contain no real text. Without `--ocr` you get an empty file (the tool warns you). OCR accuracy depends on scan quality.
- **Tables without borders** may come out as plain text rather than a Markdown table. Ruled tables work best. Always check important tables.
- **Complex layouts** (many columns, sidebars, text boxes, magazine pages) can come out in the wrong reading order.
- **Charts, diagrams and photos** are not described. Only text is converted; `--images` just saves the pictures as files.
- **Math formulas** are usually flattened into plain characters, not LaTeX.
- **Headers, footers and page numbers** may be included as text.
- **Batch limit:** 5 PDFs per run (run the command again for more).
- **Split is page-based.** It cuts by page count, not by chapter or section.
- **Heading detection is heuristic.** It is based on font sizes, so PDFs that fake headings with bold text only may lose the heading levels.

Always skim the output before relying on it for anything important.

---

## Installation

### 1. Requirements

- Python **3.10 or newer** ([python.org/downloads](https://www.python.org/downloads/)). On Windows, tick **"Add Python to PATH"** during install.
- Git (optional, only if you want to clone the repo)

Check your Python version:

```
python --version
```

(On macOS/Linux you may need `python3` instead of `python`.)

### 2. Get the code

With Git:

```
git clone https://github.com/<your-username>/pdf2md.git
cd pdf2md
```

Or click **Code > Download ZIP** on the repository page, unzip it, and open a terminal in that folder.

### 3. Create a virtual environment (recommended)

Windows (PowerShell):

```
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Windows (Command Prompt):

```
python -m venv .venv
.venv\Scripts\activate.bat
```

macOS / Linux:

```
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install the dependencies

```
pip install -r requirements.txt
```

### 5. (Optional) Install Tesseract for scanned PDFs

Only needed if you use `--ocr`.

- Windows: install from the [UB Mannheim builds](https://github.com/UB-Mannheim/tesseract/wiki) and add it to your PATH
- macOS: `brew install tesseract`
- Linux (Debian/Ubuntu): `sudo apt install tesseract-ocr`

---

## Usage

### Interactive mode

Run with no arguments and follow the prompts:

```
python pdf2md.py
```

### Convert a single PDF

```
python pdf2md.py convert report.pdf
python pdf2md.py convert report.pdf -o output_folder
python pdf2md.py convert report.pdf --images
python pdf2md.py convert scanned.pdf --ocr
```

By default the `.md` file is saved next to the PDF.

### Batch convert (up to 5)

```
python pdf2md.py batch a.pdf b.pdf c.pdf -o output_folder
```

If you give more than 5 files, the tool stops with a clear message and converts nothing.

### Split a large PDF

Into a number of partitions:

```
python pdf2md.py split big.pdf --parts 4
```

Into fixed-size chunks:

```
python pdf2md.py split big.pdf --pages-per-part 50
```

Split and convert every partition to Markdown:

```
python pdf2md.py split big.pdf --parts 4 --to-markdown
```

Partitions are saved in a `<name>_parts/` folder (or the folder given with `-o`).

### Paths with spaces

Wrap them in quotes:

```
python pdf2md.py convert "C:\Users\me\Documents\My Report.pdf"
```

### Help

```
python pdf2md.py --help
python pdf2md.py split --help
```

---

## Tips for using the output with Claude

1. Convert the PDF, then open the `.md` file and delete parts you do not need (cover pages, indexes, boilerplate).
2. For very long documents, split first and send only the relevant partition.
3. Paste the text into the chat or attach the `.md` file.
4. If a table or figure matters, check it against the original PDF page.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `Missing dependencies` message | Run `pip install -r requirements.txt` in the activated virtual environment |
| `python` is not recognized (Windows) | Reinstall Python with "Add Python to PATH" ticked, or try `py pdf2md.py ...` |
| Empty `.md` output | The PDF is probably scanned. Install Tesseract and add `--ocr` |
| `--ocr` fails | Tesseract is not installed or not on your PATH |
| "PDF is password-protected" | Remove the password in your PDF viewer first |
| Words in the wrong order | Complex multi-column layout; try splitting the PDF or editing the output |

---


