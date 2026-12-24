# PDF Master Suite — User guide

PDF Master Suite — Inventory lists the PDFs and ebooks in a folder in one table, finds duplicates and cleans up file names. This guide explains each part of the app. To download it, see the [README](../README.md).

> **This guide describes the next release.** Ebook support is coming in the next release. The current download, MVP 1.0.1, lists PDF files only, so it has no **Format** column and no format list, and it cleans the names of PDFs only.

## First steps

1. Open the app. If your computer shows a warning, see [If the app does not open](#if-the-app-does-not-open).
2. Choose a folder with **Browse…**. The app starts with the folder it is in.
3. Press **Start scan**. The app looks through that folder and the folders inside it, and lists the books it finds.
4. Look through the table. Search it, sort it by clicking a column title, or turn on **Duplicates only**.
5. If you want, press **Clean names…** to tidy up file names, or **Export CSV** to save the list for a spreadsheet program.

A scan only reads your books. The app never deletes a book or changes what is inside it. It renames files only after you have seen a preview and pressed **Rename N files**, and you can [undo that](#cleaning-book-filenames).

## If the app does not open

The app is open source, and GitHub builds the downloads automatically from this repository. They are not code-signed, which means they carry no paid certificate that tells your computer who made them. Windows and macOS therefore show a warning the first time. Go past it only if you downloaded the app from this project's page.

- **Windows:** when you see "Windows protected your PC", click **More info**, then **Run anyway**.
- **macOS:**
  1. Unzip the download, move the app to any folder and open it once, so that macOS shows its warning.
  2. Open **System Settings → Privacy & Security**, scroll down and click **Open Anyway**. The button is there for about an hour after you tried to open the app.
  3. Confirm with **Open**. macOS may ask for your password.

  On versions before macOS 15, you can also right-click the app and choose **Open → Open**. If macOS still refuses, run `xattr -d com.apple.quarantine "PDF Master Suite.app"` in Terminal, from the folder that holds the app.
- **Linux:** extract the archive and run `./pdf-master-suite`. If it is not allowed to run, run `chmod +x pdf-master-suite` first.

You can also [run the app from source](CONTRIBUTING.md#run-from-source) with Python.

## The window

- **Command bar** (top): the target folder and **Browse…**, the resource usage level (gauge icon), **Start scan** and the settings gear. The gear holds the **Language** and **CSV separator** choices, which are also under **Tools**.
- **View bar** (above the table): the search box, **Duplicates only** and the format list decide which rows are visible; **Clean names…**, the undo button and **Export CSV** next to them work on exactly those rows.
- **Status bar** (bottom): scan progress and results, **Skipped folders** when a scan skipped any, and the number of rows shown.

Hover over a button to see what it does and its keyboard shortcut.

## Scanning a folder

The app always starts with the folder that contains `pdf_inventory.py` as the target, so you can copy it into a book library and start it there. To scan somewhere else, choose a folder with **Browse…** (or **File → Select folder…**); that choice lasts until the app closes. Press **Start scan** to scan the folder and every subfolder.

### Supported formats

MVP 1.0.1 lists PDF files only. All other formats in this table are coming in the next release.

| Format | Extensions | Pages column | Checked for damage |
| --- | --- | --- | --- |
| PDF | `.pdf` | Page count (needs `pypdf`) | Yes, also reports encrypted files |
| Comic archive (ZIP) | `.cbz` | Number of images | Yes: must be a valid ZIP archive |
| EPUB, zipped FictionBook | `.epub`, `.fb2.zip` | Blank | Yes: must be a valid ZIP archive |
| Kindle | `.mobi`, `.azw`, `.azw3`, `.kfx` | Blank | No |
| Other books | `.fb2`, `.djvu`, `.djv`, `.chm`, `.lit`, `.lrf` | Blank | No |
| Other comic archives | `.cbr`, `.cb7`, `.cbt` | Blank | No |

Upper and lower case do not matter. Text and office files (`.txt`, `.doc`, `.docx`, `.rtf`, `.html`), `.pdb` and plain `.zip` files are not listed, because most of them are not books.

The **Format** column shows each file's format, and the format list next to **Duplicates only** shows one format at a time. The list holds the formats found in the current scan, and a new scan starts with all of them again. A blank Pages cell means the format has no page count in the app; it is not a problem.

### Results

- **Duplicates** are found by size, then a quick partial hash, then a full SHA-256 comparison. This works the same way for every format. Copies of the same file share a group number ("Yes · group 2"), so sorting by the Duplicate column puts each file next to its copies. The status line shows how much space removing the extra copies would free. Hard links count as one file.
- **Problem** explains why a row is marked Corrupted, Encrypted or Unreadable. PDFs are checked with the PDF library. EPUB, CBZ and FB2.ZIP files are marked Corrupted when they are not valid ZIP archives; the check reads the archive's list of contents, so damage inside a single page or chapter is not found. Files in the other formats are reported only when they cannot be read. A file that takes longer than two minutes to inspect is reported as unreadable instead of stalling the scan.
- **Skipped folders.** Folder links and junctions are not followed, so nothing is listed twice. System folders such as `C:\Windows`, `$RECYCLE.BIN` and folders without access are skipped too. A library folder that merely has a system-like name, such as `Books\Windows`, is still scanned. After a scan, **Skipped folders (N)** in the status bar lists what was skipped and why.

**Tools → Resource usage** (or the list with the gauge icon next to **Start scan**) sets how hard a scan works the computer. The thread counts shown in the menu are worked out from this PC's processor count:

| Level | Scan threads | Notes |
| --- | --- | --- |
| Low | 1–2 | Smallest reads and below-normal process priority (Windows), so other programs stay responsive |
| Medium (default) | half the processors, 2–6 | Balances scan speed with keeping the PC usable |
| High | one per processor, 4–16 | Largest reads; fastest on big libraries and network drives |

You can pick the level before a scan or change it while a scan is running. A change during a scan applies to the files that are still waiting; files already being read finish at the old speed. The status bar confirms the change next to the progress for a few seconds, for example "Speed increased to High (8 threads), applied to the remaining files". The app always starts on Medium; the choice is not saved.

**Export CSV** (or **File → Export visible rows**) saves the current rows to CSV, including the format, the problem text and the exact size in bytes. Export becomes available when a scan finishes.

## Cleaning book filenames

**Clean names…** in the view bar (or **Tools → Clean book filenames…**) removes these exact tags from the end of book names, in every [supported format](#supported-formats):

- `(Z-Library)`
- `(z-library.sk, 1lib.sk, z-lib.sk)`

It works on the rows currently visible in the table, so you can narrow the set with the search box or the format list first. A preview lists every planned rename. Names that would collide with an existing file, or with another cleaned name, are marked and skipped rather than overwritten. A tag followed by other text, such as `Book (Z-Library)_compressed.pdf`, is left alone. The full extension is kept, so `Book (Z-Library).fb2.zip` becomes `Book.fb2.zip`. Nothing changes until you press **Rename N files**.

Only names change; file contents are never opened for writing. Every run saves a report, and the undo button next to **Clean names…** (or **Tools → Undo a filename cleanup…**) restores the original names from any report, including reports from versions that handled only PDFs and reports made by the former `pdf_filename_cleaner.py` script.

## Files the app writes (portable)

The app is fully portable. Everything it writes goes into a `pdf_inventory_data` folder next to `pdf_inventory.py`, or next to the executable if it is packaged (next to the `.app` on macOS). Nothing is written to `%APPDATA%` or other per-user folders. Each copy of the program keeps its own data, and moving or copying the program folder takes the data with it.

- `settings.json`: language, CSV separator, last export folder and window position. A window position that is no longer on any screen is ignored.
- `rename_reports/`: one CSV report per filename cleanup or undo.
- `pdf_inventory.log`: warnings and errors, kept small by rotation.

Keep the program in a folder you can write to. If that folder is read-only, the app still scans and exports, but settings are not saved, and filename cleanup refuses to rename anything because it cannot save the undo report.

Versions before portable mode wrote to `%APPDATA%\PDFMasterSuite`. Reports saved there still work: in **Tools → Undo a filename cleanup…**, browse to that folder's `rename_reports`. You can delete the old folder once you no longer need those reports.

## Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| Ctrl+O | Select folder |
| Ctrl+R | Start or cancel a scan |
| Ctrl+E | Export visible rows |
| Ctrl+F | Focus the search box |
| Ctrl+A | Select all visible rows |
| Ctrl+Shift+C | Copy the selected file's full path |
| Esc | Clear the search |

Shortcuts also work with Caps Lock on.

## Author

PDF Master Suite is an open-source project coded by Kerem Aydın — [keremaydin.net](https://keremaydin.net). The credit line at the bottom of the window and **Help → About…** link to the same site.
