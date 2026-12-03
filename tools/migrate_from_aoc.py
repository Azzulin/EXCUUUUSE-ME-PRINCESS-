#!/usr/bin/env python3
"""Brings a player's saves and settings from AoC Recomp 0.1.x into this build (0.3.9 and later, on the AgeOfCalamityRecomp base).

AoC Recomp 0.1.x kept everything next to its executable (aoc.exe / aoc): settings in aoc.ini, saves and the local
account in profile/, mods in mods/, the game data in romfs/. This build keeps the same profile/ layout next to
AoC-Recomp(.exe), but its settings file is settings.ini. The tool:

  - copies profile/ (saves, save backups, the local account, which names the save folders); a profile/ the new folder
    already has is kept aside as profile.before-migration-<time> first, never overwritten or deleted;
  - turns aoc.ini into settings.ini (the keys are the same; diagnostics asked for in issues #17/#23/#26, vk_recorder
    and crumb_draws, are left out: their crash is fixed and crumb_draws slows the GPU a lot); when settings.ini
    exists, only the keys it lacks are added;
  - copies mods/ when the new folder has none;
  - with --move-romfs, moves romfs/ files the new folder lacks (romfs.bin is 10.9 GB): a rename on the same disk,
    else it says to copy them by hand.

Nothing in the old folder is changed or deleted, except the romfs files --move-romfs moves. Both folders can be the
same (an old folder updated in place: only the settings step has work). Standard library only (runs on the Deck).

  python3 tools/migrate_from_aoc.py --from "<old folder>" [--to "<new game folder>"] [--move-romfs] [--dry-run]

--from: the old game folder (with aoc.exe or aoc), or the old package/repository (its dist/aoc-windows or
dist/aoc-deck is used). --to: the new game folder (with AoC-Recomp(.exe)), or an install/repository root
(its dist/windows or dist/steamdeck); default: this repository's game folder for this system.
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD_EXES = ("aoc.exe", "aoc")
# AgeOfCalamityRecomp(.exe): the name 0.3.9 used (the base's), in a folder not built again since
NEW_EXES = ("AoC-Recomp.exe", "AoC-Recomp", "AgeOfCalamityRecomp.exe", "AgeOfCalamityRecomp")
# Settings from AoC Recomp 0.1.x not carried over: diagnostics for the NVIDIA device loss of issues #17/#23/#26,
# fixed in this build (vkCmdDrawIndirect through the recorder thread); crumb_draws slows the GPU a lot.
DROPPED_KEYS = {"vk_recorder", "crumb_draws"}
SETTINGS_HEADER = "# AoC Recomp settings. The menu (F1, or Minus + Plus) writes here.\n"


def say(text: str) -> None:
    print(text, flush=True)


def has_exe(folder: Path, names) -> bool:
    return any((folder / n).is_file() for n in names)


def old_game_folder(p: Path) -> Path | None:
    """The 0.1.x game folder at p, or in p's dist/aoc-windows or dist/aoc-deck."""
    for c in (p, p / "dist" / "aoc-windows", p / "dist" / "aoc-deck"):
        if has_exe(c, OLD_EXES) or (c / "aoc.ini").is_file() or (c / "profile" / "save").is_dir():
            return c
    return None


def new_game_folder(p: Path) -> Path | None:
    """The new game folder at p, or in p's dist/windows or dist/steamdeck."""
    for c in (p, p / "dist" / ("windows" if os.name == "nt" else "steamdeck"), p / "dist" / "windows",
              p / "dist" / "steamdeck"):
        if has_exe(c, NEW_EXES):
            return c
    return None


def ini_keys(text: str) -> dict[str, str]:
    """key -> the whole line, for the "key = value" lines (sections and comments left out, as cfg.c reads them)."""
    out = {}
    for line in text.splitlines():
        s = line.strip()
        if not s or s[0] in "#;[" or "=" not in s:
            continue
        out[s.split("=", 1)[0].strip().lower()] = s
    return out


def migrate_settings(old: Path, new: Path, dry: bool) -> None:
    src, dst = old / "aoc.ini", new / "settings.ini"
    if not src.is_file():
        say("settings: no aoc.ini in the old folder, nothing to bring")
        return
    keys = ini_keys(src.read_text(encoding="utf-8", errors="replace"))
    dropped = sorted(k for k in keys if k in DROPPED_KEYS)
    keys = {k: v for k, v in keys.items() if k not in DROPPED_KEYS}
    if dst.is_file():
        have = ini_keys(dst.read_text(encoding="utf-8", errors="replace"))
        add = [v for k, v in keys.items() if k not in have]
        say(f"settings: settings.ini exists; {len(add)} setting(s) from aoc.ini it lacks are added, "
            f"{len(keys) - len(add)} it already has are kept")
        if add and not dry:
            text = dst.read_text(encoding="utf-8", errors="replace")
            if not text.endswith("\n"):
                text += "\n"
            text += "\n# from aoc.ini (AoC Recomp 0.1.x)\n" + "\n".join(add) + "\n"
            dst.write_text(text, encoding="utf-8", newline="\n")
    else:
        say(f"settings: aoc.ini -> settings.ini ({len(keys)} setting(s))")
        if not dry:
            dst.write_text(SETTINGS_HEADER + "".join(v + "\n" for v in keys.values()), encoding="utf-8", newline="\n")
    if dropped:
        say(f"settings: left out (diagnostics no longer needed): {', '.join(dropped)}")


def has_save(profile: Path) -> bool:
    save = profile / "save"
    return save.is_dir() and any(save.rglob("*"))


def migrate_profile(old: Path, new: Path, dry: bool) -> None:
    src, dst = old / "profile", new / "profile"
    if not has_save(src):
        say("saves: no save in the old folder")
        return
    if src.resolve() == dst.resolve():
        say("saves: same folder, the saves stay where they are")
        return
    if dst.exists():
        # The account (account.uid) names the save folders, so the old one must come along with its saves; whatever the
        # new folder has (a save, or only the account a first start made) is kept aside, never deleted.
        aside = new / time.strftime("profile.before-migration-%Y%m%d-%H%M%S")
        say(f"saves: the new folder's profile/ is kept aside as {aside.name}"
            + (" (it has a save)" if has_save(dst) else ""))
        if not dry:
            dst.rename(aside)
    n = sum(1 for p in src.rglob("*") if p.is_file() and not {"temp", "cache"} & set(p.relative_to(src).parts))
    say(f"saves: copying profile/ ({n} files: saves, save backups, local account)")
    if not dry:
        # temp/ is the game's scratch space, cache/ is rebuilt: neither is a save
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("temp", "cache"))


def migrate_mods(old: Path, new: Path, dry: bool) -> None:
    src, dst = old / "mods", new / "mods"
    if not src.is_dir() or not any(src.iterdir()):
        return
    if dst.exists() and any(dst.iterdir()):
        say("mods: the new folder already has mods; the old ones are not copied")
        return
    say(f"mods: copying mods/ ({sum(1 for _ in src.iterdir())} entries)")
    if not dry:
        if dst.exists():
            dst.rmdir()
        shutil.copytree(src, dst)


def migrate_romfs(old: Path, new: Path, move: bool, dry: bool) -> None:
    src, dst = old / "romfs", new / "romfs"
    files = sorted(p for p in src.glob("*.bin") if p.is_file()) if src.is_dir() else []
    todo = [p for p in files if not (dst / p.name).is_file()]
    if not todo or src.resolve() == dst.resolve():
        return
    size = sum(p.stat().st_size for p in todo) / 2**30
    names = ", ".join(p.name for p in todo)
    if not move:
        say(f"game data: the new folder lacks {names} ({size:.1f} GB) that the old one has; run again with "
            "--move-romfs to move them (same disk), or copy them into romfs/ by hand")
        return
    say(f"game data: moving {names} ({size:.1f} GB) into the new romfs/")
    if dry:
        return
    dst.mkdir(exist_ok=True)
    for p in todo:
        try:
            os.replace(p, dst / p.name)
        except OSError as e:   # another disk (EXDEV) or no rights: a 10.9 GB copy is not done behind the player's back
            say(f"game data: could not move {p.name} ({e.strerror or e}); copy it into {dst} by hand")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--from", dest="src", type=Path, required=True, help="the AoC Recomp 0.1.x folder")
    ap.add_argument("--to", dest="dst", type=Path, default=ROOT, help="the new game folder (default: this install)")
    ap.add_argument("--move-romfs", action="store_true", help="move the old romfs/ files the new folder lacks")
    ap.add_argument("--dry-run", action="store_true", help="only say what would be done")
    args = ap.parse_args(argv)
    old = old_game_folder(args.src.expanduser())
    if not old:
        say(f"ERROR: no AoC Recomp 0.1.x game in {args.src} (looked for aoc.exe/aoc, aoc.ini or profile/save, also in "
            "dist/aoc-windows and dist/aoc-deck)")
        return 1
    new = new_game_folder(args.dst.expanduser())
    if not new:
        say(f"ERROR: no AoC Recomp game in {args.dst} (build it first; looked also in dist/windows and "
            "dist/steamdeck)")
        return 1
    say(f"from: {old}\nto:   {new}" + ("\n(dry run: nothing is changed)" if args.dry_run else ""))
    migrate_profile(old, new, args.dry_run)
    migrate_settings(old, new, args.dry_run)
    migrate_mods(old, new, args.dry_run)
    migrate_romfs(old, new, args.move_romfs, args.dry_run)
    say("done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
