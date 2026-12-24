PDF Master Suite now lists ebooks as well as PDFs.

## What is new

- **Ebooks as well as PDFs.** The app now finds EPUB, Kindle, FictionBook, DjVu, comic and other ebook files. Searching, finding duplicates, saving the list and cleaning up file names work for all of them. See [all supported formats](https://github.com/iamkeremaydin/pdf_inventory/blob/v2.0.0/docs/USER_GUIDE.md#supported-formats).
- **A Format column and a format list.** See what kind of file each book is, or show one kind at a time.
- **More checks.** CBZ comics show their number of pages, and damaged EPUB, CBZ and FB2.ZIP files are marked.
- **Faster scans.** In a test with 1,000 generated PDFs, a scan took about 11 seconds instead of 16. Your results may differ.

## Download

There is nothing to install.

| Your computer | File |
| --- | --- |
| Windows | `PDF-Master-Suite-windows-x64.exe` |
| Mac with an Apple chip (M1 or later) | `PDF-Master-Suite-macos-arm64.zip` |
| Mac with an Intel chip | `PDF-Master-Suite-macos-x86_64.zip` |
| Linux (x86-64) | `PDF-Master-Suite-linux-x86_64.tar.gz` |

## If you already use 1.0.1

- Close the app and put the new version in the same folder, in place of the old one. Keep the `pdf_inventory_data` folder that is next to it.
- Your settings and undo reports still work.
- If you want to go back to 1.0.1 later, first undo any ebook name cleanups in 2.0.0. The old version can only undo PDF renames.

## Opening the app for the first time

The downloads are not code-signed: they carry no paid certificate that tells your computer who made them. Windows and macOS therefore show a warning the first time.

- **Windows:** when you see "Windows protected your PC", click **More info**, then **Run anyway**.
- **macOS:** unzip the download, move the app to a folder where it can stay and open it once. After the warning, go to **System Settings → Privacy & Security**, scroll down and click **Open Anyway**.
- **Linux:** extract the archive and run `./pdf-master-suite`.

Something not working? See [If the app does not open](https://github.com/iamkeremaydin/pdf_inventory/blob/v2.0.0/docs/USER_GUIDE.md#if-the-app-does-not-open).

## Known limits

- Most ebook formats have no page count and only a basic check for damage, or none.
- Only exact copies count as duplicates. The same book as PDF and EPUB does not. The app shows duplicates but does not remove them.
- Name cleanup removes only two tags, and only at the end of a name: `(Z-Library)` and `(z-library.sk, 1lib.sk, z-lib.sk)`.

**Not tested yet:** using this version by hand on macOS or Linux (automatic tests only), scanning network drives, and large real libraries (the speed tests used generated files).

## Earlier versions

- **MVP 1.0.1:** added the download for Intel Macs. Every download is started once automatically before it is published.
- **MVP 1.0.0:** first public release, for PDF files only.
