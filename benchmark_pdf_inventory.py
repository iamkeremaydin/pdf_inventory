#!/usr/bin/env python3
"""Developer benchmark for pdf_inventory.py. The app never imports this file.

Generates a repeatable mixed-format library in a temporary folder, scans it through the real
(hidden) application window and prints the results as a table:

    python benchmark_pdf_inventory.py
    python benchmark_pdf_inventory.py --app before=old.py --app after=pdf_inventory.py

Versions take turns on the same library and every run is a new process. All files are read once
before the first run, so the results show the app's own speed, not the disk's. A fingerprint of the finished table shows whether all versions
reported the same results.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import io
import json
import os
import platform
import random
import statistics
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path
from typing import Any

MARKER_NAME = "benchmark_library.json"
# Share of each extension in the mixed library, in percent.
FORMAT_SHARES = {
    ".pdf": 40, ".epub": 25, ".mobi": 6, ".azw3": 6, ".cbz": 4, ".fb2": 3, ".fb2.zip": 3, ".djvu": 3, ".azw": 2,
    ".kfx": 2, ".cbr": 2, ".chm": 1, ".djv": 0.75, ".lit": 0.75, ".cb7": 0.5, ".cbt": 0.5, ".lrf": 0.5,
}
ZIP_EXTENSIONS = {".epub", ".cbz", ".fb2.zip"}
METRICS = (
    ("scan", "Total scan time", "s", 2),
    ("cpu", "CPU time of the scan", "s", 2),
    ("first_row", "Time to first row", "s", 2),
    ("peak_memory", "Peak memory", "MB", 0),
    ("freeze", "Longest window freeze", "ms", 0),
    ("first_search", "First search after a scan", "ms", 0),
    ("search", "Search keystroke", "ms", 1),
    ("sort", "Sort", "ms", 1),
)


# ---------- Library ----------
def make_pdf(rng: random.Random, pages: int, padding: int) -> bytes:
    """Build a small valid PDF whose page tree has 32 pages per branch, plus unused random bytes."""
    branches = [range(start, min(start + 32, pages)) for start in range(0, pages, 32)]
    first_branch, first_page = 4, 4 + len(branches)
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Count %d /Kids [%s] >>" % (
            pages, b" ".join(b"%d 0 R" % (first_branch + index) for index in range(len(branches)))),
        b"<< /Length %d >>\nstream\n%s\nendstream" % (padding, rng.randbytes(padding)),
    ]
    for branch in branches:
        kids = b" ".join(b"%d 0 R" % (first_page + page) for page in branch)
        objects.append(b"<< /Type /Pages /Parent 2 0 R /Count %d /Kids [%s] >>" % (len(branch), kids))
    for index, branch in enumerate(branches):
        objects += [b"<< /Type /Page /Parent %d 0 R /MediaBox [0 0 595 842] >>" % (first_branch + index)] * len(branch)
    parts, offsets, position = [b"%PDF-1.4\n"], [], 9
    for number, body in enumerate(objects, start=1):
        offsets.append(position)
        parts.append(b"%d 0 obj\n%s\nendobj\n" % (number, body))
        position += len(parts[-1])
    parts.append(b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1))
    parts += [b"%010d 00000 n \n" % offset for offset in offsets]
    parts.append(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, position))
    return b"".join(parts)


def make_zip(rng: random.Random, extension: str, size: int) -> bytes:
    """Build a stored ZIP with about as many entries as a real book or comic of that format."""
    if extension == ".cbz":
        names = [f"pages/{index:03}.jpg" for index in range(rng.randint(20, 220))] + ["ComicInfo.xml"]
    elif extension == ".epub":
        names = ["mimetype", "META-INF/container.xml", "OEBPS/content.opf"]
        names += [f"OEBPS/text/chapter{index:03}.xhtml" for index in range(rng.randint(10, 110))]
    else:
        names = ["book.fb2"]
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name in names:
            archive.writestr(zipfile.ZipInfo(name), rng.randbytes(max(1, size // len(names))))
    return buffer.getvalue()


def make_book(rng: random.Random, extension: str) -> bytes:
    size = min(int(rng.lognormvariate(10.3, 1.0)), 2_000_000)  # Median 30 KB, a few up to 2 MB.
    if extension == ".pdf":
        return make_pdf(rng, max(1, min(int(rng.lognormvariate(4.3, 1.0)), 900)), size)
    if extension in ZIP_EXTENSIONS:
        return make_zip(rng, extension, size)
    return rng.randbytes(size)


def generate_library(root: Path, files: int, seed: int, mix: str) -> None:
    """Fill root with books: 5 % exact copies, 3 % same-size different files, 1 % damaged files."""
    rng = random.Random(seed)
    shares = {extension: share for extension, share in FORMAT_SHARES.items()
              if mix == "all" or (extension == ".pdf") == (mix == "pdf")}
    extensions = rng.choices(list(shares), weights=list(shares.values()), k=files)
    folders = [root / f"shelf {index // 20:02}" / f"author {index:03}" for index in range(max(1, files // 25))]
    for folder in folders:
        folder.mkdir(parents=True)
    samples: dict[str, bytes] = {}
    for index, extension in enumerate(extensions):
        kind = rng.random()
        earlier = samples.get(extension)
        if earlier is not None and kind < 0.05:
            content = earlier
        elif earlier is not None and kind < 0.08:
            # Same length, one changed byte in the middle: large files even share the partial hash.
            middle = len(earlier) // 2
            content = earlier[:middle] + bytes([earlier[middle] ^ 0xFF]) + earlier[middle + 1:]
        elif kind < 0.09:
            content = rng.randbytes(5_000)
        else:
            content = make_book(rng, extension)
            if rng.random() < 0.3 or earlier is None:
                samples[extension] = content
        tag = " (Z-Library)" if rng.random() < 0.2 else ""
        (rng.choice(folders) / f"Book {index:05} volume {rng.randint(1, 9)}{tag}{extension}").write_bytes(content)


def prepare_library(root: Path, options: dict[str, Any]) -> None:
    """Generate a library in an empty folder, or reuse one that this script made with the same options."""
    marker = root / MARKER_NAME
    if marker.is_file():
        if json.loads(marker.read_text(encoding="utf-8")) != options:
            raise SystemExit(f"{root} was generated with other options; choose another folder.")
        return
    if root.exists() and any(root.iterdir()):
        raise SystemExit(f"{root} is not empty and was not made by this benchmark; choose another folder.")
    root.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    generate_library(root, **options)
    marker.write_text(json.dumps(options), encoding="utf-8")
    print(f"Generated {options['files']} files in {time.perf_counter() - started:.0f} s", file=sys.stderr)


# ---------- One measured run, in its own process ----------
def peak_memory_bytes() -> int:
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
                (name, ctypes.c_size_t) for name in (
                    "PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage",
                    "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.GetCurrentProcess.restype = wintypes.HANDLE
        kernel32.K32GetProcessMemoryInfo.argtypes = (wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD)
        counters = Counters(cb=ctypes.sizeof(Counters))
        if not kernel32.K32GetProcessMemoryInfo(kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
            raise ctypes.WinError(ctypes.get_last_error())
        return counters.PeakWorkingSetSize
    import resource

    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return peak if sys.platform == "darwin" else peak * 1024


def run_at_full_speed() -> None:
    """Ask Windows not to slow this process down for having no visible window, as the real app has one."""
    if sys.platform != "win32":
        return
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    kernel32.SetProcessInformation.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD)
    # PROCESS_POWER_THROTTLING_STATE: version 1, control EXECUTION_SPEED, state off.
    state = (wintypes.ULONG * 3)(1, 1, 0)
    if not kernel32.SetProcessInformation(kernel32.GetCurrentProcess(), 4, state, ctypes.sizeof(state)):
        print(f"Power throttling stays on (error {ctypes.get_last_error()})", file=sys.stderr)


def load_app(path: str) -> Any:
    spec = importlib.util.spec_from_file_location("benchmarked_app", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def measure(app_path: str, library: str, level: str) -> dict[str, Any]:
    run_at_full_speed()
    inv = load_app(app_path)
    result: dict[str, Any] = {}
    with tempfile.TemporaryDirectory() as data_dir:
        inv.app_data_dir = lambda: Path(data_dir)  # Never touch the real settings.
        root = inv.tk.Tk()
        root.withdraw()
        app = inv.PDFInventoryApp(root)
        app.current_lang = "en"
        app._update_language()
        app.target_directory = library
        app.resource_governor.set_level(level)

        last_beat = 0.0

        def heartbeat() -> None:
            # Runs between window events, so the longest gap is how long clicks would have waited.
            nonlocal last_beat
            now = time.perf_counter()
            result["freeze"] = max(result.get("freeze", 0.0), (now - last_beat - 0.01) * 1000)
            last_beat = now
            if "first_row" not in result and app._visible_paths:
                result["first_row"] = now - started
            if app.is_scanning:
                root.after(10, heartbeat)
            else:
                result["scan"] = now - started
                result["cpu"] = time.process_time() - started_cpu
                root.quit()

        def begin() -> None:
            nonlocal last_beat, started, started_cpu
            started_cpu = time.process_time()
            started = last_beat = time.perf_counter()
            app._start_scan()
            root.after(10, heartbeat)

        started = started_cpu = 0.0
        root.after(300, begin)
        root.mainloop()
        result["peak_memory"] = peak_memory_bytes() / 1024 / 1024

        def timed(action: Any, *args: Any) -> float:
            before = time.perf_counter()
            action(*args)
            root.update_idletasks()
            return (time.perf_counter() - before) * 1000

        def search(text: str) -> float:
            app.search_var.set(text)
            return timed(app._apply_search)

        result["first_search"] = search("v")
        result["search"] = statistics.median(search(text) for text in ("vo", "volume 3", "book 01", "z-lib", "epub", ""))
        result["sort"] = statistics.median(timed(app._sort_by, column) for column in ("size", "date", "name", "name"))

        rows = sorted(tuple(app.tree.set(iid, column) for column in ("path", "size", "pages", "duplicate", "problem"))
                      for iid in app.tree.get_children())
        result["rows"] = len(rows)
        result["fingerprint"] = hashlib.sha256(repr(rows).encode("utf-8", "replace")).hexdigest()[:12]
        root.destroy()
    return result


# ---------- Report ----------
def run_child(app_path: str, library: Path, level: str) -> dict[str, Any]:
    output = subprocess.run([sys.executable, __file__, "--measure", app_path, str(library), level],
                            check=True, stdout=subprocess.PIPE).stdout
    return json.loads(output)


def report(runs: dict[str, list[dict[str, Any]]]) -> str:
    lines = ["| Measure: median (fastest to slowest) | " + " | ".join(runs) + " |", "| --- |" + " ---: |" * len(runs)]
    for key, title, unit, digits in METRICS:
        cells = []
        for results in runs.values():
            values = [result[key] for result in results]
            cells.append(f"{statistics.median(values):.{digits}f} {unit} ({min(values):.{digits}f} to {max(values):.{digits}f})")
        lines.append(f"| {title} | " + " | ".join(cells) + " |")
    for title, key in (("Rows", "rows"), ("Result fingerprint", "fingerprint")):
        cells = [", ".join(sorted({str(result[key]) for result in results})) for results in runs.values()]
        lines.append(f"| {title} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main() -> None:
    if sys.argv[1:2] == ["--measure"]:
        print(json.dumps(measure(*sys.argv[2:5])))
        sys.stdout.flush()
        os._exit(0)  # Leftover worker threads must not delay the next run.

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--app", action="append", metavar="LABEL=PATH",
                        help="version to measure; repeat to compare versions (default: pdf_inventory.py)")
    parser.add_argument("--files", type=int, default=10_000)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--level", choices=("low", "medium", "high"), default="medium")
    parser.add_argument("--mix", choices=("all", "pdf", "no-pdf"), default="all", help="formats in the library")
    parser.add_argument("--library", type=Path, help="generate here and keep it, or reuse it (default: temporary)")
    args = parser.parse_args()

    default_app = Path(__file__).resolve().with_name("pdf_inventory.py")
    apps = dict(entry.split("=", 1) for entry in args.app or [f"current={default_app}"])
    options = {"files": args.files, "seed": args.seed, "mix": args.mix}
    with tempfile.TemporaryDirectory(prefix="pdf_inventory_benchmark_") as temporary:
        library = args.library or Path(temporary) / "library"
        prepare_library(library, options)
        for path in library.rglob("*.*"):  # Fill the file cache, so the first run is not slower.
            if path.is_file():
                path.read_bytes()
        runs: dict[str, list[dict[str, Any]]] = {label: [] for label in apps}
        for _ in range(args.runs):
            for label, path in apps.items():
                runs[label].append(run_child(path, library, args.level))
    pypdf = importlib.util.find_spec("pypdf") is not None
    print(f"{args.files} files ({args.mix}), {args.runs} runs, level {args.level}, {os.cpu_count()} logical processors, "
          f"Python {platform.python_version()}, {'with' if pypdf else 'without'} pypdf, {platform.platform()}\n")
    print(report(runs))


if __name__ == "__main__":
    main()
