# PDF Master Suite — Inventory

A free app for Windows, macOS and Linux that lists all the PDFs and ebooks in your folders in one table, so you can find duplicates and tidy up file names.

> **Ebook support is coming in the next release.** The current download, MVP 1.0.1, lists PDF files only. The next release adds EPUB, Kindle, comic and [other ebook files](docs/USER_GUIDE.md#supported-formats).

## What you can do

- **See all your books in one table**, with size, date, folder and, for PDFs, the number of pages. You can search and sort it.
- **Find duplicates.** Exact copies get the same group number, even if their names differ.
- **Clean up file names.** Remove tags such as `(Z-Library)` that download sites add. You see a preview first and can undo it later.
- **Spot problem PDFs**, such as damaged or password-protected ones.
- **Save the list** as a CSV file, which you can open in a spreadsheet program.

The app is available in English and Turkish.

## Download and start

1. **Download the app** for [Windows](https://github.com/iamkeremaydin/pdf_inventory/releases/latest/download/PDF-Master-Suite-windows-x64.exe), for a Mac with an [Apple chip (M1 or later)](https://github.com/iamkeremaydin/pdf_inventory/releases/latest/download/PDF-Master-Suite-macos-arm64.zip) or an [Intel chip](https://github.com/iamkeremaydin/pdf_inventory/releases/latest/download/PDF-Master-Suite-macos-x86_64.zip), or for [Linux (x86-64)](https://github.com/iamkeremaydin/pdf_inventory/releases/latest/download/PDF-Master-Suite-linux-x86_64.tar.gz). There is nothing to install.
2. **Move it to a folder where it can stay.** The app keeps its settings and undo reports next to itself. On macOS and Linux, unpack the download first.
3. **Open it.** The downloads are **not code-signed**: they carry no paid certificate that tells your computer who made them. Windows and macOS therefore show a warning the first time.
   - **Windows:** when you see "Windows protected your PC", click **More info**, then **Run anyway**.
   - **macOS:** after the warning, go to **System Settings → Privacy & Security**, scroll down and click **Open Anyway**.
   - **Linux:** there is no warning to pass. Run `./pdf-master-suite`.
4. **Choose a folder** with **Browse…** and press **Start scan**.

Something not working? See [If the app does not open](docs/USER_GUIDE.md#if-the-app-does-not-open).

## Your files are safe

The app works offline. It never deletes a book or changes what is inside it. It renames files only after you have seen a preview and agreed, and it saves a report so you can undo the renames.

## Known limits

- MVP 1.0.1 lists PDF files only. Ebook support is coming in the next release.
- In the next release, most ebook formats will have no page count and only a basic check for damage, or none. The [format table](docs/USER_GUIDE.md#supported-formats) shows which.
- The app shows duplicates but does not remove them. You decide what to do with them.
- Only exact copies count as duplicates. Two editions of a book, or the same book as PDF and EPUB, do not.
- Name cleanup removes only two tags, and only at the end of a name: `(Z-Library)` and `(z-library.sk, 1lib.sk, z-lib.sk)`.
- The download for Intel Macs has only been checked by automatic tests, not by hand on an Intel Mac.

## More information

- [User guide](docs/USER_GUIDE.md)
- [Contributing](docs/CONTRIBUTING.md), including how to run the app from source
- [Quality cycle and backlog](docs/QUALITY_CYCLE.md)
- [MIT License](LICENSE) © Kerem Aydın — [keremaydin.net](https://keremaydin.net)
