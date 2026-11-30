# AoC Recomp — player's guide

*Hyrule Warriors: Age of Calamity*, running natively on PC and Steam Deck. [Versão em português: GUIA.md](GUIA.md)

A static recompilation of the Nintendo Switch game: its ARM64 code is translated to C ahead of time and built into a
real PC program, with the graphics redone in Vulkan. No emulator, sharper resolutions, keyboard, mouse and modern
controllers. Since late November 2026 this project is built on
[AgeOfCalamityRecomp](https://github.com/eliasm4r/AgeOfCalamityRecomp), which started from AoC Recomp 0.1.5 and took
it much further; this repository follows it and adds a Portuguese menu and its own fixes.

> [!IMPORTANT]
> **No game files are included.** You need your own copy of the game, dumped from your own Switch: the base game,
> **update 1.3.0** and, if you have them, the DLCs, plus your console's `prod.keys`. The setup builds the game from
> those files on your PC. **Only update 1.3.0 works** (v327680); other updates are refused.

**Contents:** [What it does](#what-it-does) · [Install](#install) · [Coming from AoC Recomp 0.1.x](#coming-from-aoc-recomp-01x) ·
[Steam Deck](#steam-deck) · [Controls](#controls) · [FAQ](#faq) · [Reporting a problem](#reporting-a-problem)

## What it does

- **Native code, no emulation**: about 101,000 functions of the game translated to C and compiled for x86-64.
- **Vulkan renderer**: NVN, the Switch's graphics API, reimplemented over Vulkan, with shaders translated once and kept.
- **30 or 60 fps** at the right speed (Frame rate, in the quick menu or the full menu, applied at once); 120, 144 and
  240 fps are experimental.
- **Sharper picture**: game resolution up to 3840x2160 (or 5120x1440 at 32:9), a 3D scene up to 200 % of 1080p, FSR 1
  upscaling, NVIDIA DLSS / DLAA on RTX cards (Windows) and AMD FSR 3.1 on any other card and on the Deck, anisotropic
  filtering, shadow quality, colour settings and HDR.
- **Ultrawide**: 21:9 and 32:9 widen the 3D view, with the HUD and menus kept at 16:9 in the centre.
- **Steam Deck profile**: detected by itself (full screen 1280x800, handheld render mode, quick menu on **L3+R3**).
- **Keyboard and mouse**, **Xbox, PlayStation and Switch controllers**, every key and button rebindable, Xbox or
  PlayStation button prompts, rumble, motion and **two-player co-op** with a second controller.
- **All four DLCs** mounted from your own files.
- **Options menu on F1** (English, French, Brazilian Portuguese; Russian and Simplified Chinese in part) and a
  **performance overlay on F10**.
- **Built-in problem reports**: one button makes a zip with the logs and your PC's details, nothing of the game.

## Install

1. Download **`AgeOfCalamityRecomp-<version>-Windows.zip`** (or **`-Linux.tar.gz`**) from the
   [latest release](https://github.com/Azzulin/EXCUUUUSE-ME-PRINCESS-/releases/latest) and extract it anywhere (on
   Linux, where the game should live).
2. Start **`AgeOfCalamityRecomp Setup.exe`** (on Linux, `sh setup.sh`; it needs `python3-tk`, or `tk` on Arch and
   SteamOS).
3. In the setup window:
   - on Windows, choose where to install the game (about 26 GB; `%LOCALAPPDATA%\AgeOfCalamityRecomp` by default);
   - pick the folder holding your game files (NSP, XCI, NSZ or XCZ) and `prod.keys` with **Browse...**. A check mark
     next to the base game, update 1.3.0 and `prod.keys` means they were found (DLC are optional). The files can
     have any name and the folder can hold other games: each package is identified by its contents. If your files
     are in different places, choose **I choose each file on its own**;
   - tick **Windows (this PC)**, **Steam Deck / Linux**, or both;
   - press **Build**. The first time takes **20 to 30 minutes**; **Show details** shows the full log.
4. Press **Play**. Later, start the game from the **AgeOfCalamityRecomp** shortcut. Its settings are in the game:
   press **F1**, or Minus + Plus on a controller.

The setup downloads the free build tools it needs (about 2 GB: a compiler, and on Windows a private WSL Linux for the
Steam Deck version). On SteamOS, Bazzite and other Fedora Atomic systems it puts them in a distrobox container
(`acr-build`).

> [!TIP]
> **Windows says it "protected your PC"?** The setup is not signed: *More info*, then *Run anyway*. If Smart App
> Control refuses it, open the `python` folder and start **`Setup (if blocked).exe`** instead.
>
> **"WSL is not installed"?** Only the Steam Deck version needs it. Answer **Yes**, accept the administrator prompt,
> restart the PC and press **Build** again: it continues where it stopped.

**Updating:** extract the new zip anywhere, start its setup, keep the same install folder and press **Update**: your
NSPs and `prod.keys` are not needed again. Saves and settings (`dist/*/profile`, `dist/*/settings.ini`) are never
overwritten.

**Requirements:** Windows 10 (2004 or newer) or 11, or 64-bit Linux with `python3`; 8 GB of RAM (16 GB
recommended); a Vulkan 1.3 graphics card; about 46 GB free during the first build, 26 GB afterwards; Internet for the
first build only.

## Coming from AoC Recomp 0.1.x

Versions up to 0.1.6 came with a different launcher (`AoC-Launcher.exe` / `aoc-launcher`) and kept the game in
`dist/aoc-windows` or `dist/aoc-deck`, with the settings in `aoc.ini`. Now the game lives in the install folder's
`dist/windows` or `dist/steamdeck` and the settings in `settings.ini`. Saves are the same files: they come over as
they are.

- **On a PC:** build the game with the new setup, then press **Import from AoC Recomp 0.1.x...** in its window and
  choose your old folder (the one with `aoc.exe`, or the old package with `dist\aoc-windows`). Your saves, settings and
  mods are copied into the new game; the old folder is left as it was, so you can delete it once you have played.
- **On the Steam Deck:** copy the new `steamdeck` folder next to your old `aoc-deck` folder, then in Konsole, inside the
  new folder:

  ```
  python3 tools/migrate_from_aoc.py --from /run/media/mmcblk0p1/Games/aoc-deck --move-romfs
  sh install-shortcut.sh
  ```

  Put your own path after `--from`. `--move-romfs` moves the 10.9 GiB `romfs.bin` from the old folder instead of
  copying it (same SD card); `--dry-run` shows what would be done without doing it. Then replace the old Steam
  shortcut with the new one.
- If you added `vk_recorder = 0` and `crumb_draws = 1` for the Daruk crash (issues #17, #23, #26): they are left out on
  purpose. That crash is fixed, and `crumb_draws` slows the GPU a lot.
- Updating in place works too: when the game folder has only `aoc.ini`, the game carries its settings over to
  `settings.ini` by itself the first time.
- A save from a **Switch** with a newer update (1.4.x) does not load in the 1.3.0 game (issue #24).

## Steam Deck

The Deck does not compile anything: it receives the folder built on your PC.

1. The first time, tick **Include the game data** in the setup so the game data (10.9 GiB) goes into the folder (not
   needed when you move it from an AoC Recomp 0.1.x folder, above).
2. Copy the whole `dist/steamdeck` folder to the Deck (USB stick, SD card, network share or `scp`).
3. On the Deck, in **Desktop Mode**, open a terminal in that folder and run `sh install-shortcut.sh` once.
4. In Steam: *Games*, *Add a Non-Steam Game*, tick **Hyrule Warriors: Age of Calamity** and add it.

Hold **L3+R3** for the quick menu (frame rate, console mode, overlay); **Minus + Plus** opens the full menu. On the
Deck the game starts at 30 fps in handheld mode, the lightest; 60 fps is in the quick menu.

## Controls

Every key can be changed in the **Controls** tab of the options menu (**F1**). Keys follow their position (`W A S D`
stays under your fingers on AZERTY).

| Switch button | Keyboard and mouse | Controller (Xbox pad) |
|---|---|---|
| Left stick | <kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd> | Left stick |
| Right stick (camera) | Mouse, or arrows | Right stick |
| Y | <kbd>Left click</kbd> or <kbd>L</kbd> | <kbd>X</kbd> |
| X | <kbd>Space</kbd> or <kbd>I</kbd> | <kbd>Y</kbd> |
| A | <kbd>E</kbd> or <kbd>K</kbd> | <kbd>B</kbd> |
| B | <kbd>Left Shift</kbd> or <kbd>J</kbd> | <kbd>A</kbd> |
| ZL / ZR | <kbd>Right click</kbd> or <kbd>Z</kbd> / <kbd>F</kbd> or <kbd>X</kbd> | <kbd>LT</kbd> / <kbd>RT</kbd> |
| L / R | <kbd>Q</kbd> / <kbd>R</kbd> | <kbd>LB</kbd> / <kbd>RB</kbd> |
| Left / right stick press | <kbd>Left Ctrl</kbd> / <kbd>C</kbd> | <kbd>L3</kbd> / <kbd>R3</kbd> |
| D-pad | <kbd>1</kbd> <kbd>2</kbd> <kbd>3</kbd> <kbd>4</kbd> | D-pad |
| + / - | <kbd>Tab</kbd> / <kbd>M</kbd> | <kbd>Start</kbd> / <kbd>Back</kbd> |

<kbd>F1</kbd> or <kbd>Esc</kbd>: options menu · <kbd>F8</kbd>: mark this moment in the logs · <kbd>F10</kbd>:
performance overlay · <kbd>F11</kbd>: full screen.

**Two players:** connect a second controller, then press the left stick on the Hyrule map (**Two players**).

## FAQ

**Where do I get the game?** From your own Switch and your own copy. This project does not provide game files or keys
and does not help to find them.

**Why does the setup build the game instead of shipping it?** The finished program is made from the game's code,
which belongs to its owners. The package ships only this project's code and turns your files into the game on your
PC. Do not share the folders it makes.

**Can I bring my save from a Switch or an emulator?** The game keeps its whole save in one file, `svdt`, in
`dist/<platform>/profile/save/<folder>/svdt`. Start the game once, close it, copy your old `svdt` over that one, then
start again; keep a copy of both first. Use a save from update 1.3.0 or older.

**DLSS / FSR 3.1 is greyed out.** NVIDIA DLSS needs an RTX card and `nvngx_dlss.dll` next to
`AgeOfCalamityRecomp.exe` (the Windows build downloads it). Or set **Upscaler** to Automatic or AMD FSR 3.1.

**The first battle stutters.** Shaders are translated the first time they show up, then kept. An antivirus scanning
every file also slows the first start: add the install folder to its exclusions.

**Is it an emulator?** No. The game's ARM64 instructions are translated to C once, during the build, and compiled
into a normal program. Only the console underneath (system services, graphics API, audio, controllers, storage) is
recreated.

## Reporting a problem

In the setup window, press **Report a problem...**: it makes `AgeOfCalamityRecomp-report.zip` (logs and your PC's
details, nothing of the game, your user name replaced by `user`) and opens the
[issue form](https://github.com/Azzulin/EXCUUUUSE-ME-PRINCESS-/issues). Press <kbd>F8</kbd> when you see a glitch so
the logs mark the moment. On a Steam Deck, `./logs.sh bundle` makes the archive. Never attach game files, `prod.keys`
or saves.

## Credits and licence

Built on [AgeOfCalamityRecomp](https://github.com/eliasm4r/AgeOfCalamityRecomp) (eliasm4r), itself started from AoC
Recomp 0.1.5. The runtime and lifter come from [Astral Chain Recomp](https://github.com/captainj-sparrow/astral-chain-pc-recomp),
[TotK Recomp](https://github.com/valentderah/totk-pc-recomp) and [LAS Recomp](https://github.com/peiikai/LASRecomp);
game knowledge from [nxnative](https://github.com/seedds/nxnative) and
[MacNativeGames](https://github.com/ly05010419/MacNativeGames); shaders are translated by
[Ryujinx](https://github.com/Ryubing)'s translator. Third-party code: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Independent fan project, not affiliated with or endorsed by Nintendo or Koei Tecmo. *Hyrule Warriors*, *The Legend of
Zelda* and *Nintendo Switch* are trademarks of their respective owners. Licensed under the
[GPL-3.0-or-later](LICENSE) (up to 0.1.6 the project was MIT), with an added permission to use NVIDIA's DLSS library.
