## ⚠️ Python Version Compatibility & Troubleshooting

This tool relies on `pymupdf` and `pymupdf4llm`, which have strict Python version requirements. **Python 3.12 or 3.13 is strongly recommended.**

### Known Version Issues

* **Brand-New Releases (e.g., Python 3.15+):** Pre-compiled wheels and compatible versions of `pymupdf4llm` may not be available yet. `pip` can silently fall back to an empty placeholder package (`pymupdf4llm 2.0`, ~900 bytes), causing the script to report `Missing dependencies` even after a "successful" install.
* **Older Releases (e.g., Python 3.10.0):** Early point releases and outdated `pip` versions often fail to resolve current `pymupdf4llm` dependencies properly.

---

### How to Fix Version & Installation Issues

#### 1. Install a Supported Python Version (3.12 or 3.13)
If you are on Python 3.10 or 3.15+, install **Python 3.13** alongside your existing version:
* **Using the Python Install Manager (Windows):**
  ```bash
  py install 3.13
