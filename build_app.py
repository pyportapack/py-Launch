# -*- coding: utf-8 -*-
# ==============================================================================
#            build_app 1.0.1 - prepara un programma da una ricetta (py-PortaPack)
# ==============================================================================
"""Scarica il programma dal sito ufficiale, ne verifica la firma digitale o
l'hash e ne estrae i file nella cartella del programma (Bin\\<Nome>), senza
installare nulla. Il programma non e' nel pacchetto: lo scarica l'utente al
primo avvio del launcher. Sostituisce build_mozilla e build_lazarus (1.1).

Cosa scaricare e come estrarlo lo dice la ricetta, la sezione [Download] di
build_app.ini (accanto a build_app.exe; nel progetto sta in build.ini):

    [Download]
    Version=162.0
    Lang=it
    Url=https://download-installer.cdn.mozilla.net/pub/firefox/releases/{Version}/win64/{Lang}/Firefox%20Setup%20{Version}.exe
    Signer=Mozilla Corporation
    Extract=mozilla
    Exe=firefox.exe
    DisableUpdates=true

Chiavi:
  Version         versione da scaricare (obbligatoria)
  Url             indirizzo; {Chiave} viene sostituito con il valore di una
                  chiave qualsiasi della sezione (obbligatoria)
  Signer          firmatario Authenticode atteso dell'installer
  Sha256          hash SHA-256 atteso del file scaricato
                  (almeno uno tra Signer e Sha256)
  Extract         mozilla  installer Mozilla (/ExtractDir), cartella core
                  inno     installer Inno Setup (innoextract), cartella app
                  zip      archivio zip; se tutto sta in una cartella, quella
                  7z       archivio 7z (7zr.exe di 7-Zip), come zip
                  innounp  installer Inno Setup anche 7.x (innounp): solo i
                           file dei componenti scelti, con i nomi finali
  Arch            con Extract=innounp: x64 (predefinita), x86 o arm64; scarta
                  i componenti con CheckArch di un'altra architettura
  Components      con Extract=innounp: componenti da prendere, separati da
                  spazi (per esempio gimpx64 depsx64 loc\\it); predefiniti
                  quelli del tipo "full" per Arch
                  exe      file singolo, copiato come Exe
  SubDir          cartella da prendere dentro l'estrazione (al posto di quella
                  predefinita del modulo)
  Exe             eseguibile del programma, relativo a Bin\\<Nome> (obbligatorio)
  DisableUpdates  true: disattiva l'aggiornamento automatico (Mozilla:
                  distribution\\policies.json)
  Name            nome da mostrare (predefinito: la cartella di --dest)

Uso (di solito da [FirstRunOperations] dell'INI del launcher):

    build_app.exe --dest <Bin\\Nome>

Opzioni:
  --recipe FILE      ricetta (predefinita build_app.ini accanto a build_app)
  --dest DIR         cartella del programma (Bin\\<Nome>)
  --url URL          scarica da questo indirizzo invece di quello della ricetta
  --installer FILE   usa un file gia' scaricato
  --innoextract EXE  usa questo innoextract.exe (Extract=inno)
  --sevenzip EXE     usa questo 7zr.exe o 7z.exe (Extract=7z)
  --innounp EXE      usa questo innounp.exe (Extract=innounp)
  --force            riscarica anche se la versione e' gia' presente
  --no-pause         in caso di errore non attende Invio

La versione installata e' scritta in Bin\\<Nome>\\py-PortaPack_build_app.txt: se
coincide con la ricetta non viene scaricato nulla (riconosce anche le cartelle
preparate da build_mozilla e build_lazarus).

Codici di uscita: 0 ok (anche se la versione era gia' presente), 1 uso o
ricetta, 2 download, 3 firma o hash non validi, 4 estrazione, 5 sostituzione di Bin.
"""
from __future__ import annotations

import argparse
import configparser
import ctypes
import ctypes.wintypes as wt
import hashlib
import json
import ntpath
import os
import re
import shutil
import subprocess
import sys
import uuid
import urllib.parse
import urllib.request
import zipfile

VERSION = '1.0.1'
USER_AGENT = 'py-PortaPack-build_app/' + VERSION
RECIPE = 'build_app.ini'
SECTION = 'Download'
MARKER = 'py-PortaPack_build_app.txt'
# segni lasciati da build_mozilla/build_lazarus 1.1 (prima riga: nome dell'installer)
OLD_MARKERS = ('py-PenPack_build_app.txt', 'py-PenPack_build_lazarus.txt')
INNOEXTRACT_URL = 'https://github.com/dscharrer/innoextract/releases/download/1.9/innoextract-1.9-windows.zip'
INNOEXTRACT_SHA256 = '6989342c9b026a00a72a38f23b62a8e6a22cc5de69805cf47d68ac2fec993065'
SEVENZIP_URL = 'https://github.com/ip7z/7zip/releases/download/26.06/7zr.exe'
SEVENZIP_SHA256 = 'e80db2dad715a6c5adabe292d31ed54e11f4e9b99ca349827b50573b175891bc'
INNOUNP_URL = 'https://github.com/jrathlev/InnoUnpacker-Windows-GUI/releases/download/ui_2_2_14/innounp-2.zip'
INNOUNP_SHA256 = '078ddb005aa17e669f0b5545980bff92200f7401418174172dca0d75f9e5d8f0'
REQUIRED = ('version', 'url', 'extract', 'exe')


class BuildError(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


# --- Ricetta --------------------------------------------------------------------

def here():
    return os.path.dirname(os.path.abspath(sys.executable if getattr(sys, 'frozen', False) else __file__))


def read_ini_section(path, section=SECTION):
    """Chiavi della sezione (nomi in minuscolo), in ordine; {} se manca."""
    cp = configparser.RawConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    for enc in ('utf-8-sig', 'mbcs'):
        try:
            with open(path, encoding=enc) as f:
                cp.read_file(f)
            break
        except UnicodeDecodeError:
            cp = configparser.RawConfigParser(strict=False, interpolation=None)
            cp.optionxform = str
        except OSError as e:
            raise BuildError(1, 'ricetta non leggibile: "%s" (%s)' % (path, e))
        except configparser.Error as e:
            raise BuildError(1, 'ricetta non valida: "%s" (%s)' % (path, e))
    for name in cp.sections():
        if name.lower() == section.lower():
            return {k.lower(): v.strip() for k, v in cp.items(name)}
    return {}


def check_recipe(recipe, where=''):
    """Errore se mancano chiavi obbligatorie o un modo di estrazione noto."""
    missing = [k for k in REQUIRED if not recipe.get(k)]
    if not (recipe.get('signer') or recipe.get('sha256')):
        missing.append('signer o sha256')
    if missing:
        raise BuildError(1, 'ricetta incompleta%s: manca %s' % (where, ', '.join(missing)))
    if recipe['extract'].lower() not in EXTRACTORS:
        raise BuildError(1, 'Extract=%s non previsto%s (valori: %s)'
                         % (recipe['extract'], where, ', '.join(sorted(EXTRACTORS))))
    expand(recipe['url'], recipe)
    return recipe


def expand(text, recipe):
    """Sostituisce {Chiave} con il valore della chiave (senza distinguere maiuscole)."""
    def sub(m):
        key = m.group(1).lower()
        if key not in recipe or key == 'url':
            raise BuildError(1, 'segnaposto {%s} senza chiave corrispondente nella ricetta' % m.group(1))
        return recipe[key]
    return re.sub(r'\{(\w+)\}', sub, text)


def flag(recipe, key):
    return recipe.get(key, '').strip().lower() in ('1', 'true', 'yes', 'si')


def file_name(url):
    """Nome del file nell'URL, senza %20 e senza estensione."""
    base = urllib.parse.unquote(urllib.parse.urlsplit(url).path.rstrip('/').rsplit('/', 1)[-1])
    return os.path.splitext(base)[0] or 'download'


# --- Versione dell'exe gia' presente --------------------------------------------

_ver = ctypes.WinDLL('version')
_ver.GetFileVersionInfoSizeW.argtypes = [wt.LPCWSTR, ctypes.c_void_p]
_ver.GetFileVersionInfoW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, ctypes.c_void_p]
_ver.VerQueryValueW.argtypes = [ctypes.c_void_p, wt.LPCWSTR, ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(wt.UINT)]


def product_version(path):
    """ProductVersion dell'exe ('' se manca o non leggibile)."""
    size = _ver.GetFileVersionInfoSizeW(path, None)
    if not size:
        return ''
    buf = ctypes.create_string_buffer(size)
    if not _ver.GetFileVersionInfoW(path, 0, size, buf):
        return ''
    ptr, ln = ctypes.c_void_p(), wt.UINT()
    if not _ver.VerQueryValueW(buf, '\\VarFileInfo\\Translation', ctypes.byref(ptr), ctypes.byref(ln)) or not ln.value:
        return ''
    arr = ctypes.cast(ptr, ctypes.POINTER(wt.WORD * (ln.value // 2))).contents
    for i in range(0, len(arr) - 1, 2):
        key = '\\StringFileInfo\\%04x%04x\\ProductVersion' % (arr[i], arr[i + 1])
        if _ver.VerQueryValueW(buf, key, ctypes.byref(ptr), ctypes.byref(ln)) and ln.value:
            return ctypes.wstring_at(ptr, ln.value).rstrip('\0').strip()
    return ''


def installed(dest):
    """Prima riga del segno lasciato nella cartella ('' se non c'e')."""
    for name in (MARKER,) + OLD_MARKERS:
        try:
            with open(os.path.join(dest, name), encoding='utf-8') as f:
                return f.readline().strip()
        except OSError:
            pass
    return ''


def is_current(dest, recipe, url):
    """True se Bin\\<Nome> contiene gia' cio' che la ricetta scaricherebbe."""
    mark = installed(dest)
    if mark:
        return mark in (url, file_name(url))
    # cartelle di build_mozilla 1.1 (senza segno): vale la versione dell'exe
    exe = os.path.join(dest, recipe['exe'])
    return os.path.isfile(exe) and product_version(exe) == recipe['version']


# --- Firma digitale (WinVerifyTrust) e hash -------------------------------------

class GUID(ctypes.Structure):
    _fields_ = [('Data1', wt.DWORD), ('Data2', wt.WORD), ('Data3', wt.WORD), ('Data4', ctypes.c_ubyte * 8)]


WINTRUST_ACTION_GENERIC_VERIFY_V2 = GUID(0x00AAC56B, 0xCD44, 0x11D0,
                                         (ctypes.c_ubyte * 8)(0x8C, 0xC2, 0x00, 0xC0, 0x4F, 0xC2, 0x95, 0xEE))


class WINTRUST_FILE_INFO(ctypes.Structure):
    _fields_ = [('cbStruct', wt.DWORD), ('pcwszFilePath', wt.LPCWSTR), ('hFile', wt.HANDLE),
                ('pgKnownSubject', ctypes.c_void_p)]


class WINTRUST_DATA(ctypes.Structure):
    _fields_ = [('cbStruct', wt.DWORD), ('pPolicyCallbackData', ctypes.c_void_p),
                ('pSIPClientData', ctypes.c_void_p), ('dwUIChoice', wt.DWORD),
                ('fdwRevocationChecks', wt.DWORD), ('dwUnionChoice', wt.DWORD),
                ('pFile', ctypes.POINTER(WINTRUST_FILE_INFO)), ('dwStateAction', wt.DWORD),
                ('hWVTStateData', wt.HANDLE), ('pwszURLReference', wt.LPCWSTR),
                ('dwProvFlags', wt.DWORD), ('dwUIContext', wt.DWORD),
                ('pSignatureSettings', ctypes.c_void_p)]


class CRYPT_PROVIDER_CERT(ctypes.Structure):  # solo l'inizio della struttura
    _fields_ = [('cbStruct', wt.DWORD), ('pCert', ctypes.c_void_p)]


_wt = ctypes.WinDLL('wintrust')
_wt.WinVerifyTrust.argtypes = [wt.HWND, ctypes.POINTER(GUID), ctypes.c_void_p]
_wt.WinVerifyTrust.restype = ctypes.c_long
_wt.WTHelperProvDataFromStateData.argtypes = [wt.HANDLE]
_wt.WTHelperProvDataFromStateData.restype = ctypes.c_void_p
_wt.WTHelperGetProvSignerFromChain.argtypes = [ctypes.c_void_p, wt.DWORD, wt.BOOL, wt.DWORD]
_wt.WTHelperGetProvSignerFromChain.restype = ctypes.c_void_p
_wt.WTHelperGetProvCertFromChain.argtypes = [ctypes.c_void_p, wt.DWORD]
_wt.WTHelperGetProvCertFromChain.restype = ctypes.POINTER(CRYPT_PROVIDER_CERT)
_c32 = ctypes.WinDLL('crypt32')
_c32.CertGetNameStringW.argtypes = [ctypes.c_void_p, wt.DWORD, wt.DWORD, ctypes.c_void_p, wt.LPWSTR, wt.DWORD]
_c32.CertGetNameStringW.restype = wt.DWORD

WTD_UI_NONE, WTD_REVOKE_NONE, WTD_CHOICE_FILE = 2, 0, 1
WTD_STATEACTION_VERIFY, WTD_STATEACTION_CLOSE = 1, 2
CERT_NAME_SIMPLE_DISPLAY_TYPE = 4


def signer_of(path):
    """Nome del firmatario se la firma Authenticode e' valida, altrimenti None."""
    info = WINTRUST_FILE_INFO(ctypes.sizeof(WINTRUST_FILE_INFO), os.path.abspath(path), None, None)
    data = WINTRUST_DATA()
    data.cbStruct = ctypes.sizeof(WINTRUST_DATA)
    data.dwUIChoice = WTD_UI_NONE
    data.fdwRevocationChecks = WTD_REVOKE_NONE
    data.dwUnionChoice = WTD_CHOICE_FILE
    data.pFile = ctypes.pointer(info)
    data.dwStateAction = WTD_STATEACTION_VERIFY
    action = GUID.from_buffer_copy(WINTRUST_ACTION_GENERIC_VERIFY_V2)
    try:
        if _wt.WinVerifyTrust(None, ctypes.byref(action), ctypes.byref(data)) != 0:
            return None
        prov = _wt.WTHelperProvDataFromStateData(data.hWVTStateData)
        sgnr = _wt.WTHelperGetProvSignerFromChain(prov, 0, False, 0) if prov else None
        cert = _wt.WTHelperGetProvCertFromChain(sgnr, 0) if sgnr else None
        if not cert:
            return None
        buf = ctypes.create_unicode_buffer(256)
        _c32.CertGetNameStringW(cert.contents.pCert, CERT_NAME_SIMPLE_DISPLAY_TYPE, 0, None, buf, 256)
        return buf.value
    finally:
        data.dwStateAction = WTD_STATEACTION_CLOSE
        _wt.WinVerifyTrust(None, ctypes.byref(action), ctypes.byref(data))


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def verify(path, recipe):
    """Controlla firma e/o hash indicati dalla ricetta."""
    want = recipe.get('sha256', '').lower()
    if want:
        if sha256(path) != want:
            raise BuildError(3, 'hash SHA-256 non valido: "%s"' % path)
        print('Hash SHA-256 verificato.')
    signer = recipe.get('signer')
    if signer:
        who = signer_of(path)
        if who != signer:
            raise BuildError(3, 'firma digitale non valida o non di %s: "%s" (firmatario: %s)'
                             % (signer, path, who or 'nessuno'))
        print('Firma digitale valida: %s.' % who)


# --- Download -------------------------------------------------------------------

def download(url, path):
    print('Scarico %s' % url)
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(path, 'wb') as f:
            total = int(r.headers.get('Content-Length') or 0)
            done, last = 0, -1
            while True:
                block = r.read(1 << 20)
                if not block:
                    break
                f.write(block)
                done += len(block)
                if total:
                    pct = done * 100 // total
                    if pct != last:
                        print('\r  %3d%%  %d/%d MB' % (pct, done >> 20, total >> 20), end='', flush=True)
                        last = pct
            print()
            if total and done != total:
                raise BuildError(2, 'download incompleto (%d di %d byte)' % (done, total))
    except OSError as e:
        raise BuildError(2, 'download non riuscito: %s' % e)


# --- Moduli di estrazione: (file scaricato, cartella di lavoro, opzioni) -> cartella

def extract_mozilla(installer, workdir, recipe, opts):
    """Installer Mozilla: /ExtractDir estrae senza installare; i file sono in core."""
    print('Estraggo i file del programma...')
    try:
        code = subprocess.run([installer, '/ExtractDir=' + workdir]).returncode
    except OSError as e:
        raise BuildError(4, 'avvio dell\'installer non riuscito: %s' % e)
    if code != 0:
        raise BuildError(4, 'estrazione non riuscita (codice %s)' % code)
    return pick(workdir, recipe, 'core')


def get_innoextract(path, work):
    """innoextract.exe: quello indicato, quello accanto a build_app, oppure
    scaricato da GitHub e verificato con l'hash."""
    if path:
        if not os.path.isfile(path):
            raise BuildError(1, 'innoextract non trovato: "%s"' % path)
        return path
    local = os.path.join(here(), 'innoextract.exe')
    if os.path.isfile(local):
        return local
    zpath = os.path.join(work, 'innoextract.zip')
    download(INNOEXTRACT_URL, zpath)
    if sha256(zpath) != INNOEXTRACT_SHA256:
        raise BuildError(3, 'hash SHA-256 di innoextract non valido: "%s"' % zpath)
    print('innoextract verificato (SHA-256).')
    out = os.path.join(work, 'innoextract')
    with zipfile.ZipFile(zpath) as z:
        names = [n for n in z.namelist() if n.lower().endswith('innoextract.exe')]
        if not names:
            raise BuildError(4, 'innoextract.exe non trovato nello zip')
        z.extract(names[0], out)
    return os.path.join(out, *names[0].split('/'))


def extract_inno(installer, workdir, recipe, opts):
    """Installer Inno Setup: innoextract (https://constexpr.org/innoextract/,
    licenza zlib) estrae senza installare; i file sono in app."""
    tool = get_innoextract(opts.get('innoextract'), os.path.dirname(workdir))
    print('Estraggo i file del programma (qualche minuto)...')
    os.makedirs(workdir, exist_ok=True)
    try:
        code = subprocess.run([tool, '--silent', '--output-dir', workdir, installer]).returncode
    except OSError as e:
        raise BuildError(4, 'avvio di innoextract non riuscito: %s' % e)
    if code != 0:
        raise BuildError(4, 'estrazione non riuscita (codice %s)' % code)
    return pick(workdir, recipe, 'app')


def extract_zip(archive, workdir, recipe, opts):
    """Archivio zip; se il contenuto sta tutto in una cartella si prende quella."""
    print('Estraggo i file del programma...')
    try:
        with zipfile.ZipFile(archive) as z:
            for n in z.namelist():
                p = os.path.normpath(n)
                if os.path.isabs(p) or p.startswith('..'):
                    raise BuildError(4, 'percorso non valido nello zip: "%s"' % n)
            z.extractall(workdir)
    except zipfile.BadZipFile as e:
        raise BuildError(4, 'zip non valido: %s' % e)
    return single_folder(workdir, recipe)


def get_sevenzip(path, work):
    """7zr.exe: quello indicato, quello accanto a build_app, oppure scaricato
    dalle release ufficiali di 7-Zip e verificato con l'hash."""
    if path:
        if not os.path.isfile(path):
            raise BuildError(1, '7-Zip non trovato: "%s"' % path)
        return path
    local = os.path.join(here(), '7zr.exe')
    if os.path.isfile(local):
        return local
    exe = os.path.join(work, '7zr.exe')
    download(SEVENZIP_URL, exe)
    if sha256(exe) != SEVENZIP_SHA256:
        raise BuildError(3, 'hash SHA-256 di 7zr.exe non valido: "%s"' % exe)
    print('7zr.exe verificato (SHA-256).')
    return exe


def single_folder(workdir, recipe):
    """SubDir, oppure l'unica cartella se il contenuto sta tutto li'."""
    if recipe.get('subdir'):
        return pick(workdir, recipe, '')
    items = os.listdir(workdir)
    if len(items) == 1 and os.path.isdir(os.path.join(workdir, items[0])):
        return os.path.join(workdir, items[0])
    return workdir


def extract_7z(archive, workdir, recipe, opts):
    """Archivio 7z (per esempio Audacity 4.x): 7-Zip (https://7-zip.org/,
    licenza LGPL) estrae nella cartella di lavoro; come zip."""
    tool = get_sevenzip(opts.get('sevenzip'), os.path.dirname(workdir))
    print('Estraggo i file del programma...')
    os.makedirs(workdir, exist_ok=True)
    try:
        listing = subprocess.run([tool, 'l', '-slt', '-ba', archive], capture_output=True, text=True,
                                 encoding='utf-8', errors='replace')
    except OSError as e:
        raise BuildError(4, 'avvio di 7-Zip non riuscito: %s' % e)
    for line in listing.stdout.splitlines():
        if line.startswith('Path = '):
            p = os.path.normpath(line[7:])
            if os.path.isabs(p) or p.startswith('..'):
                raise BuildError(4, 'percorso non valido nel 7z: "%s"' % line[7:])
    code = subprocess.run([tool, 'x', '-y', '-bso0', '-bsp0', '-o' + workdir, archive]).returncode
    if code != 0:
        raise BuildError(4, 'estrazione non riuscita (codice %s)' % code)
    return single_folder(workdir, recipe)


def get_innounp(path, work):
    """innounp.exe: quello indicato, quello accanto a build_app, oppure
    scaricato da GitHub e verificato con l'hash."""
    if path:
        if not os.path.isfile(path):
            raise BuildError(1, 'innounp non trovato: "%s"' % path)
        return path
    local = os.path.join(here(), 'innounp.exe')
    if os.path.isfile(local):
        return local
    zpath = os.path.join(work, 'innounp.zip')
    download(INNOUNP_URL, zpath)
    if sha256(zpath) != INNOUNP_SHA256:
        raise BuildError(3, 'hash SHA-256 di innounp non valido: "%s"' % zpath)
    print('innounp verificato (SHA-256).')
    out = os.path.join(work, 'innounp')
    with zipfile.ZipFile(zpath) as z:
        names = [n for n in z.namelist() if n.lower().endswith('innounp.exe')]
        if not names:
            raise BuildError(4, 'innounp.exe non trovato nello zip')
        z.extract(names[0], out)
    return os.path.join(out, *names[0].split('/'))


def iss_entries(text, section):
    """Righe di una sezione dello script Inno: dizionari {parametro: valore}
    (nomi in minuscolo); le righe commentate sono saltate."""
    out, inside = [], False
    for line in text.splitlines():
        line = line.strip()
        if line.startswith('['):
            inside = line.lower() == '[%s]' % section.lower()
            continue
        if not inside or not line or line.startswith(';'):
            continue
        entry = {}
        for m in re.finditer(r'(\w+):\s*("(?:[^"]|"")*"|[^;]*)', line):
            val = m.group(2).strip()
            if val.startswith('"') and val.endswith('"'):
                val = val[1:-1].replace('""', '"')
            entry[m.group(1).lower()] = val
        out.append(entry)
    return out


def components_match(expr, chosen):
    """Valuta un'espressione Components: (nomi, and, or, not, parentesi).
    Un componente vale anche se e' scelto un suo padre o un suo figlio."""
    tokens = re.findall(r'\(|\)|[^\s()]+', expr.lower())
    pos = [0]

    def selected(name):
        return any(c == name or name.startswith(c + '\\') or c.startswith(name + '\\') for c in chosen)

    def atom():
        tok = tokens[pos[0]]
        pos[0] += 1
        if tok == 'not':
            return not atom()
        if tok == '(':
            val = orexpr()
            pos[0] += 1
            return val
        return selected(tok)

    def andexpr():
        val = atom()
        while pos[0] < len(tokens) and tokens[pos[0]] == 'and':
            pos[0] += 1
            val = atom() and val
        return val

    def orexpr():
        val = andexpr()
        while pos[0] < len(tokens) and tokens[pos[0]] == 'or':
            pos[0] += 1
            val = andexpr() or val
        return val

    try:
        return orexpr()
    except IndexError:
        raise BuildError(4, 'espressione Components non valida: "%s"' % expr)


def chosen_components(script, recipe):
    """Componenti da prendere: Components della ricetta, altrimenti quelli
    del tipo "full" che non chiedono un'altra architettura."""
    arch = recipe.get('arch', 'x64').strip().lower() or 'x64'
    comps = iss_entries(script, 'Components')
    names = {c.get('name', '').lower() for c in comps}
    if recipe.get('components'):
        chosen = recipe['components'].lower().replace(',', ' ').split()
        unknown = [c for c in chosen if c not in names]
        if unknown:
            raise BuildError(1, 'componenti non presenti nel setup: %s (disponibili: %s)'
                             % (', '.join(unknown), ', '.join(sorted(names))))
        return chosen
    chosen = []
    for c in comps:
        other = re.search(r"CheckArch\('(\w+)'\)", c.get('check', ''), re.I)
        if 'full' in c.get('types', '').lower().split() and not (other and other.group(1).lower() != arch):
            chosen.append(c['name'].lower())
    return chosen


def extract_innounp(installer, workdir, recipe, opts):
    """Installer Inno Setup, anche 7.x: innounp (Inno Setup Unpacker,
    https://github.com/jrathlev/InnoUnpacker-Windows-GUI) estrae tutte le copie
    dei file (x86, x64, arm64 hanno nomi uguali: innounp le numera ,1 ,2...);
    lo script ricostruito dice quale copia va dove e per quale componente."""
    tool = get_innounp(opts.get('innounp'), os.path.dirname(workdir))
    raw = workdir + '_raw'
    print('Estraggo i file del programma (qualche minuto)...')
    try:
        code = subprocess.run([tool, '-x', '-a', '-m', '-b', '-q', '-y', '-h', '-o', '-d' + raw, installer],
                              stdout=subprocess.DEVNULL).returncode
    except OSError as e:
        raise BuildError(4, 'avvio di innounp non riuscito: %s' % e)
    script_path = os.path.join(raw, 'install_script.iss')
    if code != 0 or not os.path.isfile(script_path):
        raise BuildError(4, 'estrazione non riuscita (codice %s)' % code)
    with open(script_path, 'rb') as f:
        data = f.read()
    script = data.decode('utf-8-sig', errors='replace')
    chosen = chosen_components(script, recipe)
    print('Componenti: %s' % ' '.join(chosen))
    app_raw = os.path.join(raw, '{app}')
    count = 0
    for e in iss_entries(script, 'Files'):
        src, dest = e.get('source', ''), e.get('destdir', '')
        if not src.lower().startswith('{app}\\') or not dest.lower().startswith('{app}'):
            continue
        if e.get('components') and not components_match(e['components'], chosen):
            continue
        if e.get('check') or e.get('tasks') or e.get('languages'):
            print('Avviso: salto "%s" (condizione %s)' % (src, e.get('check') or e.get('tasks') or e.get('languages')))
            continue
        rel_src = src[len('{app}\\'):]
        name = e.get('destname') or re.sub(r',\d+(?=\.[^.\\]*$|$)', '', ntpath.basename(rel_src))
        rel_dest = ntpath.join(dest[len('{app}'):].strip('\\'), name)
        if os.path.isabs(os.path.normpath(rel_dest)) or os.path.normpath(rel_dest).startswith('..'):
            raise BuildError(4, 'percorso non valido nel setup: "%s"' % rel_dest)
        source = os.path.join(app_raw, rel_src)
        if not os.path.isfile(source):
            raise BuildError(4, 'file "%s" non trovato tra quelli estratti' % src)
        target = os.path.join(workdir, rel_dest)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        os.replace(source, target)
        count += 1
    shutil.rmtree(raw, ignore_errors=True)
    print('%d file del programma.' % count)
    return pick(workdir, recipe, '')


def extract_exe(path, workdir, recipe, opts):
    """File singolo: diventa Exe nella cartella del programma."""
    target = os.path.join(workdir, recipe['exe'])
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.copy2(path, target)
    return workdir


EXTRACTORS = {'mozilla': extract_mozilla, 'inno': extract_inno, 'zip': extract_zip, '7z': extract_7z, 'innounp': extract_innounp,
              'exe': extract_exe}


def pick(workdir, recipe, default):
    """Sottocartella da usare: SubDir della ricetta o quella del modulo."""
    sub = recipe.get('subdir', default).strip('\\/')
    folder = os.path.join(workdir, *re.split(r'[\\/]', sub)) if sub else workdir
    if not os.path.isdir(folder):
        raise BuildError(4, 'cartella "%s" non trovata nei file estratti' % (sub or '.'))
    return folder


# --- Particolarita' e sostituzione di Bin ----------------------------------------

def disable_updates(app, recipe):
    """DisableUpdates=true: per i programmi Mozilla scrive policies.json."""
    if not flag(recipe, 'disableupdates'):
        return
    if recipe['extract'].lower() == 'mozilla':
        os.makedirs(os.path.join(app, 'distribution'), exist_ok=True)
        with open(os.path.join(app, 'distribution', 'policies.json'), 'w', encoding='utf-8') as f:
            json.dump({'policies': {'DisableAppUpdate': True}}, f, indent=2)
    else:
        print('Avviso: DisableUpdates non e\' previsto per Extract=%s.' % recipe['extract'])


def install(app, dest, recipe, mark):
    """Sostituisce dest con app; se dest e' in uso non tocca nulla."""
    if not os.path.isfile(os.path.join(app, recipe['exe'])):
        raise BuildError(4, '%s non trovato nei file estratti' % recipe['exe'])
    disable_updates(app, recipe)
    with open(os.path.join(app, MARKER), 'w', encoding='utf-8') as f:
        f.write(mark + '\n')
    old = dest.rstrip('\\/') + '.old'
    if os.path.exists(old):
        shutil.rmtree(old, ignore_errors=True)
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    if os.path.exists(dest):
        try:
            os.rename(dest, old)
        except OSError:
            raise BuildError(5, 'impossibile sostituire "%s": il programma e\' aperto? Chiudilo e riprova.' % dest)
    try:
        shutil.move(app, dest)
    except OSError as e:
        if os.path.exists(old) and not os.path.exists(dest):
            os.rename(old, dest)
        raise BuildError(5, 'impossibile creare "%s": %s' % (dest, e))
    shutil.rmtree(old, ignore_errors=True)


def make_workdir(parent):
    """Cartella di lavoro in parent con i permessi ereditati da parent.

    Non tempfile.mkdtemp: da Python 3.13 su Windows crea la cartella con permessi
    riservati (SYSTEM, Administrators e proprietario, senza ereditarieta'), che
    lo spostamento finale porterebbe in Bin\\<Nome>. Se il launcher gira come
    amministratore i file diventano illeggibili per l'utente normale (e su un
    altro PC): il programma non parte e build_app lo riscarica a ogni avvio."""
    while True:
        work = os.path.join(parent, 'build_app_' + uuid.uuid4().hex[:8])
        try:
            os.mkdir(work)
            return work
        except FileExistsError:
            continue


def build(args):
    recipe_path = os.path.abspath(args.recipe or os.path.join(here(), RECIPE))
    if not os.path.isfile(recipe_path):
        raise BuildError(1, 'ricetta non trovata: "%s"' % recipe_path)
    recipe = check_recipe(read_ini_section(recipe_path), ' in "%s"' % recipe_path)
    dest = os.path.abspath(args.dest)
    name = recipe.get('name') or os.path.basename(dest.rstrip('\\/'))
    url = args.url or expand(recipe['url'], recipe)
    if is_current(dest, recipe, url) and not args.force:
        print('%s %s e\' gia\' presente in "%s".' % (name, recipe['version'], dest))
        return 0
    current = installed(dest) or product_version(os.path.join(dest, recipe['exe']))
    print('%s %s -> "%s"%s' % (name, recipe['version'], dest, ' (sostituisce %s)' % current if current else ''))
    # cartella di lavoro accanto a dest: lo spostamento finale e' un rename
    parent = os.path.dirname(dest)
    os.makedirs(parent, exist_ok=True)
    work = make_workdir(parent)
    try:
        src = args.installer
        if not src:
            ext = os.path.splitext(urllib.parse.urlsplit(url).path)[1] or '.bin'
            src = os.path.join(work, 'download' + ext)
            download(url, src)
        elif not os.path.isfile(src):
            raise BuildError(1, 'file non trovato: "%s"' % src)
        verify(src, recipe)
        app = EXTRACTORS[recipe['extract'].lower()](src, os.path.join(work, 'x'), recipe,
                                                    {'innoextract': args.innoextract,
                                                     'sevenzip': args.sevenzip,
                                                     'innounp': args.innounp})
        got = product_version(os.path.join(app, recipe['exe']))
        if got and got != recipe['version'] and recipe['extract'].lower() == 'mozilla':
            print('Avviso: il file contiene la versione %s, non la %s.' % (got, recipe['version']))
        install(app, dest, recipe, url)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print('%s %s pronto in "%s".' % (name, recipe['version'], dest))
    return 0


def parse(argv):
    p = argparse.ArgumentParser(prog='build_app', description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--recipe')
    p.add_argument('--dest', required=True)
    p.add_argument('--url')
    p.add_argument('--installer')
    p.add_argument('--innoextract')
    p.add_argument('--sevenzip')
    p.add_argument('--innounp')
    p.add_argument('--force', action='store_true')
    p.add_argument('--no-pause', action='store_true')
    return p.parse_args(argv)


def main(argv=None):
    args = parse(sys.argv[1:] if argv is None else argv)
    try:
        return build(args)
    except BuildError as e:
        print('Errore: %s' % e, file=sys.stderr)
        if not args.no_pause and sys.stdin and sys.stdin.isatty():
            try:
                input('Premi Invio per chiudere...')
            except EOFError:
                pass
        return e.code


if __name__ == '__main__':
    sys.exit(main())
