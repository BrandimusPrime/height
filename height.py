#!/usr/bin/env python3
"""Bitcoin block height, and a Nostr note draft when the height moves.

BIP-360 (Pay-to-Merkle-Root) is still a draft. The specification names no
activation height, so this tool never reports one. It does not publish.
A private key in the environment is ignored.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

TIP_URL = "https://mempool.space/api/blocks/tip/height"
BIP360 = (
    "BIP-360, Pay-to-Merkle-Root, is a draft and names no activation height."
)


def state_path() -> Path:
    root = os.environ.get("XDG_STATE_HOME")
    base = Path(root) if root else Path.home() / ".local" / "state"
    return base / "height" / "tip"


def fetch_height(url: str = TIP_URL, timeout: float = 20) -> int:
    req = urllib.request.Request(url, headers={"user-agent": "height/1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode().strip()
    height = int(raw)
    if height < 0:
        raise ValueError(f"height out of range: {height}")
    return height


def draft_note(height: int) -> str:
    return f"Bitcoin is at block {height}. {BIP360}"


def read_previous(path: Path) -> int | None:
    try:
        return int(path.read_text().strip())
    except (OSError, ValueError):
        return None


def write_previous(path: Path, height: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{height}\n")


def report(height: int, previous: int | None, moved: bool) -> dict:
    note = draft_note(height) if moved else ""
    return {
        "height": height,
        "previous": previous,
        "moved": moved,
        "bip360": "draft",
        "activation_height": None,
        "note": note,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--json",
        action="store_true",
        help="print one JSON object",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="do not record the height, so the next run still sees a move",
    )
    parser.add_argument(
        "--height",
        type=int,
        help="use this height instead of the live tip (for a sample or a test)",
    )
    args = parser.parse_args(argv)

    height = args.height if args.height is not None else fetch_height()
    path = state_path()
    previous = read_previous(path)
    moved = previous != height
    if moved and not args.dry_run:
        write_previous(path, height)
    payload = report(height, previous, moved)

    if args.json:
        json.dump(payload, sys.stdout)
        sys.stdout.write("\n")
    else:
        print(f"height: {payload['height']}")
        if previous is None:
            print("previous: none")
        else:
            print(f"previous: {previous}")
        print(f"moved: {'yes' if moved else 'no'}")
        print("bip360: draft")
        print("activation_height: none")
        if payload["note"]:
            print()
            print(payload["note"])
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001 — one-line failure for a small CLI
        print(f"height: {exc}", file=sys.stderr)
        raise SystemExit(1)
