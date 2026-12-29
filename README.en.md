# py-Launch 1.4.1

<p align="center"><b>Programmi portatili per Windows 10/11 a 64 bit</b><br>
<i>Portable programs for 64-bit Windows 10/11</i></p>

<p align="center"><a href="https://pyportapack.github.io/"><img src="https://raw.githubusercontent.com/pyportapack/py-PortaPack/main/alternative-icons/viola_pack.svg" width="96" alt="Sito di py-PortaPack"><br><b>pyportapack.github.io</b></a><br>il sito: i pack, i programmi e i download<br><i>the website: packs, programs and downloads</i></p>

<table align="center">
  <tr>
    <td align="center" valign="top" width="20%"><a href="https://github.com/pyportapack/py-PortaPack"><img src="https://raw.githubusercontent.com/pyportapack/py-PortaPack/main/alternative-icons/azzurro_py-PortaPack.svg" width="80" alt="py-PortaPack"><br><b>py-PortaPack</b></a><br>la suite portabile e il suo menu, nato come clone Python del menu di winPenPack<br><i>the portable suite and its menu, which started as a Python clone of the winPenPack menu</i></td>
    <td align="center" valign="top" width="20%"><a href="https://github.com/pyportapack/py-Launch"><img src="https://raw.githubusercontent.com/pyportapack/py-PortaPack/main/alternative-icons/verde_O.svg" width="80" alt="py-Launch"><br><b>py-Launch</b></a><br>il launcher che rende portatile un programma<br><i>the launcher that makes a program portable</i></td>
    <td align="center" valign="top" width="20%"><a href="https://github.com/pyportapack/py-Software"><img src="https://raw.githubusercontent.com/pyportapack/py-PortaPack/main/alternative-icons/arancio_B.svg" width="80" alt="py-Software"><br><b>py-Software</b></a><br>i progetti dei launcher, uno per programma<br><i>launcher projects, one per program</i></td>
    <td align="center" valign="top" width="20%"><a href="https://github.com/pyportapack/py-MultiPack"><img src="https://raw.githubusercontent.com/pyportapack/py-PortaPack/main/alternative-icons/rosso_D.svg" width="80" alt="py-MultiPack"><br><b>py-MultiPack</b></a><br>avvia insieme più suite, con o senza unità virtuali<br><i>starts several suites together, with or without virtual drives</i></td>
    <td align="center" valign="top" width="20%"><a href="https://sourceforge.net/projects/py-portapack/files/"><img src="https://raw.githubusercontent.com/pyportapack/py-PortaPack/main/alternative-icons/blu_S.svg" width="80" alt="Download"><br><b>Download</b></a><br>i pacchetti pronti su SourceForge<br><i>ready-made packages on SourceForge</i></td>
  </tr>
</table>

Ogni programma si avvia da una sua cartella, anche su una chiavetta USB, e tiene
lì impostazioni, profilo e dati, senza installazione. I launcher `py-<Nome>.exe`
sono compilati con py-Launch, nato come clone Python di X-Launcher 1.5.4;
py-PortaPack Menu, nato come clone Python del menu di winPenPack, li raccoglie e
li avvia;
py-MultiPack avvia insieme più suite tenute una accanto all'altra.

*Each program starts from its own folder, even on a USB stick, and keeps its
settings, profile and data there, without installation. The `py-<Name>.exe`
launchers are built with py-Launch, which started as a Python clone of X-Launcher
1.5.4; py-PortaPack Menu, which started as a Python clone of the winPenPack
menu, gathers and starts them; py-MultiPack starts several side-by-side suites together.*

> py-Launch e py-PortaPack nascono come cloni Python indipendenti di X-Launcher e
> del menu di winPenPack (winPenPack Net Menu), basati sul lavoro del progetto
> [winPenPack](http://www.winpenpack.com/) (Danilo Leggieri, Gabriele
> Tittonel, Roberto Bragaglia e winPenPack Development Team). Non sono prodotti
> ufficiali di winPenPack. Di Daniele Lolli (UncleDan) feat. Claude Code,
> verificato con test automatici.
>
> *py-Launch and py-PortaPack started as independent Python clones of X-Launcher
> and of the winPenPack menu (winPenPack Net Menu), based on the work of the
> winPenPack project. They are not official winPenPack products. By Daniele
> Lolli (UncleDan) feat. Claude Code, checked with automated tests.*

---

**py-Launch** — *Portable application execution & environment wrapper.*
The py-PortaPack launcher, which started as a Python clone of X-Launcher 1.5.4 (*The Universal
Launcher!*). · [Versione italiana](README.md)

> **New name**: up to 1.2.2 the project was called py-Launcher. From 1.3 the
> exe is `py-Launch.exe`; the `py-Launcher.cfg` files and the
> `--py-launcher-config=` options of existing installs are still read.

> **"Bytecoded" project**: the distributed executable contains **only Python
> bytecode** (`.pyc`), not the source. `build.bat` compiles `pylaunch.py`
> with PyInstaller into a single monolithic `.exe` that bundles the Python
> interpreter and the program's bytecode.

**Download:** py-Launch from the
[GitHub releases](https://github.com/pyportapack/py-Launch/releases).

## What it is

py-Launch is the py-PortaPack launcher. It makes a Windows program portable:
before starting it, it prepares folders, files, environment variables and
registry keys; it then runs the program and cleans everything up when it
closes.

It is a Python rewrite of X-Launcher, the launcher of the original
winPenPack project, and must **behave like the original**:

- the same files written (logs, INI, `.reg`, temporary files, `.dbg`);
- the same file, folder and registry operations;
- the same environment variables and the same command line passed to the
  program;
- the same exit codes and the same message texts.

Bugs in the original that change observable behaviour were **kept on
purpose**. They are marked `FEDELTA'` in the source.

## Usage

1. Rename the executable after the program, e.g. `py-Firefox.exe`
   (`X-Firefox.exe` also works).
2. Put it next to its INI file.
3. Run it.

The INI lookup order is:

1. `PYCONFIG` environment variable;
2. `XCONFIG` environment variable;
3. `py-Name.ini`;
4. `X-Name.ini`;
5. otherwise `<exe name>.ini` is created with the default options.

Prefixes are case-insensitive. The first argument can also select an INI:
`--py-launch-config=file.ini` (or `--py-launcher-config=` or
`--x-launcher-config=`). The global configuration is `py-Launch.cfg`, or
`py-Launcher.cfg` (1.2.x) or `X-Launcher.cfg` if that is missing.

The INI syntax is **identical** to X-Launcher 1.5.4.

Exit codes:

| Code | Meaning |
|---|---|
| 0 | normal run |
| 1 | missing INI (created) / `--…-config` without `=` / fatal "AutoIt Error" |
| 2 | `PathToExe` not found |
| 3 | previous instance still closing, or `[FirstRunOperations]` error |
| 4 | already running with `MultipleIstances=false` |
| 10 | `..\` path going above the root |

## Compatibility

py-Launch runs on **64-bit Windows 10 and Windows 11**. The executable is
64-bit.

Not supported:

- Windows 7, 8 and 8.1: Python 3.14 does not run on them;
- 32-bit Windows.

### Differences due to 64 bit

X-Launcher was a 32-bit program; py-Launch is 64-bit, so it sees the system
differently in three cases:

- **Java**: the registry lookup finds 64-bit Java installed on the PC. The
  original only found 32-bit Java.
- **`[WriteToReg]` on `HKLM\Software`**: keys go to `HKLM\Software`, not to
  `HKLM\Software\Wow6432Node`. Keys in `HKCU`, the most common case, are
  unaffected.
- **System folders**: `%ProgramFiles%` is `C:\Program Files`, not
  `C:\Program Files (x86)`, also in the environment passed to the program
  (`ProgramFiles`, `CommonProgramFiles`, `PROCESSOR_ARCHITECTURE`; verified
  with Zen Browser). Programs in `System32`, such as `reg.exe`, are
  the 64-bit ones, not the 32-bit copies in `SysWOW64`.

### Messages

Messages mention **py-PortaPack** instead of winPenPack: the notification
balloon ("Software made portable with py-PortaPack Technology", linking to
https://pyportapack.github.io/) and the "py-PortaPack Java Installer"
title.

## What about Java?

Java is **not needed by the launcher**, which is written in Python. It is
needed by the **portable Java programs** that py-Launch starts
(`PathToExe=$Java$\bin\javaw.exe`). `_JavaCheck` picks the newest JRE, either
the one installed on the PC or the one in the package (`$Lib$\Java`), and
exposes it as `$Java$`.

The **automatic Java download (JavaGet) is disabled**. The original downloaded
the setup from an address of the original project's site that is no longer online, and that setup
format (based on `unpack200`) no longer exists. When Java is missing, a
warning is shown and the JRE has to be copied manually into `$Lib$\Java`.
Installing from a setup already in `$Lib$\Java\setup` is still supported.

## Build

Requirements: 64-bit Windows 10 or 11 and 64-bit Python 3.14 with the `py`
launcher, both from python.org.

```bat
build.bat                      :: default icon       icon\default.ico
build.bat pen                  :: alternative icon   alternative-icons\pen.ico
build.bat pen py-Firefox       :: creates py-Firefox.exe with the pen icon
```

Builds live outside the repository, in the project folder
`N:\py-PortaPack Project` (or the one in the `PYPORTAPACK_PROJECT` environment
variable), laid out like SourceForge: `py-Launch\` for the exes and the release
zip, `py-Software\py-<Name>\` for the `build_custom.bat` packages. Without it
the repository `dist\` is used.

The default icon is py-Launch's assigned color, a copy of
`alternative-icons\verde_O`. `alternative-icons\` holds **all** the icons: the
original light-blue drive engraved with "py", inspired by the
X-Launcher/winPenPack one (`azzurro_py-PortaPack`, the py-PortaPack icon), the
winPenPack `pen` and `xdrive` icons and its color variants (`<color>_<letter>`,
for example `build.bat verde_B`), each with its `.svg` and a 16–256 px `.ico`.
Project colors: py-PortaPack `azzurro_py-PortaPack`, py-Launch `verde_O`,
py-Software `arancio_B`, py-MultiPack `rosso_D`, downloads `blu_S`. The `<color>_<letter>_pieno` variants have a solid
rounded-corner background in that color, with the drive in faded gray.
HTML colors (since 1.4): `giallo` (yellow) `#FFFF00`, `magenta` `#FF00FF`,
`ciano` (cyan) `#00FFFF`, `oro` (gold) `#FFD700`, `argento` (silver) `#C0C0C0`
and `bronzo` (bronze) `#CD7F32`, each with its `_pieno` variant.
`tools\make_icons.py name "#RRGGBB"` creates a new color variant (normal and
`_pieno`, `.svg` and `.ico`) from `verde_O` with the same rule as the others
(needs Inkscape); `tools\make_icons.py --check` checks the existing ones.

The BAT:

1. checks that Python 3.14 is 64-bit, and stops otherwise;
2. creates a virtual environment `.venv-build`;
3. installs PyInstaller;
4. runs the tests and stops if they fail;
5. produces a single `--onefile --windowed` executable.

## py-IconExtract: icon extractor

`py-IconExtract.exe` extracts every icon of a Windows executable (`.exe`,
`.dll`…) into complete `.ico` files, with all sizes. It is also a single
"bytecoded" exe, included in the release zip.

```bat
py-IconExtract.exe C:\Programs\Zen\zen.exe
py-IconExtract.exe C:\Programs\Zen\zen.exe -o D:\icons
```

Icons go to `alternative-icons\<executable name>\`, numbered `1.ico`,
`2.ico`… **`1.ico` is the icon Windows shows for the executable.** Without
`-o`, the `alternative-icons` folder is looked up next to the program and in
its parent folder (so it also works from `dist\`); if missing, it is created
next to the program. Extracting again from the same executable overwrites the
numbered files and removes the extra ones.

Extracted icons stay on the PC only: `.gitignore` excludes them, while
`pen.ico` and `xdrive.ico` stay in the repository.

Exit codes: 0 icons extracted, 1 wrong usage or file not found, 2 no icons in
the file, 3 read or write error.

Build:

```bat
build_iconextract.bat          :: creates py-IconExtract.exe (in the project py-Launch\)
```

## Custom launcher for a program

`build_custom.bat` builds the launcher of a single program, like the
winPenPack launchers: the program's icon, splash and INI, exe properties taken
from the INI, zip with or without the program.

```bat
build_custom.bat C:\py-PortaPack-test\Bin\Zen\zen.exe
```

How to get the program files (zip or installer), complete the project and when
the program may be included: see [CUSTOM_BUILD.en.md](CUSTOM_BUILD.en.md).
Ready-made packages can be downloaded from
[SourceForge](https://sourceforge.net/projects/py-portapack/files/).

## Future work

- Final icon set for py-Launch.

## Credits and licence

py-Launch is released under the **GNU General Public License v2**
([LICENSE](LICENSE)), the same licence as X-Launcher. All credit for the
original project goes to its authors: see [CREDITS.md](CREDITS.md).

"winPenPack" and "X-Launcher" are trademarks of their respective owners.
py-Launch started as an independent clone and is not affiliated with the winPenPack
project.
