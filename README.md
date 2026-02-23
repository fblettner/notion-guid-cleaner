# notion-guid-cleaner

> Remove Notion GUID suffixes from exported filenames — safely and instantly.

When you export a Notion database, every file gets a 32-character hex ID appended to its name:

```
My Meeting Notes 1a2b3c4d5e6f7890abcdef1234567890.md
Project Tasks abc123def456abc123def456abc123de.csv
```

**notion-guid-cleaner** strips those IDs and restores clean filenames:

```
My Meeting Notes.md
Project Tasks.csv
```

---

## Features

- 🔍 **Dry-run by default** — preview every change before it happens, nothing is modified until you say so
- 🔁 **Recursive mode** — clean an entire export tree in one command
- ⚠️ **Conflict detection** — skips renames that would overwrite an existing file
- 🎨 **Coloured output** — clear, at-a-glance feedback in any modern terminal
- 📦 **Zero dependencies** — pure Python standard library, works anywhere Python 3.8+ runs
- 🧪 **Tested** — full unit test suite included

---

## Installation

### From PyPI *(once published)*

```bash
pip install notion-guid-cleaner
```

### From source (development)

```bash
git clone https://github.com/YOUR_USERNAME/notion-guid-cleaner.git
cd notion-guid-cleaner
pip install -e .
```

### One-off usage without installing

```bash
python -m notion_guid_cleaner.cli ./my-export --run
```

### One-off usage without installing for GUI interface

```bash
python -m notion_guid_cleaner.cli
```

---

## Usage

```
notion-guid-cleaner [DIRECTORY] [OPTIONS]
```

| Argument / Flag | Description |
|---|---|
| `DIRECTORY` | Directory to process (default: current directory `.`) |
| `-r`, `--recursive` | Also process files in subdirectories |
| `--run` | **Apply** renames (omit for a safe dry-run preview) |
| `-v`, `--verbose` | Show files that were not changed |
| `--version` | Print version and exit |
| `-h`, `--help` | Show help message and exit |

### Examples

```bash
# Preview what would change in the current directory
notion-guid-cleaner

# Preview changes in a specific export folder
notion-guid-cleaner ./notion-export

# Preview changes, including all subdirectories
notion-guid-cleaner ./notion-export -r

# Apply renames (current directory)
notion-guid-cleaner --run

# Apply renames recursively in a specific folder
notion-guid-cleaner ./notion-export -r --run

# Apply renames and also show unchanged files
notion-guid-cleaner ./notion-export --run -v
```

### Sample output

**Dry-run (default):**
```
notion-guid-cleaner  1.0.0
  Directory : /Users/you/notion-export
  Recursive : yes
  Mode      : DRY-RUN — no files will be changed

  ~  My Meeting Notes 1a2b3c4d5e6f7890abcdef1234567890.md
     →  My Meeting Notes.md
  ~  subdir/Project Tasks abc123def456abc123def456abc123de.csv
     →  Project Tasks.csv

  2 file(s) would be renamed.
  Run with --run to apply changes.
```

**Live run:**
```
notion-guid-cleaner  1.0.0
  Directory : /Users/you/notion-export
  Recursive : yes
  Mode      : LIVE

  ✓  My Meeting Notes 1a2b3c4d5e6f7890abcdef1234567890.md  →  My Meeting Notes.md
  ✓  subdir/Project Tasks abc123def456abc123def456abc123de.csv  →  Project Tasks.csv

  Renamed : 2
```

---

## How it works

Notion appends a **32-character lowercase hexadecimal GUID** (preceded by a space) to every filename when exporting a database. The pattern matched is:

```
<one or more spaces><32 hex chars><optional extension>
```

For example, the stem `My Page 1a2b3c4d5e6f7890abcdef1234567890` becomes `My Page`.

Files without a matching GUID are left completely untouched.

---

## Running Tests

```bash
pip install pytest
pytest
```

---

## Contributing

Contributions are welcome! Please open an issue first to discuss what you'd like to change.

1. Fork the repo
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m "feat: add my feature"`
4. Push and open a Pull Request

---

## License

MIT — see [LICENSE](LICENSE) for details.
