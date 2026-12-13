"""HTML report of one user's recordings (sessions and free flights), for a local browser.

    python -m opstate.report ../recordings/<user> [--open] [--no-clips]

Writes <user folder>/report/index.html with data/ (one script per recording) and clips/ (face
preview clips with the mesh drawn on). The page needs no network. It shows a face: it stays local.
Running it again rebuilds the page and the data and keeps the clips that are still up to date.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

from opstate.report.collect import collect
from opstate.report.page import write_report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m opstate.report", description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path, help="the user's folder in recordings/")
    parser.add_argument("--open", action="store_true", help="open the page in the default browser")
    parser.add_argument("--no-clips", action="store_true", help="do not read the videos; keep the clips that exist")
    parser.add_argument("--jpeg-clips", action="store_true",
                        help="write the clips as JPEG frames (the fallback) for a test")
    args = parser.parse_args(argv)
    if not args.folder.is_dir():
        print(f"not a folder: {args.folder}", file=sys.stderr)
        return 2
    started = time.time()
    user = collect(args.folder)
    index = write_report(user, args.folder.resolve() / "report", clips=not args.no_clips, jpeg=args.jpeg_clips)
    print(f"{len(user['recordings'])} recording(s) -> {index}  ({time.time() - started:.0f} s)")
    if args.open:
        subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", str(index)], check=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
