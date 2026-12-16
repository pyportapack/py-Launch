# -*- coding: utf-8 -*-
"""Crea lo zip di release di py-Launch.

Uso:  python tools\\package_release.py VERSIONE [EXE] [CARTELLA_OUTPUT]

EXE e' py-Launch.exe (predefinito py-Launch\\py-Launch.exe della cartella del
progetto, N:\\py-PortaPack Project o la variabile PYPORTAPACK_PROJECT; senza
progetto dist\\py-Launch.exe); py-IconExtract.exe deve trovarsi nella stessa
cartella. CARTELLA_OUTPUT predefinita: quella di EXE.

Il contenuto ricalca lo zip originale X-Launcher_1.5.4.zip, adattato a
py-Launch:

    X-Launcher_1.5.4.zip                py-Launch_<versione>.zip
    --------------------                --------------------------
    X-Launcher.exe                      py-Launch.exe
    X-Launcher.ini (INI predefinito)    py-Launch.ini (stesso INI, byte per byte)
    --                                  py-IconExtract.exe (estrattore di icone)
    Backups|Bin|Documents|Downloads|    stesse cartelle vuote, con
      User\\Software_1, Software_2        Software_1 e Software_2
    Lib\\GTK, Lib\\Java                   Lib\\GTK, Lib\\Java
    ReadMe\\ authors, credits            ReadMe\\CREDITS.md
    ReadMe\\ wpp_info                    ReadMe\\README.md, README.en.md
    ReadMe\\ x-launcher_changelog        ReadMe\\CHANGELOG.md
    ReadMe\\ GPL-en.txt                  ReadMe\\LICENSE.txt (GPL v2)
    ReadMe\\ license (winPenPack)        -- (non applicabile: py-Launch e' solo GPL)
    _source\\ *.au3, graphics\\           _source\\ pylaunch.py, py_iconextract.py,
                                          BAT di build, icone, test
    _tutorials\\ manuali PDF             -- (manuali dell'originale, non ridistribuiti)
"""
import os
import subprocess
import sys
import time
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from project_dir import output_dir  # noqa: E402

SKELETON = [
    'Backups/Software_1/', 'Backups/Software_2/',
    'Bin/Software_1/', 'Bin/Software_2/',
    'Documents/Software_1/', 'Documents/Software_2/',
    'Downloads/Software_1/', 'Downloads/Software_2/',
    'Lib/GTK/', 'Lib/Java/',
    'User/Software_1/', 'User/Software_2/',
]

README_FILES = {  # nome nello zip: file del repository
    'ReadMe/README.md': 'README.md',
    'ReadMe/README.en.md': 'README.en.md',
    'ReadMe/CREDITS.md': 'CREDITS.md',
    'ReadMe/CHANGELOG.md': 'CHANGELOG.md',
    'ReadMe/CUSTOM_BUILD.md': 'CUSTOM_BUILD.md',
    'ReadMe/CUSTOM_BUILD.en.md': 'CUSTOM_BUILD.en.md',
    'ReadMe/LICENSE.txt': 'LICENSE',
}

SOURCE_FILES = [
    'pylaunch.py', 'build.bat', 'requirements-build.txt', 'version_info.txt',
    'py_iconextract.py', 'build_iconextract.bat', 'version_info_iconextract.txt', 'build_app.py',
    'build_custom.bat', 'tools/custom_build.py', 'tools/extract_mar.py', 'templates/bin_readme.txt',
    'tests/test_pylaunch.py', 'tests/test_py_iconextract.py', 'tests/test_custom_build.py',
    'tests/test_extract_mar.py', 'tests/test_build_app.py', 'tests/fake_innounp.py',
    'tools/package_release.py', 'tools/make_icons.py',
]
SOURCE_DIRS = ['icon', 'alternative-icons']


def tracked_files(folder):
    """File versionati di una cartella del repository (senza sottocartelle).
    Le icone estratte con py-IconExtract sono ignorate da git e non vanno nello
    zip. Senza git si usano i file .ico presenti nella cartella."""
    try:
        out = subprocess.run(['git', '-C', REPO, 'ls-files', '--', folder + '/'],
                             capture_output=True, text=True, check=True).stdout
        files = [f.split('/', 1)[1] for f in out.splitlines() if f.count('/') == 1]
        if files:
            return sorted(files)
    except (OSError, subprocess.CalledProcessError):
        pass
    base = os.path.join(REPO, folder)
    return sorted(f for f in os.listdir(base)
                  if f.lower().endswith('.ico') and os.path.isfile(os.path.join(base, f)))


def dirs_of(path):
    """Tutte le cartelle che contengono path ('a/b/c.txt' -> 'a/', 'a/b/')."""
    parts = path.rstrip('/').split('/')[:-1]
    return ['/'.join(parts[:i + 1]) + '/' for i in range(len(parts))]


def default_ini():
    sys.path.insert(0, REPO)
    import pylaunch
    return pylaunch.DEFAULT_INI


def build(version, exe, outdir):
    entries = []  # (nome nello zip, bytes oppure None per le cartelle)
    entries.append(('py-Launch.exe', open(exe, 'rb').read()))
    entries.append(('py-Launch.ini', default_ini()))
    extractor = os.path.join(os.path.dirname(os.path.abspath(exe)), 'py-IconExtract.exe')
    if not os.path.isfile(extractor):
        raise SystemExit('py-IconExtract.exe non trovato: %s (eseguire build_iconextract.bat)' % extractor)
    entries.append(('py-IconExtract.exe', open(extractor, 'rb').read()))
    for d in SKELETON:
        entries.append((d, None))
    for name, src in README_FILES.items():
        entries.append((name, open(os.path.join(REPO, src), 'rb').read()))
    for src in SOURCE_FILES:
        entries.append(('_source/' + src, open(os.path.join(REPO, src), 'rb').read()))
    for d in SOURCE_DIRS:
        for f in tracked_files(d):
            entries.append(('_source/%s/%s' % (d, f), open(os.path.join(REPO, d, f), 'rb').read()))

    names = {n for n, _ in entries}
    for n, _ in list(entries):
        for d in dirs_of(n):
            if d not in names:
                names.add(d)
                entries.append((d, None))
    entries.sort(key=lambda e: e[0].lower())

    os.makedirs(outdir, exist_ok=True)
    zpath = os.path.join(outdir, 'py-Launch_%s.zip' % version)
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in entries:
            if data is None:  # cartella
                zi = zipfile.ZipInfo(name, time.localtime()[:6])
                zi.external_attr = 0x10  # attributo MS-DOS "directory"
                z.writestr(zi, b'')
            else:
                z.writestr(name, data)
    return zpath


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    version = sys.argv[1]
    exe = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
        output_dir(('py-Launch',), ()), 'py-Launch.exe')
    outdir = sys.argv[3] if len(sys.argv) > 3 else os.path.dirname(os.path.abspath(exe))
    print(build(version, exe, outdir))
    return 0


if __name__ == '__main__':
    sys.exit(main())
