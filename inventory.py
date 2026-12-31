"""VegaClient Inventory: export selected local Steam apps without machine paths."""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
from tempfile import TemporaryDirectory
from datetime import datetime, timezone
from pathlib import Path

APP = re.compile(r"[1-9][0-9]{0,9}")
NAME = re.compile(r"appmanifest_([1-9][0-9]{0,9})\.acf", re.I)
STATION = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,39}")
TOKEN = re.compile(r'\s+|//[^\r\n]*|[{}]|"(?:[^"\\]|\\.)*"')
MAX_BYTES = 2 * 1024 * 1024
MAX_FILES = 12_000


def keyvalues(text, section):
    """Parse one quoted KeyValues block with a known top-level key."""
    root = {}
    blocks = [root]
    key = None
    pos = 0
    while pos < len(text):
        match = TOKEN.match(text, pos)
        if not match:
            raise ValueError("invalid token")
        token = match[0]
        pos = match.end()
        if token.isspace() or token.startswith("//"):
            continue
        if token == "{":
            if key is None or len(blocks) > 40:
                raise ValueError("invalid block")
            child = {}
            blocks[-1][key] = child
            blocks.append(child)
            key = None
        elif token == "}":
            if key is not None or len(blocks) < 2:
                raise ValueError("unexpected closing brace")
            blocks.pop()
        else:
            value = re.sub(r'\\(["\\])', r'\1', token[1:-1])
            if key is None:
                key = value.casefold()
                if not key or key in blocks[-1]:
                    raise ValueError("empty or duplicate key")
            else:
                blocks[-1][key] = value
                key = None
    if key is not None or len(blocks) != 1 or list(root) != [section]:
        raise ValueError("incomplete " + section)
    state = root[section]
    if not isinstance(state, dict):
        raise ValueError("missing " + section)
    return state


def app_state(text):
    return keyvalues(text, "appstate")


def indexed_libraries(index):
    """Read libraryfolders.vdf without any registry lookup or drive enumeration."""
    data = keyvalues(bounded_read(index).decode("utf-8-sig"), "libraryfolders")
    roots = []
    for key, entry in data.items():
        if not re.fullmatch(r"[0-9]+", key):
            continue
        location = scalar(entry, "path") if isinstance(entry, dict) else entry
        if (not location or location.startswith(("//", "\\\\")) or
                any(ord(c) < 32 for c in location)):
            raise ValueError("expected a local library path")
        folder = Path(location)
        if not folder.is_absolute() or ".." in folder.parts or len(roots) >= 128:
            raise ValueError("invalid library location or too many indexed paths")
        roots.append(folder / "steamapps")
    if not roots:
        raise ValueError("no libraries found in index")
    return list(dict.fromkeys(roots))


def scalar(state, key):
    value = state.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError("missing scalar")
    return value


def public_channel(state):
    for section in ("userconfig", "mountedconfig"):
        config = state.get(section, {})
        if not isinstance(config, dict):
            return False
        key = config.get("betakey", "")
        if not isinstance(key, str) or key.strip().lower() not in ("", "public"):
            return False

    def nested_beta(block):
        return "betakey" in block or any(
            nested_beta(v) for v in block.values() if isinstance(v, dict)
        )

    for field, value in state.items():
        if field in ("userconfig", "mountedconfig"):
            value = {k: v for k, v in value.items() if k != "betakey"}
        if field == "betakey" or (isinstance(value, dict) and nested_beta(value)):
            return False
    return True


def steam_state(flags):
    # Port of the conservative flag interpretation in VegaClient GameInventoryWire.
    required, installed, validating = 2, 4, 131072
    downloading, applying = 1048576, 2097152 | 4194304
    activity = 256 | 512 | 1024 | 262144 | 524288 | 8388608
    if flags & ~(required | installed | validating | downloading | applying | activity):
        return "unknown"
    if flags & validating:
        return "update" if flags & required else "unknown"
    if flags & (required | downloading | applying):
        return "update"
    return "installed" if flags == installed else "unknown"


def regular_kind(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or (
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    ):
        raise ValueError("link")
    return info.st_mode


def evidence(library, folder):
    if (folder in (".", "..") or re.search(r'[\\/:*?"<>|\x00-\x1f]', folder)
            or folder.rstrip(" .") != folder):
        raise ValueError("invalid folder")
    common = library / "common"
    if not stat.S_ISDIR(regular_kind(common)):
        return False
    todo = [(common / folder, 0)]
    count = 0
    while todo:
        path, depth = todo.pop()
        if not stat.S_ISDIR(regular_kind(path)):
            return False
        for item in path.iterdir():
            count += 1
            if count > MAX_FILES:
                return False
            mode = regular_kind(item)
            if stat.S_ISDIR(mode) and depth < 5:
                todo.append((item, depth + 1))
            elif stat.S_ISREG(mode) and item.stat().st_size:
                if item.suffix.lower() == ".exe" or (os.name == "posix" and mode & 0o111):
                    if not re.search(r"setup|unins|redist|crashreport|installer", item.name, re.I):
                        return True
    return False


def bounded_read(path):
    if not stat.S_ISREG(regular_kind(path)):
        raise ValueError("expected file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("large manifest")
    return raw


def observe(path, app):
    try:
        raw = bounded_read(path)
        state = app_state(raw.decode("utf-8-sig"))
        if scalar(state, "appid") != app:
            return {"status": "unknown", "reason": "id_mismatch"}
        if not public_channel(state):
            return {"status": "unknown", "reason": "channel"}
        flags = scalar(state, "stateflags")
        if not re.fullmatch(r"[0-9]{1,20}", flags):
            raise ValueError("invalid flags")
        status = steam_state(int(flags))
        if status == "unknown":
            return {"status": status, "reason": "flags"}
        if not evidence(path.parent, scalar(state, "installdir")):
            return {"status": "unknown", "reason": "no_executable"}
        if bounded_read(path) != raw:
            return {"status": "unknown", "reason": "changed"}
        build = state.get("buildid")
        if not isinstance(build, str) or not re.fullmatch(r"[0-9]{1,20}", build):
            build = None
        return {"status": status, "build": build}
    except (ValueError, OSError):
        return {"status": "unknown", "reason": "unverified"}


def read_app_list(path):
    """Read an explicit list of expected games. Never silently fall back to scanning all."""
    ids = {}
    for line, raw in enumerate(bounded_read(path).decode("utf-8-sig").splitlines(), 1):
        token = raw.split("#", 1)[0].strip()
        if not token:
            continue
        if not APP.fullmatch(token):
            raise ValueError(f"invalid app ID on line {line}")
        ids[token] = None
    if not ids:
        raise ValueError("the app list has no IDs")
    return list(ids)


def scan(libraries, station, apps=()):
    if not STATION.fullmatch(station) or not libraries or any(not APP.fullmatch(a) for a in apps):
        raise ValueError("supply a station alias, steamapps folders and valid positive app IDs")
    found = {}
    unavailable = 0
    visited = set()
    for root in dict.fromkeys(map(Path, libraries)):
        try:
            if not stat.S_ISDIR(regular_kind(root)):
                raise ValueError("expected folder")
            info = root.stat()
            identity = (info.st_dev, info.st_ino) if info.st_ino else root.resolve()
            if identity in visited:
                continue
            paths = list(root.iterdir())
            visited.add(identity)
        except (ValueError, OSError):
            unavailable += 1
            continue
        for path in paths:
            match = NAME.fullmatch(path.name)
            if match:
                found.setdefault(match[1], []).append(path)
    games = {}
    for app in sorted(set(apps) if apps else found.keys(), key=int):
        paths = found.get(app, [])
        if len(paths) > 1:
            row = {"status": "unknown", "reason": "duplicate"}
        elif paths:
            row = observe(paths[0], app)
        elif unavailable:
            row = {"status": "unknown", "reason": "library_unavailable"}
        else:
            row = {"status": "missing"}
        games[app] = row
    return {"schema": "vega.inventory/1", "station": station,
            "observedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "unavailableLibraries": unavailable, "games": games}


def demo():
    base = Path(sys.executable if getattr(sys, "frozen", False) else __file__).parent
    with TemporaryDirectory() as tmp:
        library = Path(tmp) / "steamapps"
        game = library / "common" / "Example Game"
        game.mkdir(parents=True)
        # A text marker for the filename check, never executed.
        (game / "sample.exe").write_text("test fixture", encoding="ascii")
        manifest = "appmanifest_101.acf"
        (library / manifest).write_bytes((base / "examples" / manifest).read_bytes())
        return scan([library], "desk-a", ["101", "202"])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("libraries", type=Path, nargs="*", help="explicit steamapps folders")
    cli.add_argument("--library-file", type=Path, help="trusted local libraryfolders.vdf")
    cli.add_argument("--app-list", type=Path, help="UTF-8 file of expected IDs, one per line")
    cli.add_argument("--demo", action="store_true", help="use only the bundled example")
    cli.add_argument("--station", help="a non-personal station alias")
    cli.add_argument("--app", action="append", default=[], help="Steam app ID, repeatable")
    cli.add_argument("-o", "--output", type=Path, help="write a new UTF-8 JSON file")
    args = cli.parse_args()
    try:
        if args.demo:
            if args.libraries or args.library_file or args.station or args.app or args.app_list:
                cli.error("demo cannot be combined with scan settings")
            result = demo()
        else:
            if not args.station:
                cli.error("--station is required for a real scan")
            if args.app_list:
                args.app.extend(read_app_list(args.app_list))
            if args.library_file:
                args.libraries.extend(indexed_libraries(args.library_file))
            result = scan(args.libraries, args.station, args.app)
        text = json.dumps(result, indent=2)
        if args.output:
            with args.output.open("x", encoding="utf-8") as file:
                file.write(text + "\n")
        else:
            print(text)
        bad = result["unavailableLibraries"] or any(
            x["status"] == "unknown" for x in result["games"].values()
        )
        return 1 if bad else 0
    except (ValueError, OSError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
