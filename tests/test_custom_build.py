# -*- coding: utf-8 -*-
"""Test di tools/custom_build.py (senza compilare: --no-compile)."""
import io
import os
import shutil
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, 'tools'))

import custom_build as cb  # noqa: E402
import py_iconextract as ie  # noqa: E402
import pylaunch as pl  # noqa: E402


def write(path, data=b''):
    with open(path, 'wb') as f:
        f.write(data)


def quiet(fn, *a, **k):
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        return fn(*a, **k)


def fake_pe(machine, clr_flags=None):
    """Intestazione PE minima: macchina e, se indicati, i flag .NET (COR20)."""
    import struct
    data = bytearray(0x400)
    data[:2] = b'MZ'
    pe = 0x80
    struct.pack_into('<I', data, 0x3c, pe)
    data[pe:pe + 4] = b'PE\0\0'
    opt_size = 0xe0
    struct.pack_into('<HH', data, pe + 4, machine, 1)
    struct.pack_into('<H', data, pe + 20, opt_size)
    opt = pe + 24
    struct.pack_into('<H', data, opt, 0x10b)
    sec = opt + opt_size
    struct.pack_into('<IIII', data, sec + 8, 0x1000, 0x1000, 0x200, 0x200)
    if clr_flags is not None:
        struct.pack_into('<II', data, opt + 96 + 14 * 8, 0x1000, 0x48)
        struct.pack_into('<I', data, 0x200 + 16, clr_flags)
    return bytes(data)


class TestHelpers(unittest.TestCase):
    def test_exe_platform(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        cases = {'x64': (fake_pe(0x8664), 'win64'),
                 'x86': (fake_pe(0x14c), 'win32'),
                 'anycpu': (fake_pe(0x14c, 0x1), 'win64'),
                 'x86net': (fake_pe(0x14c, 0x3), 'win32'),
                 'prefer32': (fake_pe(0x14c, 0x20001), 'win32'),
                 'notpe': (b'MZ finto', None)}
        for name, (data, expected) in cases.items():
            path = os.path.join(d, name + '.exe')
            write(path, data)
            self.assertEqual(cb.exe_platform(path), expected, name)
        self.assertEqual(cb.exe_platform(sys.executable), 'win64')
        self.assertIsNone(cb.exe_platform(os.path.join(d, 'manca.exe')))

    def test_clean_version(self):
        self.assertEqual(cb.clean_version('3.0.21.0'), '3.0.21')
        self.assertEqual(cb.clean_version('1, 8, 1, 0'), '1.8.1')
        self.assertEqual(cb.clean_version('2.0.0.0'), '2.0')
        self.assertEqual(cb.clean_version('1.8.1b'), '1.8.1b')
        self.assertEqual(cb.clean_version(''), '')

    def test_find_bin_root(self):
        self.assertEqual(cb.find_bin_root(r'C:\X\Bin\Zen\zen.exe'), (r'C:\X\Bin', 'Zen', 'zen.exe'))
        self.assertEqual(cb.find_bin_root(r'C:\X\bin\App\sub\a.exe'), (r'C:\X\bin', 'App', r'sub\a.exe'))
        self.assertEqual(cb.find_bin_root(r'C:\Programmi\Zen\zen.exe'), (None, None, None))
        self.assertEqual(cb.find_bin_root(r'C:\X\Bin\zen.exe'), (None, None, None))
        # programma con una sua cartella bin (OBS): vale la Bin della suite
        self.assertEqual(cb.find_bin_root(r'C:\X\Bin\OBS\bin\64bit\obs64.exe'),
                         (r'C:\X\Bin', 'OBS', r'bin\64bit\obs64.exe'))
        self.assertEqual(cb.find_bin_root(r'C:\X\Bin\Gimp\bin\gimp-3.2.exe'),
                         (r'C:\X\Bin', 'Gimp', r'bin\gimp-3.2.exe'))

    def test_zip_name(self):
        info = {'name': 'py-VideoLAN', 'soft_version': '3.0.21', 'revision': '16'}
        self.assertEqual(cb.zip_name(info, True), 'py-VideoLAN_3.0.21_win64_rev16.zip')
        self.assertEqual(cb.zip_name(info, False), 'py-VideoLAN_3.0.21_win64_rev16_launcher.zip')
        info['soft_version'] = ''
        self.assertEqual(cb.zip_name(info, True), 'py-VideoLAN_win64_rev16.zip')
        info['platform'] = 'win32'
        self.assertEqual(cb.zip_name(info, True), 'py-VideoLAN_win32_rev16.zip')

    def test_version_file(self):
        text = cb.version_file_text({'name': 'py-Zen', 'revision': '13'})
        self.assertIn("StringStruct('ProductVersion', 'Ini Rev 13')", text)
        self.assertIn("StringStruct('OriginalFilename', 'py-Zen.exe')", text)
        try:
            from PyInstaller.utils.win32 import versioninfo
        except ImportError:
            self.skipTest('PyInstaller non installato')
        vi = eval(text, vars(versioninfo))  # stesso formato letto da --version-file
        self.assertIn('Ini Rev 13', str(vi))


class TestProject(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.app_dir = os.path.join(self.d, 'Root', 'Bin', 'TestApp', 'sub')
        os.makedirs(self.app_dir)
        self.exe = os.path.join(self.app_dir, 'app.exe')
        shutil.copy(sys.executable, self.exe)  # ha icone e informazioni di versione
        write(os.path.join(self.app_dir, 'data.txt'))
        self.projects = os.path.join(self.d, 'py-Software')
        self.out = os.path.join(self.d, 'out')
        os.makedirs(self.out)

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def zips(self, source):
        return [os.path.join(self.out, f) for f in os.listdir(self.out)
                if f.endswith('.zip') and f.endswith('.source.zip') == source]

    def dist_zip(self):
        (z,) = self.zips(False)
        return z

    def source_zip(self):
        (z,) = self.zips(True)
        return z

    def clear_out(self):
        for f in os.listdir(self.out):
            os.remove(os.path.join(self.out, f))

    def build(self, target, *extra):
        # --no-compile: l'exe del launcher e' simulato
        name = 'py-' + (extra[extra.index('--name') + 1] if '--name' in extra else 'TestApp')
        write(os.path.join(self.out, name + '.exe'), b'MZ finto')
        keep = [] if '--clean' in extra else ['--keep']  # --clean: solo nei test della pulizia
        extra = [e for e in extra if e != '--clean']
        return quiet(cb.main, [target, '--projects', self.projects, '--out', self.out, '--no-compile'] + keep + extra)

    def test_clean_after_zip(self):
        removed = []
        orig = cb.recycle
        cb.recycle = lambda p: (removed.append(os.path.basename(p)), os.remove(p))
        try:
            self.build(self.exe)  # progetto e zip rev1 (con --keep)
            old = sorted(os.listdir(self.out))
            ini = os.path.join(self.projects, 'py-TestApp', 'py-TestApp.ini')
            pl.IniWrite(ini, 'Version', 'Ini Revision', '2')
            work = os.path.join(REPO, 'build', 'custom', 'py-TestApp')
            os.makedirs(work, exist_ok=True)
            write(os.path.join(self.out, 'altro_programma.zip'))
            self.assertEqual(self.build(os.path.join(self.projects, 'py-TestApp'), '--clean'), 0)
        finally:
            cb.recycle = orig
        left = sorted(os.listdir(self.out))
        self.assertEqual(len(self.zips(False)), 2)  # il nuovo pacchetto e altro_programma.zip
        self.assertTrue(any('_rev2_launcher.zip' in f for f in left))
        self.assertTrue(any(f.endswith('_rev2.source.zip') for f in left))
        self.assertIn('altro_programma.zip', left)  # zip di altri programmi: non toccati
        for f in old:  # exe, INI e zip della rev1
            self.assertNotIn(f, left)
            self.assertIn(f, removed)
        self.assertFalse(os.path.isdir(work))

    def test_clean_keeps_last_source_without_new_one(self):
        orig = cb.recycle
        cb.recycle = os.remove
        try:
            self.build(self.exe)
            ini = os.path.join(self.projects, 'py-TestApp', 'py-TestApp.ini')
            pl.IniWrite(ini, 'Version', 'Ini Revision', '2')
            self.assertEqual(self.build(os.path.join(self.projects, 'py-TestApp'), '--clean', '--no-source'), 0)
        finally:
            cb.recycle = orig
        self.assertTrue(self.dist_zip().endswith('_rev2_launcher.zip'))
        self.assertTrue(self.source_zip().endswith('_rev1.source.zip'))  # ancora valido
        self.assertFalse([f for f in os.listdir(self.out) if not f.endswith('.zip')])

    def test_no_zip_keeps_exe_and_ini(self):
        self.assertEqual(self.build(self.exe, '--clean', '--no-zip'), 0)
        self.assertEqual(sorted(os.listdir(self.out)), ['py-TestApp.exe', 'py-TestApp.ini'])

    def test_recycle_missing_path(self):
        cb.recycle(os.path.join(self.d, 'manca'))  # nessun errore

    def test_create_project(self):
        self.assertEqual(self.build(self.exe), 0)
        proj = os.path.join(self.projects, 'py-TestApp')
        ini = os.path.join(proj, 'py-TestApp.ini')
        self.assertEqual(pl.IniRead(ini, 'Setup', 'AppName', ''), 'TestApp')
        self.assertEqual(pl.IniRead(ini, 'FileToRun', 'PathToExe', ''), r'$Bin$\$AppName$\sub\app.exe')
        self.assertEqual(pl.IniRead(ini, 'Version', 'Ini Revision', ''), '1')
        self.assertEqual(pl.IniRead(ini, 'Version', 'Launcher', ''), pl.PY_LAUNCH_VERSION)
        self.assertEqual(pl.IniRead(ini, 'Version', 'Software', ''), cb.exe_strings(self.exe)['ProductName'])
        self.assertTrue(pl.IniRead(ini, 'Version', 'Soft.Version', ''))
        for key, val in cb.DRAFT_OPTIONS:
            self.assertEqual(pl.IniRead(ini, 'Options', key, ''), val)
        self.assertEqual(pl.IniRead(ini, 'Options', 'RunWait', ''), 'true')  # resto del modello invariato
        with open(os.path.join(proj, 'graphics', 'x-icon.ico'), 'rb') as f:
            self.assertEqual(f.read(), ie.extract_icons(self.exe)[0])
        self.assertTrue(os.path.isfile(os.path.join(self.out, 'py-TestApp.ini')))
        build_ini = os.path.join(proj, 'build.ini')
        self.assertEqual(pl.IniRead(build_ini, 'Build', 'WithBin', ''), 'false')
        self.assertEqual(pl.IniRead(build_ini, 'Build', 'FreeGraphics', ''), 'false')
        self.assertEqual(pl.IniRead(build_ini, 'Build', 'Platform', ''), 'win64')  # python.exe

    def test_platform_from_32bit_program(self):
        write(self.exe, fake_pe(0x14c))
        self.assertEqual(self.build(self.exe), 0)
        build_ini = os.path.join(self.projects, 'py-TestApp', 'build.ini')
        self.assertEqual(pl.IniRead(build_ini, 'Build', 'Platform', ''), 'win32')
        self.assertIn('_win32_', os.path.basename(self.dist_zip()))

    def test_platform_mismatch_stops_the_build(self):
        self.build(self.exe)
        build_ini = os.path.join(self.projects, 'py-TestApp', 'build.ini')
        pl.IniWrite(build_ini, 'Build', 'Platform', 'win32')
        self.clear_out()
        self.assertEqual(self.build(self.exe), 1)
        self.assertEqual(self.zips(False), [])

    def test_existing_project_untouched(self):
        self.build(self.exe)
        ini = os.path.join(self.projects, 'py-TestApp', 'py-TestApp.ini')
        pl.IniWrite(ini, 'Version', 'Ini Revision', '7')
        self.assertEqual(self.build(self.exe), 0)
        self.assertEqual(pl.IniRead(ini, 'Version', 'Ini Revision', ''), '7')

    def test_zip_without_bin(self):
        self.build(self.exe)
        z = self.dist_zip()
        self.assertTrue(z.endswith('_win64_rev1_launcher.zip'))
        names = zipfile.ZipFile(z).namelist()
        for n in ('py-TestApp.exe', 'py-TestApp.ini', 'User/TestApp/', 'Bin/TestApp/',
                  'ReadMe/release.txt', 'ReadMe/py-Launch_license.txt'):
            self.assertIn(n, names)
        # Bin vuota salvo il txt fisso con le istruzioni
        self.assertEqual([n for n in names if n.startswith('Bin/TestApp/') and not n.endswith('/')],
                         ['Bin/TestApp/' + cb.BIN_README])
        with open(os.path.join(REPO, 'templates', 'bin_readme.txt'), 'rb') as f:
            self.assertEqual(zipfile.ZipFile(z).read('Bin/TestApp/' + cb.BIN_README), f.read())
        release = zipfile.ZipFile(z).read('ReadMe/release.txt').decode('utf-8-sig')
        self.assertIn('Bin\\TestApp\\', release)
        self.assertIn('Bin\\TestApp\\sub\\app.exe', release)  # percorso esatto dell'exe

    def test_project_bin_readme(self):
        # BinReadMe\ del progetto: istruzioni proprie in Bin al posto del txt fisso
        self.build(self.exe)
        own = os.path.join(self.projects, 'py-TestApp', 'BinReadMe')
        os.makedirs(own)
        write(os.path.join(own, 'py-TestApp_istruzioni.txt'), b'istruzioni')
        self.clear_out()
        self.assertEqual(self.build(os.path.join(self.projects, 'py-TestApp')), 0)
        z = zipfile.ZipFile(self.dist_zip())
        self.assertEqual([n for n in z.namelist() if n.startswith('Bin/TestApp/') and not n.endswith('/')],
                         ['Bin/TestApp/py-TestApp_istruzioni.txt'])
        self.assertEqual(z.read('Bin/TestApp/py-TestApp_istruzioni.txt'), b'istruzioni')

    def test_lib_next_to_bin(self):
        lib = os.path.join(self.d, 'Root', 'Lib', 'TestApp', 'dll')
        os.makedirs(lib)
        write(os.path.join(lib, 'mfc100.dll'), b'dll')
        self.assertEqual(self.build(self.exe, '--with-bin'), 0)
        names = zipfile.ZipFile(self.dist_zip()).namelist()
        self.assertIn('Lib/TestApp/dll/mfc100.dll', names)
        self.assertIn('Bin/TestApp/sub/app.exe', names)
        self.assertNotIn('Bin/TestApp/dll/mfc100.dll', names)
        self.clear_out()
        self.assertEqual(self.build(self.exe, '--no-bin'), 0)  # senza Bin niente Lib
        self.assertFalse([n for n in zipfile.ZipFile(self.dist_zip()).namelist() if n.startswith('Lib/')])

    def test_lib_option(self):
        other = os.path.join(self.d, 'altrove')
        os.makedirs(os.path.join(other, 'languages'))
        write(os.path.join(other, 'languages', 'italian.dic'), b'x')
        self.assertEqual(self.build(self.exe, '--with-bin', '--lib', other), 0)
        self.assertIn('Lib/TestApp/languages/italian.dic', zipfile.ZipFile(self.dist_zip()).namelist())
        self.clear_out()
        self.assertEqual(self.build(self.exe, '--with-bin', '--lib', os.path.join(self.d, 'manca')), 1)

    def test_exe_in_bin(self):
        info = {'app': 'Chrome', 'path_to_exe': r'$Bin$\$AppName$\Application\chrome.exe'}
        self.assertEqual(cb.exe_in_bin(info), r'Bin\Chrome\Application\chrome.exe')
        info['path_to_exe'] = r'$Java$\bin\javaw.exe'
        self.assertEqual(cb.exe_in_bin(info), '')

    def test_zip_with_bin(self):
        self.build(self.exe, '--with-bin')
        z = self.dist_zip()
        self.assertFalse(z.endswith('_launcher.zip'))
        names = zipfile.ZipFile(z).namelist()
        self.assertIn('Bin/TestApp/sub/app.exe', names)
        self.assertIn('Bin/TestApp/sub/data.txt', names)
        self.assertNotIn('Bin/TestApp/' + cb.BIN_README, names)
        ini = os.path.join(self.projects, 'py-TestApp', 'build.ini')
        self.assertEqual(pl.IniRead(ini, 'Build', 'WithBin', ''), 'true')  # ricordato nel progetto

    def test_with_bin_from_build_ini(self):
        self.build(self.exe, '--with-bin')
        proj = os.path.join(self.projects, 'py-TestApp')
        bindir = os.path.dirname(self.app_dir)
        self.clear_out()
        self.assertEqual(self.build(proj, '--bin', bindir), 0)  # WithBin=true dal build.ini
        self.assertIn('Bin/TestApp/sub/app.exe', zipfile.ZipFile(self.dist_zip()).namelist())
        self.clear_out()
        self.assertEqual(self.build(proj, '--no-bin'), 0)
        self.assertTrue(self.dist_zip().endswith('_launcher.zip'))
        self.assertEqual(self.build(proj), 1)  # WithBin=true ma manca --bin

    def test_no_source(self):
        self.assertEqual(self.build(self.exe, '--no-source'), 0)
        self.dist_zip()
        self.assertEqual(self.zips(True), [])

    def test_source_zip(self):
        self.build(self.exe)
        proj = os.path.join(self.projects, 'py-TestApp')
        os.makedirs(os.path.join(proj, 'files'))
        write(os.path.join(proj, 'files', 'x-default'), b'prefs')
        write(os.path.join(proj, 'graphics', 'x-splash.jpg'), b'jpg')
        self.clear_out()
        self.build(proj)
        z = self.source_zip()
        self.assertEqual(os.path.basename(z), 'py-TestApp_launcher_%s_rev1.source.zip' % pl.PY_LAUNCH_VERSION)
        names = zipfile.ZipFile(z).namelist()
        for n in ('py-TestApp/py-TestApp.ini', 'py-TestApp/build.ini', 'py-TestApp/files/x-default',
                  'ReadMe/release.txt', 'py-Launch/pylaunch.py', 'py-Launch/build_custom.bat',
                  'py-Launch/tools/custom_build.py', 'py-Launch/templates/bin_readme.txt'):
            self.assertIn(n, names)
        # FreeGraphics=false: icona e splash esclusi, con le istruzioni
        self.assertFalse([n for n in names if 'graphics' in n])
        self.assertIn('x-icon.ico', zipfile.ZipFile(z).read('ReadMe/release.txt').decode('utf-8-sig'))
        self.assertFalse([n for n in names if n.startswith('Bin/') or n.endswith('.exe')])
        # FreeGraphics=true: inclusi
        pl.IniWrite(os.path.join(proj, 'build.ini'), 'Build', 'FreeGraphics', 'true')
        self.clear_out()
        self.build(proj)
        names = zipfile.ZipFile(self.source_zip()).namelist()
        self.assertIn('py-TestApp/graphics/x-icon.ico', names)
        self.assertIn('py-TestApp/graphics/x-splash.jpg', names)

    RECIPE = ('[Download]\r\nVersion=4.8\r\nFpc=3.2.2\r\n; commento\r\n'
              'Url=https://downloads.sourceforge.net/project/lazarus/Lazarus%20{Version}/'
              'lazarus-{Version}-fpc-{Fpc}-win64.exe\r\n'
              'Signer=Stichting Programming Free Pascal & Lazarus Foundation\r\nExtract=inno\r\nExe=lazarus.exe\r\n')

    def download_project(self, recipe=None):
        self.build(self.exe)
        proj = os.path.join(self.projects, 'py-TestApp')
        build_ini = os.path.join(proj, 'build.ini')
        pl.IniWrite(build_ini, 'Build', 'Download', 'true')
        with open(build_ini, 'ab') as f:
            f.write((recipe or self.RECIPE).encode('utf-8'))
        return proj

    def build_with_fake_tool(self, proj):
        fake = os.path.join(self.d, 'build_app.exe')
        write(fake, b'MZ build_app')
        old = cb.build_app_exe
        cb.build_app_exe = lambda compile_ok=True: fake
        try:
            self.clear_out()
            return self.build(proj)
        finally:
            cb.build_app_exe = old

    def test_download_package(self):
        proj = self.download_project()
        self.assertEqual(self.build_with_fake_tool(proj), 0)
        z = zipfile.ZipFile(self.dist_zip())
        names = z.namelist()
        self.assertTrue(self.dist_zip().endswith('py-TestApp_4.8_win64_rev1_launcher.zip'))
        self.assertEqual(z.read('Lib/TestApp/build_app.exe'), b'MZ build_app')
        recipe = z.read('Lib/TestApp/build_app.ini').decode('utf-8')
        self.assertIn('Version=4.8', recipe)
        self.assertIn('; commento', recipe)  # la sezione cosi' com'e'
        self.assertNotIn('[Build]', recipe)
        self.assertNotIn('Bin/TestApp/' + cb.BIN_README, names)  # il programma arriva da build_app
        self.assertIn('Bin/TestApp/', names)
        release = z.read('ReadMe/release.txt').decode('utf-8-sig')
        self.assertIn('Lib\\TestApp\\build_app.exe', release)
        self.assertIn('downloads.sourceforge.net', release)
        self.assertIn('firma digitale', release)
        self.assertIn('py-Launch/build_app.py', zipfile.ZipFile(self.source_zip()).namelist())
        # Soft.Version dell'INI presa dalla ricetta
        ini = os.path.join(proj, 'py-TestApp.ini')
        self.assertEqual(pl.IniRead(ini, 'Version', 'Soft.Version', ''), '4.8')

    def test_download_recipe_errors(self):
        proj = self.download_project('[Download]\r\nVersion=1\r\nExtract=zip\r\nExe=a.exe\r\n')
        self.clear_out()
        self.assertEqual(self.build(proj), 1)  # mancano Url e Signer/Sha256
        proj = os.path.join(self.projects, 'py-TestApp')
        with open(os.path.join(proj, 'build.ini'), 'ab') as f:
            f.write(b'Url=https://x/{Nope}.zip\r\nSha256=00\r\n')
        self.assertEqual(self.build(proj), 1)  # segnaposto senza chiave

    def test_old_tool_flags_rejected(self):
        self.build(self.exe)
        proj = os.path.join(self.projects, 'py-TestApp')
        pl.IniWrite(os.path.join(proj, 'build.ini'), 'Build', 'BuildMozilla', 'true')
        self.clear_out()
        self.assertEqual(self.build(proj), 1)
    def test_launcher_sources_exist(self):
        for rel in cb.LAUNCHER_SOURCES:
            self.assertTrue(os.path.isfile(os.path.join(REPO, *rel.split('/'))), rel)

    def test_rebuild_from_project_folder(self):
        self.build(self.exe)
        proj = os.path.join(self.projects, 'py-TestApp') + '\\'
        readme = os.path.join(proj, 'ReadMe')
        os.makedirs(readme)
        write(os.path.join(readme, 'software_info_it.txt'))
        for f in os.listdir(self.out):
            os.remove(os.path.join(self.out, f))
        self.assertEqual(self.build(proj), 0)
        z = self.dist_zip()
        self.assertIn('ReadMe/software_info_it.txt', zipfile.ZipFile(z).namelist())
        # --with-bin da progetto senza --bin: errore chiaro
        self.assertEqual(self.build(proj, '--with-bin'), 1)
        bindir = os.path.dirname(self.app_dir)
        self.assertEqual(self.build(proj, '--with-bin', '--bin', bindir), 0)

    def test_options_and_errors(self):
        self.assertEqual(self.build(self.exe, '--name', 'Altro', '--no-zip'), 0)
        self.assertTrue(os.path.isdir(os.path.join(self.projects, 'py-Altro')))
        self.assertEqual(self.build(self.exe, '--name', 'Troppe', '--icon', '99'), 1)
        self.assertEqual(self.build(os.path.join(self.d, 'non-esiste.exe')), 1)
        wrong = os.path.join(self.d, 'SenzaPrefisso')
        os.makedirs(wrong)
        self.assertEqual(self.build(wrong), 1)

    def test_exe_outside_bin(self):
        other = os.path.join(self.d, 'Programmi', 'Zen')
        os.makedirs(other)
        exe = os.path.join(other, 'zen.exe')
        shutil.copy(sys.executable, exe)
        self.assertEqual(self.build(exe, '--name', 'Zen', '--no-zip'), 0)
        ini = os.path.join(self.projects, 'py-Zen', 'py-Zen.ini')
        self.assertEqual(pl.IniRead(ini, 'FileToRun', 'PathToExe', ''), r'$Bin$\$AppName$\zen.exe')


class TestBundledFiles(unittest.TestCase):
    def test_custom_splash_and_xdefault(self):
        d = tempfile.mkdtemp()
        old = getattr(sys, '_MEIPASS', None)
        try:
            self.assertIsNone(pl.bundled_custom_file('x-splash.jpg'))
            default = pl.default_splash_bytes()
            os.makedirs(os.path.join(d, 'custom'))
            with open(os.path.join(d, 'custom', 'x-splash.jpg'), 'wb') as f:
                f.write(b'splash del programma')
            sys._MEIPASS = d
            self.assertEqual(pl.default_splash_bytes(), b'splash del programma')
            self.assertIsNone(pl.bundled_custom_file('x-default'))
            os.remove(os.path.join(d, 'custom', 'x-splash.jpg'))
            self.assertEqual(pl.default_splash_bytes(), default)
        finally:
            if old is None:
                del sys._MEIPASS
            else:
                sys._MEIPASS = old
            shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
