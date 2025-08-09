# Revision Vault (Tkinter GUI)

A lightweight desktop app to track coding interview problems you want to revisit. Store links, titles, platform, DS/Algo, difficulty, tags, notes, and keep simple spaced‑repetition stats (times seen, last seen). Data is saved locally in a single SQLite file (`rev_vault.db`).

## Features

- Add, update, delete problems with rich metadata
- Fast filtering by DS, Algo, Platform, Tag, and free‑text search (title/notes)
- Click a column header to sort ascending/descending
- Double‑click a row to open the problem link in your browser
- Export all problems to CSV
- “Quiz / Revise” to pick N random problems (respecting current filters) and mark them as seen
- Auto‑create and migrate the SQLite schema on first run

## Quick start

### Requirements

- Python 3.10+ (standard library only)
- Tkinter available in your Python build

> macOS note: Homebrew Python sometimes lacks Tk by default. See “Troubleshooting” below if you get `ModuleNotFoundError: No module named '_tkinter'`.

### Run

```bash
python3 rev_vault_gui.py
```

The app creates `rev_vault.db` next to the script if it doesn’t exist and builds the `problems` table automatically.

## Usage tips

- Add: Enter a Link (required) and any metadata, then press Add. Platform is auto‑inferred from the link but can be overridden.
- Select a row: Fields populate for quick edits.
- Update Selected: Saves changes to the selected row.
- Delete Selected: Removes the selected row after confirmation.
- Open Link: Opens the selected problem’s link in your default browser. You can also double‑click the row.
- Export CSV: Writes all rows in stable column order to a `.csv` you choose.
- Filters: DS, Algo, Platform, Tag (exact match for those fields; Tag matches comma‑separated values). “Search” matches Title and Notes.
- Sorting: Click any column header to sort; click again to toggle direction.
- Quiz / Revise: Choose how many problems to pick from the currently filtered set. “Mark Seen” increments `times_seen` and updates `last_seen` for the picked items.

## Data model

Single table `problems`:

- id (PK autoincrement)
- link (TEXT UNIQUE, required)
- title, platform, ds, algo, difficulty, tags, notes (TEXT)
- times_seen (INTEGER, default 0)
- last_seen (TEXT, ISO8601 UTC)
- date_added (TEXT, ISO8601 UTC)

Indexes: `(ds, algo)` and `(platform)` for fast filtering.

## CSV export format

Columns in order: `id, link, title, platform, ds, algo, difficulty, tags, notes, times_seen, last_seen, date_added`

## File layout

- `rev_vault_gui.py` — Tkinter GUI + SQLite schema/queries
- `rev_vault.db` — SQLite database (created at runtime)

## Troubleshooting

- Tkinter not found on macOS (Homebrew Python):

  - Prefer a Tk‑enabled pair that matches your Python version. For example:
    - If available: `brew install python-tk@<version>`
    - Or install a supported pair such as `python@3.12` and `python-tk@3.12`, then run with `python3.12 rev_vault_gui.py`.
  - Alternative: Install the official Python from python.org (macOS installer bundles Tk). Then run with the installed interpreter, e.g. `/Library/Frameworks/Python.framework/Versions/3.x/bin/python3 rev_vault_gui.py`.
  - Conda option: `conda create -n rv python=3.12 && conda activate rv && conda install tk && python rev_vault_gui.py`.
  - Quick check: `python3 -c 'import tkinter; print("OK")'` should print OK.

- “Add failed … UNIQUE constraint failed: problems.link”: The link already exists. Select it and use Update instead, or change the link.

- “database is locked”: Close other processes using the DB or wait a moment and try again (SQLite allows one writer at a time).

## Privacy and portability

- Everything is local. To back up or move your data, copy `rev_vault.db`.

## Contributing

Issues and pull requests are welcome. If you propose schema changes, consider forward‑compatible migrations and CSV import/export.

## Author

Created by [Akhil Dhiman](https://akhildhiman7.github.io).

## License

Add a LICENSE file to your repository (e.g., MIT). Update this section accordingly.
