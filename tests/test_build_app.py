# -*- coding: utf-8 -*-
"""Test di build_app.py (senza scaricare installer reali: zip ed exe locali)."""
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import build_app as ba  # noqa: E402

NO_URL = 'http://127.0.0.1:9/x.zip'
MOZILLA = '''[Build]
Download=true

[Download]
Version=162.0
Lang=it
Url=https://download-installer.cdn.mozilla.net/pub/firefox/releases/{Version}/win64/{Lang}/Firefox%20Setup%20{Version}.exe
Signer=Mozilla Corporation
Extract=mozilla
Exe=firefox.exe
DisableUpdates=true
'''
LAZARUS = '''[Download]
Version=4.8
FPC=3.2.2
Url=https://downloads.sourceforge.net/project/lazarus/Lazarus%20Windows%2064%20bits/Lazarus%20{Version}/lazarus-{Version}-fpc-{fpc}-win64.exe
Signer=Stichting Programming Free Pascal & Lazarus Foundation
Extract=inno
Exe=lazarus.exe
'''


def quiet(fn, *a, **k):
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        return fn(*a, **k)


def write(path, text='x'):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def sha(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


SEVENZIP = os.path.join(os.environ.get('ProgramFiles', r'C:\Program Files'), '7-Zip', '7z.exe')


class TestRecipe(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def recipe(self, text):
        p = os.path.join(self.d, 'build_app.ini')
        write(p, text)
        return ba.check_recipe(ba.read_ini_section(p))

    def test_urls(self):
        r = self.recipe(MOZILLA)
        self.assertEqual(ba.expand(r['url'], r),
                         'https://download-installer.cdn.mozilla.net/pub/firefox/releases/162.0/win64/it/'
                         'Firefox%20Setup%20162.0.exe')
        r = self.recipe(LAZARUS)  # segnaposto senza distinguere maiuscole
        url = ba.expand(r['url'], r)
        self.assertTrue(url.endswith('/Lazarus%204.8/lazarus-4.8-fpc-3.2.2-win64.exe'), url)
        self.assertEqual(ba.file_name(url), 'lazarus-4.8-fpc-3.2.2-win64')
        self.assertEqual(ba.file_name('https://x/a/Firefox%20Setup%20162.0.exe'), 'Firefox Setup 162.0')

    def test_errors(self):
        for text in ('[Altro]\nVersion=1\n',
                     '[Download]\nVersion=1\nUrl=https://x/a.zip\nExtract=zip\nExe=a.exe\n',  # niente firma/hash
                     '[Download]\nVersion=1\nUrl=https://x/a.zip\nExtract=msi\nExe=a.exe\nSha256=0\n',
                     '[Download]\nVersion=1\nUrl=https://x/{Nope}.zip\nExtract=zip\nExe=a.exe\nSha256=0\n'):
            with self.assertRaises(ba.BuildError) as e:
                self.recipe(text)
            self.assertEqual(e.exception.code, 1, text)
        dest = os.path.join(self.d, 'Bin', 'App')
        self.assertEqual(quiet(ba.main, ['--recipe', os.path.join(self.d, 'manca.ini'), '--dest', dest,
                                         '--no-pause']), 1)


def dacl_protected(path):
    """True se i permessi di path non ereditano dalla cartella superiore
    (SE_DACL_PROTECTED), come per le cartelle di tempfile.mkdtemp da Python 3.13."""
    import ctypes
    from ctypes import wintypes as wt
    adv = ctypes.WinDLL('advapi32')
    psd, pdacl = ctypes.c_void_p(), ctypes.c_void_p()
    err = adv.GetNamedSecurityInfoW(ctypes.c_wchar_p(path), 1, 4, None, None,
                                    ctypes.byref(pdacl), None, ctypes.byref(psd))
    if err:
        raise OSError(err, 'GetNamedSecurityInfoW', path)
    ctrl, rev = wt.WORD(), wt.DWORD()
    try:
        if not adv.GetSecurityDescriptorControl(psd, ctypes.byref(ctrl), ctypes.byref(rev)):
            raise ctypes.WinError()
    finally:
        ctypes.windll.kernel32.LocalFree(psd)
    return bool(ctrl.value & 0x1000)

class TestBuildApp(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.dest = os.path.join(self.d, 'Bin', 'App')
        self.ini = os.path.join(self.d, 'build_app.ini')

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def make_zip(self, files, name='app-1.0.zip'):
        p = os.path.join(self.d, name)
        with zipfile.ZipFile(p, 'w') as z:
            for n, data in files.items():
                z.writestr(n, data)
        return p

    def run_app(self, recipe, *extra):
        write(self.ini, recipe)
        return quiet(ba.main, ['--recipe', self.ini, '--dest', self.dest, '--no-pause'] + list(extra))

    def zip_recipe(self, archive, version='1.0', extra=''):
        return ('[Download]\nVersion=%s\nUrl=%s\nSha256=%s\nExtract=zip\nExe=app.exe\n%s'
                % (version, NO_URL, sha(archive), extra))

    def test_zip_single_folder(self):
        z = self.make_zip({'App-1.0/app.exe': 'nuovo', 'App-1.0/Plugins/p.dll': 'p'})
        write(os.path.join(self.dest, 'vecchio.dll'))
        self.assertEqual(self.run_app(self.zip_recipe(z), '--installer', z), 0)
        self.assertTrue(os.path.isfile(os.path.join(self.dest, 'Plugins', 'p.dll')))
        self.assertFalse(os.path.exists(os.path.join(self.dest, 'vecchio.dll')))  # sostituita, non mescolata
        self.assertFalse(os.path.exists(self.dest + '.old'))
        self.assertEqual(ba.installed(self.dest), NO_URL)
        self.assertEqual(sorted(os.listdir(os.path.dirname(self.dest))), ['App'])  # lavoro rimosso
        # gia' presente: esce 0 senza toccare nulla (e senza scaricare)
        self.assertEqual(self.run_app(self.zip_recipe(z)), 0)
        # ricetta con un'altra versione e un altro URL: prova a scaricare, codice 2, Bin intatta
        other = self.zip_recipe(z, '2.0').replace(NO_URL, 'http://127.0.0.1:9/y.zip')
        self.assertEqual(self.run_app(other), 2)
        self.assertEqual(ba.installed(self.dest), NO_URL)

    def test_zip_root_and_subdir(self):
        z = self.make_zip({'app.exe': 'a', 'lib/x.dll': 'x'})
        self.assertEqual(self.run_app(self.zip_recipe(z), '--installer', z), 0)
        self.assertTrue(os.path.isfile(os.path.join(self.dest, 'lib', 'x.dll')))
        z = self.make_zip({'pkg/bin/app.exe': 'a', 'pkg/doc.txt': 'd'}, 'b.zip')
        self.assertEqual(self.run_app(self.zip_recipe(z, extra='SubDir=pkg\\bin\n'), '--installer', z, '--force'), 0)
        self.assertEqual(sorted(os.listdir(self.dest)), sorted(['app.exe', ba.MARKER]))

    def test_zip_unsafe_path(self):
        z = self.make_zip({'../fuori.exe': 'x', 'app.exe': 'a'})
        self.assertEqual(self.run_app(self.zip_recipe(z), '--installer', z), 4)
        self.assertFalse(os.path.exists(self.dest))

    @unittest.skipUnless(os.path.isfile(SEVENZIP), '7-Zip non installato')
    def test_7z_single_folder(self):
        src = os.path.join(self.d, 'src', 'App-1.0', 'bin')
        os.makedirs(src)
        write(os.path.join(src, 'app.exe'), 'a')
        archive = os.path.join(self.d, 'app-1.0.7z')
        import subprocess
        subprocess.run([SEVENZIP, 'a', '-bso0', archive, os.path.join(self.d, 'src', 'App-1.0')], check=True)
        recipe = ('[Download]\nVersion=1.0\nUrl=%s\nSha256=%s\nExtract=7z\nExe=bin\\app.exe\n'
                  % (NO_URL, sha(archive)))
        self.assertEqual(self.run_app(recipe, '--installer', archive, '--sevenzip', SEVENZIP), 0)
        self.assertTrue(os.path.isfile(os.path.join(self.dest, 'bin', 'app.exe')))
        self.assertEqual(self.run_app(recipe, '--installer', archive, '--force',
                                      '--sevenzip', os.path.join(self.d, 'manca.exe')), 1)

    @unittest.skipUnless(os.path.isfile(SEVENZIP), '7-Zip non installato')
    def test_mozilla_extracted_not_run(self):
        """Extract=mozilla: 7-Zip estrae core dall'installer, che non viene
        avviato (Firefox 162.0.1 con /ExtractDir installava in Program Files)."""
        src = os.path.join(self.d, 'src')
        write(os.path.join(src, 'core', 'firefox.exe'), 'f')
        write(os.path.join(src, 'setup.exe'), 's')
        archive = os.path.join(self.d, 'Firefox Setup 1.0.7z')
        import subprocess
        subprocess.run([SEVENZIP, 'a', '-bso0', archive, os.path.join(src, '*')], check=True)
        installer = os.path.join(self.d, 'Firefox Setup 1.0.exe')
        os.replace(archive, installer)          # non eseguibile: avviarlo darebbe errore
        recipe = ('[Download]\nVersion=1.0\nUrl=%s\nSha256=%s\nExtract=mozilla\nExe=firefox.exe\n'
                  % (NO_URL, sha(installer)))
        self.assertEqual(self.run_app(recipe, '--installer', installer, '--sevenzip', SEVENZIP), 0)
        self.assertTrue(os.path.isfile(os.path.join(self.dest, 'firefox.exe')))
        self.assertFalse(os.path.exists(os.path.join(self.dest, 'setup.exe')))

    def test_innounp(self):
        tool = os.path.join(self.d, 'innounp.bat')
        write(tool, '@"%s" "%s" %%*\r\n' % (sys.executable, os.path.join(HERE, 'fake_innounp.py')))
        setup = os.path.join(self.d, 'setup.exe')
        write(setup, 'MZ')
        recipe = ('[Download]\nVersion=1\nUrl=%s\nSha256=%s\nExtract=innounp\nExe=bin\\app.exe\n'
                  % (NO_URL, sha(setup)))
        self.assertEqual(self.run_app(recipe, '--installer', setup, '--innounp', tool), 0)
        with open(os.path.join(self.dest, 'bin', 'app.exe')) as f:
            self.assertEqual(f.read(), 'x64')  # la copia ,2 del componente x64
        self.assertTrue(os.path.isfile(os.path.join(self.dest, 'share', 'it.mo')))
        self.assertTrue(os.path.isfile(os.path.join(self.dest, 'share', 'de.mo')))
        self.assertFalse(os.path.exists(os.path.join(self.dest, 'arm.dll')))
        self.assertFalse(os.path.exists(os.path.join(self.dest, 'commentato')))
        # Components espliciti: solo l'italiano
        only_it = recipe + 'Components=appx64 loc\\it\n'
        self.assertEqual(self.run_app(only_it, '--installer', setup, '--innounp', tool, '--force'), 0)
        self.assertTrue(os.path.isfile(os.path.join(self.dest, 'share', 'it.mo')))
        self.assertFalse(os.path.exists(os.path.join(self.dest, 'share', 'de.mo')))
        bad = recipe + 'Components=appx64 manca\n'
        self.assertEqual(self.run_app(bad, '--installer', setup, '--innounp', tool, '--force'), 1)

    def test_components_match(self):
        self.assertTrue(ba.components_match('appX64 or appARM64', ['appx64']))
        self.assertFalse(ba.components_match('appARM64', ['appx64']))
        self.assertTrue(ba.components_match('loc', ['loc\\it']))
        self.assertTrue(ba.components_match('loc\\it', ['loc']))
        self.assertFalse(ba.components_match('loc\\de', ['loc\\it']))
        self.assertTrue(ba.components_match('not (a and b)', ['a']))

    def test_exe(self):
        src = os.path.join(self.d, 'tool.exe')
        write(src, 'MZ')
        recipe = '[Download]\nVersion=1\nUrl=%s\nSha256=%s\nExtract=exe\nExe=bin\\tool.exe\n' % (NO_URL, sha(src))
        self.assertEqual(self.run_app(recipe, '--installer', src), 0)
        self.assertTrue(os.path.isfile(os.path.join(self.dest, 'bin', 'tool.exe')))

    def test_hash_and_signature(self):
        z = self.make_zip({'app.exe': 'a'})
        bad = self.zip_recipe(z).replace(sha(z), '0' * 64)
        self.assertEqual(self.run_app(bad, '--installer', z), 3)
        self.assertFalse(os.path.exists(self.dest))
        # firmatario atteso: un file non firmato e python.exe (firmato da altri) sono rifiutati
        signed = self.zip_recipe(z).replace('Sha256=' + sha(z), 'Signer=Mozilla Corporation')
        self.assertEqual(self.run_app(signed, '--installer', z), 3)
        self.assertNotEqual(ba.signer_of(sys.executable), 'Mozilla Corporation')
        self.assertIsNone(ba.signer_of(z))

    def test_extract_error_keeps_bin(self):
        z = self.make_zip({'altro.exe': 'a'})  # manca app.exe
        write(os.path.join(self.dest, 'app.exe'), 'vecchio')
        self.assertEqual(self.run_app(self.zip_recipe(z), '--installer', z), 4)
        with open(os.path.join(self.dest, 'app.exe'), encoding='utf-8') as f:
            self.assertEqual(f.read(), 'vecchio')

    def test_permissions_inherited(self):
        # la cartella del programma eredita i permessi di Bin (non quelli
        # riservati di tempfile.mkdtemp, che la renderebbero illeggibile)
        z = self.make_zip({'app.exe': 'a', 'lib/x.dll': 'x'})
        self.assertEqual(self.run_app(self.zip_recipe(z), '--installer', z), 0)
        for p in (self.dest, os.path.join(self.dest, 'lib'), os.path.join(self.dest, 'lib', 'x.dll'),
                  os.path.join(self.dest, ba.MARKER)):
            self.assertFalse(dacl_protected(p), p)
        work = ba.make_workdir(self.d)
        self.assertFalse(dacl_protected(work))
        self.assertTrue(os.path.basename(work).startswith('build_app_'))
        if sys.version_info >= (3, 13):  # il controllo riconosce davvero il caso di mkdtemp
            self.assertTrue(dacl_protected(tempfile.mkdtemp(dir=self.d)))

    def test_old_markers(self):
        # cartella di build_lazarus 1.1: stesso installer, nulla da fare
        write(os.path.join(self.dest, 'lazarus.exe'))
        write(os.path.join(self.dest, 'py-PenPack_build_lazarus.txt'), 'lazarus-4.8-fpc-3.2.2-win64\n')
        self.assertEqual(self.run_app(LAZARUS), 0)
        # cartella di build_app 1.0.x (py-Launcher 1.2): segno con il vecchio nome
        os.remove(os.path.join(self.dest, 'py-PenPack_build_lazarus.txt'))
        write(os.path.join(self.dest, 'py-PenPack_build_app.txt'), 'lazarus-4.8-fpc-3.2.2-win64\n')
        self.assertEqual(self.run_app(LAZARUS), 0)
        self.assertFalse(os.path.exists(os.path.join(self.dest, ba.MARKER)))
        # cartella di build_mozilla 1.1 (senza segno): vale la versione dell'exe
        moz = os.path.join(self.d, 'Bin', 'Firefox')
        os.makedirs(moz)
        shutil.copy(sys.executable, os.path.join(moz, 'firefox.exe'))
        ver = ba.product_version(os.path.join(moz, 'firefox.exe'))
        write(self.ini, MOZILLA.replace('162.0', ver))
        self.assertEqual(quiet(ba.main, ['--recipe', self.ini, '--dest', moz, '--no-pause']), 0)

    def test_disable_updates(self):
        app = os.path.join(self.d, 'core')
        os.makedirs(app)
        ba.disable_updates(app, {'extract': 'mozilla', 'disableupdates': 'true'})
        with open(os.path.join(app, 'distribution', 'policies.json'), encoding='utf-8') as f:
            self.assertEqual(json.load(f), {'policies': {'DisableAppUpdate': True}})
        other = os.path.join(self.d, 'other')
        os.makedirs(other)
        quiet(ba.disable_updates, other, {'extract': 'zip', 'disableupdates': 'true'})
        ba.disable_updates(other, {'extract': 'mozilla'})
        self.assertEqual(os.listdir(other), [])

    def test_innoextract(self):
        tool = os.path.join(self.d, 'innoextract.exe')
        write(tool)
        self.assertEqual(ba.get_innoextract(tool, self.d), tool)
        with self.assertRaises(ba.BuildError) as e:
            ba.get_innoextract(os.path.join(self.d, 'manca.exe'), self.d)
        self.assertEqual(e.exception.code, 1)
        self.assertEqual(len(ba.INNOEXTRACT_SHA256), 64)


if __name__ == '__main__':
    unittest.main()
