# Custom launcher for a program

[Versione italiana](CUSTOM_BUILD.md)

`build_custom.bat` builds the launcher of a single program, as the winPenPack
launchers did (for example `X-VideoLAN.exe`): the same py-Launch, compiled
with **the program's icon**, its **splash** and its **INI**, and with the exe
properties taken from the INI (`ProductVersion` = `Ini Rev N`).

The result is a portable package with this layout:

```
py-VideoLAN.exe        launcher with the program's icon
py-VideoLAN.ini        the program's INI
Bin\VideoLAN\          the program (only with --with-bin, see below)
User\VideoLAN\         user settings (empty)
ReadMe\                release.txt, launcher licence, project notes
```

Requirements: the same as `build.bat` (64-bit Windows 10/11, 64-bit Python
3.14). Run it from `Documents\GitHub\py-Launch`; relative paths are relative
to the folder you run it from.

## 1. Put the program in `Bin\<Name>\`

The launcher looks for the program in `Bin\<AppName>\` next to itself. First,
the program files must be in a `…\Bin\<Name>\` folder, for example
`C:\py-PortaPack-test\Bin\Zen\`. `<Name>` becomes the `AppName` and the launcher
name (`py-Zen.exe`).

### Case A: the vendor ships a zip (example: Zen Browser)

1. Download the zip (or "portable") version from the vendor's site.
2. Extract it into `…\Bin\Zen\`. Check that `zen.exe` is **directly** in
   `Bin\Zen\` and not in a subfolder created by the zip (`Bin\Zen\zen\zen.exe`):
   if so, move the content one level up.
3. Go to step 2.

### Case B: there is only an installer (example: Google Chrome)

You need the files without installing. In order of convenience:

1. **Open the installer with [7-Zip](https://www.7-zip.org/)** (right click →
   7-Zip → Open archive). Many installers are self-extracting archives (7z,
   NSIS, CAB). Sometimes there is another archive inside to open in turn.
   - **Chrome**: use the *offline* installer (Chrome "standalone" or "for all
     users" from Google's enterprise page), not the small one that downloads
     from the internet. Opened with 7-Zip it usually contains a `chrome.7z`
     archive with a `Chrome-bin` folder: the content of `Chrome-bin`
     (`chrome.exe` and the version-numbered folder) goes into
     `Bin\Chrome\Application\`, like the `Application` folder of an installed
     Chrome (the `py-Chrome` project in py-Software expects
     `Bin\Chrome\Application\chrome.exe`).
2. **Inno Setup installers**: [innoextract](https://constexpr.org/innoextract/)
   or innounp.
3. **MSI packages**: administrative install, which only extracts the files:
   `msiexec /a program.msi /qb TARGETDIR=C:\temp\program`
   (or [lessmsi](https://lessmsi.activescott.com/)).
4. **Last resort** (as winPenPack suggested): install the program, copy its
   folder (usually in `C:\Program Files`) into `Bin\<Name>\` and uninstall it.

Then go to step 2.

### Case C: Mozilla `.mar` update package (example: Zen Browser)

Firefox-based browsers (Zen, Firefox, LibreWolf, …) also publish the complete
update package, for example `windows.mar` among the files of a Zen release on
GitHub. It holds all the program files, without the install and update leftovers
usually found in an installed folder. 7-Zip cannot open it: use
`tools\extract_mar.py`, which extracts and decompresses the files:

```bat
python tools\extract_mar.py windows.mar C:\py-PortaPack-test\Bin\Zen
```

`--list` lists the files without extracting them. The script does not verify the
package signature: download it from the official page only. Then go to step 2.

### Case D: program downloaded on first start (examples: Firefox, Thunderbird, Lazarus)

You can do as the winPenPack Mozilla packages did: the package does not contain
the program but `Lib\<Name>\build_app.exe` with its recipe
`Lib\<Name>\build_app.ini`. On the launcher's first start `build_app` downloads
the program from the official site, checks its digital signature or SHA-256
hash, extracts its files without installing anything and puts them in
`Bin\<Name>\`.

The recipe is the `[Download]` section of the project's `build.ini` (with
`Download=true` in `[Build]` and usually `WithBin=false`); `build_custom.bat`
copies it into the package as `build_app.ini`. Example for Firefox:

```ini
[Build]
WithBin=false
FreeGraphics=false
Download=true

[Download]
Version=162.0
Lang=it
Url=https://download-installer.cdn.mozilla.net/pub/firefox/releases/{Version}/win64/{Lang}/Firefox%20Setup%20{Version}.exe
Signer=Mozilla Corporation
Extract=mozilla
Exe=firefox.exe
DisableUpdates=true
```

and for Lazarus (with Free Pascal):

```ini
[Download]
Version=4.8
Fpc=3.2.2
Url=https://downloads.sourceforge.net/project/lazarus/Lazarus%20Windows%2064%20bits/Lazarus%20{Version}/lazarus-{Version}-fpc-{Fpc}-win64.exe
Signer=Stichting Programming Free Pascal & Lazarus Foundation
Extract=inno
Exe=lazarus.exe
```

Keys:

| Key | Meaning |
|---|---|
| `Version` | version to download (required); also becomes the INI's `Soft.Version` and appears in the zip name |
| `Url` | address (required); `{Key}` is replaced with the value of any key of the section, even a made-up one (`Lang`, `Fpc`, …) |
| `Signer` | expected Authenticode signer of the installer |
| `Sha256` | expected SHA-256 hash of the downloaded file (at least one of `Signer` and `Sha256` is needed) |
| `Extract` | `mozilla` (Mozilla installer, `/ExtractDir`, `core` folder), `inno` (Inno Setup installer, with [innoextract](https://constexpr.org/innoextract/), `app` folder), `zip` (if everything is in one folder, that folder is used), `7z` (7z archive, like `zip`, with 7-Zip), `innounp` (Inno Setup installer, 7.x too, with [innounp](https://github.com/jrathlev/InnoUnpacker-Windows-GUI): only the files of the chosen components, with their final names), `exe` (single file, copied as `Exe`) |
| `Arch` | with `innounp`: `x64` (default), `x86` or `arm64`; skips the setup components whose `CheckArch` asks for another architecture |
| `Components` | with `innounp`: setup components to take, separated by spaces (for example `gimpx64 depsx64 pyx64 loc\it`); default: the `full` type ones for `Arch` |
| `SubDir` | folder to take inside the extracted files, instead of the default one |
| `Exe` | program executable, relative to `Bin\<Name>\` (required) |
| `DisableUpdates` | `true`: turns off automatic updates (Mozilla: `distribution\policies.json`) |

For `Extract=inno`, `build_app` uses `innoextract.exe` if it finds it next to
itself, otherwise it downloads release 1.9 from GitHub and checks its SHA-256
hash: the package does not contain it. `Extract=7z` works the same way with
7-Zip 26.06's `7zr.exe` (or `--sevenzip <7zr.exe or 7z.exe>`), and
`Extract=innounp` with `innounp.exe` 2.71.4, which reads installers up to Inno
Setup 7.1.1 (or `--innounp <innounp.exe>`). innounp extracts every copy of the
files, which have the same names for x86, x64 and ARM64, and rebuilds the setup
script: `build_app` takes only the copies of the chosen components and renames
them as the setup would install them (for example GIMP 3.2, built with Inno
Setup 7.1.1, which innoextract 1.9 cannot read).

In the program's INI:

```ini
[FirstRunOperations]
RunFile=$Lib$\$AppName$\build_app.exe|--dest "$Bin$\$AppName$"

[Options]
FirstRun=true
```

What was extracted is written to `Bin\<Name>\py-PortaPack_build_app.txt`: if it
matches the recipe `build_app` does nothing, so several copies of the launcher
(different profiles) can share `Bin\<Name>\`. To update, change `Version` in
`build_app.ini` and set `FirstRun=true` again. `build_app.exe` is compiled from
`build_app.py` (source in py-Launch). The same tool can prepare the project:

```bat
python build_app.py --recipe ..\py-Software\py-Firefox\build.ini --dest C:\py-PortaPack-test\Bin\Firefox
build_custom.bat C:\py-PortaPack-test\Bin\Firefox\firefox.exe
```

Up to 1.1.1 there were `build_mozilla` and `build_lazarus`, with the
`BuildMozilla`/`BuildLazarus` options in `build.ini`: they are no longer
supported and must be replaced with `Download=true` and the recipe. Packages
already published keep working with their own exes, and `build_app` recognizes
`Bin` folders already prepared by those tools.
Note: an installed program may write settings to the registry or to
`%AppData%`. To make it truly portable the INI must move them (`[Environment]`,
`[Functions]`, `[WriteToReg]`, `[RunAfter]` sections): starting from the
program's winPenPack INI, if there is one, helps.

## 2. Create the project and the launcher

```bat
build_custom.bat C:\py-PortaPack-test\Bin\Zen\zen.exe
```

The BAT:

1. creates the project folder `..\py-Software\py-Zen\` (if `py-Software` is
   next to `py-Launch`, otherwise `launchers\py-Zen\`):
   ```
   py-Zen.ini              draft: AppName, PathToExe, [Version] from the exe data
   graphics\x-icon.ico     main icon of the exe (extracted with py-IconExtract)
   build.ini               build settings (see step 4), not distributed
   ```
   The draft starts from the X-Launcher default INI, with the options of the
   winPenPack program INIs: `Java=false`, `Debug=false`,
   `HideShellWindow=false`, `MultipleIstances=false`, `ShowSplash=false`.
2. compiles `py-Zen.exe` into `py-Software\py-Zen\` of the project folder
   (`N:\py-PortaPack Project` or the `PYPORTAPACK_PROJECT` variable; without it
   `dist\custom`) and copies `py-Zen.ini` next to it;
3. creates the two zips in the same folder, like wPP:
   - the distribution `py-Zen_<version>_win64_rev1_launcher.zip`
     (`…_rev1.zip` if it includes the program);
   - the source `py-Zen_launcher_<py-Launch version>_rev1.source.zip`
     (see step 5);
4. cleans up: only the two zips stay in the folder. The launcher exe and INI
   and the zips of previous versions or revisions of py-Zen go to the Recycle
   Bin (without a new source zip the last one stays); the PyInstaller work
   folder is deleted. To try the exe directly use `--keep`.

If the project already exists it is not touched: the BAT only recompiles.

## 3. Complete the project and rebuild

The draft INI already works, but to make the program portable it must be
completed like a winPenPack INI: profile and cache in `$Home$`, environment
variables, files to fix, etc. Then:

- fill in `[Version]` and `[Group]` (`Soft.Author`, `Web`, **`License`**);
- increase `Ini Revision` at every published change;
- optional, in the project folder:
  - `graphics\x-splash.jpg`: the program's splash (otherwise the standard one);
  - `files\x-default`: file copied to the temporary folder at startup;
  - `ReadMe\…`: notes added to the zip (for example `software_info_en.txt`).
  - `BinReadMe\…`: txt files with the program's own instructions (how to
    download it and complete the setup), put in `Bin\<Name>\` of the zip
    without the program instead of `py-PortaPack_Bin_readme.txt`.

To rebuild, pass the project folder:

```bat
build_custom.bat ..\py-Software\py-Zen\
```

## 4. Include the program or not (`Bin`)

By default the zip contains **the launcher only** (name ending in
`_launcher.zip`). `Bin\<Name>\` only holds the fixed file
`py-PortaPack_Bin_readme.txt`, which says to copy the program there; the exact
path of the exe is in `ReadMe\release.txt`. If the project has a `BinReadMe\`
folder, its txt files are there instead.

With `--with-bin` the zip also contains the program, like the winPenPack
packages:

```bat
build_custom.bat C:\py-PortaPack-test\Bin\VideoLAN\vlc.exe --with-bin
build_custom.bat ..\py-Software\py-VideoLAN\ --bin C:\py-PortaPack-test\Bin\VideoLAN
```

The choice is kept in the project, in `build.ini`:

```ini
[Build]
; the zip includes the program
WithBin=true
; free icon and splash: included in the source too
FreeGraphics=true
```

When the project is created `WithBin` is `true` if you used `--with-bin`;
`FreeGraphics` starts as `false`. Starting from the exe the program folder is
known; starting from the project it must be given with `--bin`. `--no-bin`
makes a zip without the program even if `WithBin=true`.

`Platform` (`win64`, the default, or `win32`) is the program's architecture and
goes into the zip name, as in the wPP packages: for a 32-bit program write
`Platform=win32` to get `py-<Name>_<version>_win32_rev<N>.zip`.

**Use `--with-bin` only if the licence allows redistributing the program.**

| Program | Licence | `--with-bin` |
|---|---|---|
| VLC (VideoLAN) | GPL | yes (state where the source is: `Web` in the INI) |
| Zen Browser | MPL 2.0 | yes |
| Google Chrome | Google terms of service | **no**: launcher only |
| commercial software | vendor licence | **no**, unless permitted in writing |

If `[Group] License` is empty, the BAT warns before including the program.
Open source licences have obligations too (licence text, source availability).

## 5. Source zip

Next to the distribution the BAT creates
`py-<Name>_launcher_<py-Launch version>_rev<N>.source.zip`, like the wPP
`*.source.zip` files. With it and Python the launcher can be rebuilt:

```
py-<Name>\      the project (INI, build.ini, files\, ReadMe\, graphics\)
py-Launch\    the py-Launch sources needed (build_custom.bat, …)
ReadMe\         release.txt with the instructions
```

The sources are published again only when the py-Launch version or the INI
(and so `Ini Revision`) changes: these are the two things in the name. If only
the bundled program changes, use `--no-source` and the source zip already
published stays valid.

The program is never in it. Icon and splash are included only with
`FreeGraphics=true`: the logo of a non-free program (for example Chrome) is
usually a registered trademark and must not be redistributed. Without the icon,
`release.txt` explains how to extract it from the program.

Both zips are ready to publish as they are: the py-PortaPack packages go to
[SourceForge](https://sourceforge.net/projects/py-portapack/files/), one folder
per program (see below).

## Options

| Option | Effect |
|---|---|
| `--name NAME` | `AppName` other than the folder under `Bin` |
| `--icon N` | use icon N of the exe instead of 1 (see `py-IconExtract.exe`) |
| `--projects DIR` | where to create projects |
| `--bin DIR` | program folder to include with `--with-bin` |
| `--with-bin` | include the program in the zip (and, on creation, remember it in `build.ini`) |
| `--no-bin` | do not include the program even if `build.ini` says `WithBin=true` |
| `--no-zip` | create exe and INI only |
| `--keep` | after the zips, keep exe, INI, work folder and previous zips |
| `--no-source` | do not create the source zip |
| `--out DIR` | output folder (default `py-Software\py-<Name>` of the project folder; without it `dist\custom`) |

## Where to keep projects

Projects belong in the [py-Software](https://github.com/pyportapack/py-Software)
repository, cloned next to py-Launch (`Documents\GitHub\py-Software`). Only
the project files are versioned (INI, `graphics\`, `files\`, `ReadMe\`),
**never** the program: `Bin\` stays out of the repository.

## Where to publish the packages

| What | Where |
|---|---|
| py-Launch sources | GitHub, [py-Launch](https://github.com/pyportapack/py-Launch) |
| program projects | GitHub, [py-Software](https://github.com/pyportapack/py-Software) |
| compiled py-Launch | GitHub, [py-Launch releases](https://github.com/pyportapack/py-Launch/releases) |
| distribution and source zips of the launchers | [SourceForge](https://sourceforge.net/projects/py-portapack/files/) |

On SourceForge, one folder per program (for example `py-VideoLAN/`) holding
the two zips of each revision. The file
[sourceforge/README.md](sourceforge/README.md) is the README to upload to the
root of the SourceForge project files.
