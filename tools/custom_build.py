# -*- coding: utf-8 -*-
"""Build personalizzato di py-Launch per un programma (come i launcher wPP).

Uso (di solito tramite build_custom.bat):

    python tools\\custom_build.py <programma.exe | cartella progetto> [opzioni]

Con un eseguibile crea, se non esiste, la cartella progetto py-<AppName>:

    py-<AppName>\\py-<AppName>.ini      INI del programma (bozza da completare)
    py-<AppName>\\graphics\\x-icon.ico   icona estratta dall'eseguibile
    py-<AppName>\\graphics\\x-splash.jpg (facoltativo) splash del programma
    py-<AppName>\\files\\x-default       (facoltativo) file copiato in Temp all'avvio
    py-<AppName>\\ReadMe\\*              (facoltativo) note aggiunte allo zip
    py-<AppName>\\build.ini             impostazioni di build (non distribuite):
                                       WithBin, FreeGraphics, Download e la
                                       ricetta [Download] di build_app

poi compila il launcher con quell'icona, lo splash e x-default, e con le
proprieta' dell'exe prese dall'INI (come wPP: "Ini Rev N"). Con una cartella
progetto ricompila soltanto.

Crea due zip, come wPP: la distribuzione (launcher, INI, User, ReadMe e Bin
con il programma o con un txt di istruzioni) e i sorgenti (*.source.zip:
progetto e sorgenti di py-Launch per ricompilare; icona e splash solo se
liberi, FreeGraphics=true in build.ini). Creati gli zip, nella cartella di
uscita restano solo i pacchetti finali: exe, INI e zip precedenti dello
stesso programma vanno nel Cestino (salvo --keep).

Opzioni:
  --name NOME      AppName (predefinito: la cartella sotto Bin, altrimenti la
                   cartella dell'eseguibile)
  --icon N         usa l'icona N dell'eseguibile (predefinita 1)
  --projects DIR   dove creare i progetti (predefinita ..\\py-Software accanto a
                   py-Launch, se esiste, altrimenti launchers\\)
  --bin DIR        cartella del programma da mettere in Bin\\<AppName> nello zip
                   (con un eseguibile e' la sua cartella sotto Bin)
  --lib DIR        cartella da mettere in Lib\\<AppName> nello zip (con
                   --with-bin; predefinita Lib\\<AppName> accanto a Bin, se
                   esiste): file che l'INI sposta al primo avvio, come wPP
  --with-bin       include il programma nello zip: SOLO se la licenza permette
                   di ridistribuirlo (open source, freeware ridistribuibile);
                   predefinito da WithBin in build.ini
  --no-bin         non include il programma anche se build.ini dice WithBin=true
  --no-zip         crea solo exe e INI
  --no-source      non crea lo zip dei sorgenti (se launcher e INI non sono
                   cambiati vale quello gia' pubblicato)
  --no-compile     non compila (prepara solo il progetto e lo zip, per i test)
  --keep           dopo gli zip lascia exe, INI, cartella di lavoro e zip
                   precedenti (per provare l'exe direttamente)
  --out DIR        cartella di uscita (predefinita py-Software\\py-<Nome> della
                   cartella del progetto, N:\\py-PortaPack Project o la
                   variabile PYPORTAPACK_PROJECT; senza progetto dist\\custom)
"""
from __future__ import annotations

import argparse
import ctypes
import ctypes.wintypes as wt
import datetime
import os
import shutil
import struct
import subprocess
import sys
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import pylaunch as pl  # noqa: E402
from tools.project_dir import output_dir  # noqa: E402
import py_iconextract as ie  # noqa: E402
import build_app as ba  # noqa: E402

PREFIX = 'py-'

# Opzioni della bozza di INI, come negli INI winPenPack dei programmi
# (per esempio X-VideoLAN.ini): niente Java, niente log di debug, programma
# lanciato direttamente (HideShellWindow=true usa cmd /c), una sola istanza.
DRAFT_OPTIONS = [
    ('MultipleIstances', 'false'),
    ('ShowSplash', 'false'),
    ('HideShellWindow', 'false'),
    ('Java', 'false'),
    ('Debug', 'false'),
]


BUILD_INI = 'build.ini'
# Platform in [Build]: architettura del programma, scritta nel nome dello zip
# come nei pacchetti wPP (X-VideoLAN_3.0.21_win32_rev16.zip)
PLATFORMS = ('win64', 'win32')
BUILD_INI_TEXT = """\
; Impostazioni di build_custom.bat per questo progetto (non distribuite)
[Build]
; true: lo zip di distribuzione include il programma in Bin\\<Nome>.
; SOLO se la licenza permette di ridistribuirlo.
WithBin={with_bin}
; true: icona e splash sono liberi e vanno anche nello zip dei sorgenti.
; false (per esempio loghi registrati): esclusi dai sorgenti.
FreeGraphics=false
; win64 o win32: architettura del PROGRAMMA (non del launcher, sempre a 64
; bit), nel nome dello zip. Un programma .NET AnyCPU conta come win64.
; build_custom la ricava dall'exe e avvisa se non corrisponde.
Platform={platform}
; true: il programma non e' nel pacchetto, lo scarica build_app al primo
; avvio secondo la ricetta [Download] qui sotto. Lo zip include
; Lib\\<Nome>\\build_app.exe e build_app.ini (vedi [FirstRunOperations]).
Download=false

; Ricetta di build_app (solo con Download=true), per esempio:
;[Download]
;Version=162.0
;Lang=it
;Url=https://download-installer.cdn.mozilla.net/pub/firefox/releases/{{Version}}/win64/{{Lang}}/Firefox%20Setup%20{{Version}}.exe
;Signer=Mozilla Corporation
;Extract=mozilla
;Exe=firefox.exe
;DisableUpdates=true
"""
BUILD_APP = 'build_app'
BUILD_APP_DESC = 'prepara un programma da una ricetta'
# Opzioni di build.ini della 1.1, sostituite da Download=true + [Download]
OLD_TOOL_FLAGS = ('BuildMozilla', 'BuildLazarus')

# Sorgenti di py-Launch messi nello zip dei sorgenti di un launcher
# personalizzato: bastano (con Python) per ricompilarlo con build_custom.bat.
LAUNCHER_SOURCES = [
    'pylaunch.py', 'py_iconextract.py', 'build_app.py', 'build_custom.bat',
    'requirements-build.txt',
    'tools/custom_build.py', 'tools/extract_mar.py', 'templates/bin_readme.txt',
    'icon/default.ico', 'CUSTOM_BUILD.md', 'CUSTOM_BUILD.en.md', 'LICENSE',
]
BIN_README = 'py-PortaPack_Bin_readme.txt'
DOWNLOADS = 'https://sourceforge.net/projects/py-portapack/files/'


class BuildError(Exception):
    pass


# --- Informazioni di versione dell'eseguibile del programma --------------------

_ver = ctypes.WinDLL('version')
_ver.GetFileVersionInfoSizeW.argtypes = [wt.LPCWSTR, ctypes.c_void_p]
_ver.GetFileVersionInfoW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, ctypes.c_void_p]
_ver.VerQueryValueW.argtypes = [ctypes.c_void_p, wt.LPCWSTR, ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(wt.UINT)]


def exe_strings(path):
    """ProductName, CompanyName, ProductVersion, FileVersion... dell'exe."""
    size = _ver.GetFileVersionInfoSizeW(path, None)
    if not size:
        return {}
    buf = ctypes.create_string_buffer(size)
    if not _ver.GetFileVersionInfoW(path, 0, size, buf):
        return {}
    ptr, ln = ctypes.c_void_p(), wt.UINT()
    langs = []
    if _ver.VerQueryValueW(buf, '\\VarFileInfo\\Translation', ctypes.byref(ptr), ctypes.byref(ln)) and ln.value:
        arr = ctypes.cast(ptr, ctypes.POINTER(wt.WORD * (ln.value // 2))).contents
        langs = ['%04x%04x' % (arr[i], arr[i + 1]) for i in range(0, len(arr) - 1, 2)]
    langs += ['040904b0', '040904e4', '041004b0']
    out = {}
    for field in ('ProductName', 'CompanyName', 'ProductVersion', 'FileVersion', 'FileDescription', 'LegalCopyright'):
        for lang in langs:
            if _ver.VerQueryValueW(buf, '\\StringFileInfo\\%s\\%s' % (lang, field), ctypes.byref(ptr), ctypes.byref(ln)) and ln.value:
                val = ctypes.wstring_at(ptr, ln.value).rstrip('\0').strip()
                if val:
                    out[field] = val
                    break
    return out


def clean_version(v):
    """'3.0.21.0' -> '3.0.21', '1, 8, 1, 0' -> '1.8.1'; vuoto se non e' una versione."""
    v = (v or '').replace(',', '.').replace(' ', '')
    parts = [p for p in v.split('.') if p != '']
    if not parts or not all(p.isdigit() for p in parts):
        return v
    while len(parts) > 2 and parts[-1] == '0':
        parts.pop()
    return '.'.join(str(int(p)) for p in parts)


IMAGE_FILE_MACHINE = {0x14c: 'win32', 0x8664: 'win64', 0xaa64: 'win64'}
COMIMAGE_FLAGS_ILONLY = 0x1
COMIMAGE_FLAGS_32BITREQUIRED = 0x2
COMIMAGE_FLAGS_32BITPREFERRED = 0x20000


def exe_platform(path):
    """'win64' o 'win32' secondo l'intestazione PE dell'exe; None se non si
    riesce a leggerla. Un exe .NET "AnyCPU" (solo IL, senza 32BITREQUIRED o
    32BITPREFERRED) gira a 64 bit su Windows a 64 bit: vale win64."""
    try:
        with open(path, 'rb') as f:
            data = f.read(1 << 20)
        if data[:2] != b'MZ':
            return None
        pe = struct.unpack_from('<I', data, 0x3c)[0]
        if data[pe:pe + 4] != b'PE\0\0':
            return None
        machine, sections = struct.unpack_from('<HH', data, pe + 4)
        opt_size = struct.unpack_from('<H', data, pe + 20)[0]
        platform = IMAGE_FILE_MACHINE.get(machine)
        if platform != 'win32':
            return platform
        opt = pe + 24
        magic = struct.unpack_from('<H', data, opt)[0]
        dirs = opt + (96 if magic == 0x10b else 112)
        clr_rva = struct.unpack_from('<I', data, dirs + 14 * 8)[0]
        if not clr_rva:
            return 'win32'
        for i in range(sections):
            sec = opt + opt_size + 40 * i
            vsize, va, rsize, raw = struct.unpack_from('<IIII', data, sec + 8)
            if va <= clr_rva < va + max(vsize, rsize):
                flags = struct.unpack_from('<I', data, raw + clr_rva - va + 16)[0]
                if flags & COMIMAGE_FLAGS_ILONLY and not flags & (
                        COMIMAGE_FLAGS_32BITREQUIRED | COMIMAGE_FLAGS_32BITPREFERRED):
                    return 'win64'
                return 'win32'
        return 'win32'
    except (OSError, struct.error):
        return None


def program_exe(info, program_dir):
    """L'exe del programma in program_dir secondo PathToExe, se e' un percorso
    semplice ($Bin$\\$AppName$\\...), altrimenti ''."""
    rel = exe_in_bin(info)
    if not program_dir or not rel:
        return ''
    rel = rel.split('\\', 2)[2]
    if '$' in rel or '%' in rel or '*' in rel:
        return ''
    path = os.path.join(program_dir, rel)
    return path if os.path.isfile(path) else ''


def check_platform(info, program_dir):
    """Platform di build.ini contro i bit dell'exe del programma."""
    exe = program_exe(info, program_dir)
    found = exe_platform(exe) if exe else None
    if found and found != info['platform']:
        raise BuildError('Platform=%s in build.ini, ma "%s" e\' %s: correggere Platform '
                         '(conta il programma, non il launcher).' % (info['platform'], exe, found))
    return found


# --- Progetto -----------------------------------------------------------------

def find_bin_root(exe):
    """(cartella Bin, AppName, percorso relativo dell'exe) se l'exe sta in
    ...\\Bin\\<AppName>\\..., altrimenti (None, None, None).

    Molti programmi hanno una loro cartella bin (OBS: Bin\\OBS\\bin\\64bit\\
    obs64.exe): vale prima una cartella che si chiama esattamente Bin, come
    nella suite; se non c'e', una cartella bin scritta in altro modo."""
    parts = os.path.abspath(exe).split(os.sep)
    for exact in (True, False):
        for i in range(len(parts) - 2, 0, -1):
            if (parts[i] == 'Bin' if exact else parts[i].lower() == 'bin') and i + 2 < len(parts):
                return os.sep.join(parts[:i + 1]), parts[i + 1], os.sep.join(parts[i + 2:])
    return None, None, None


def default_projects_dir():
    sibling = os.path.join(os.path.dirname(REPO), 'py-Software')
    if os.path.isdir(sibling):
        return sibling
    return os.path.join(REPO, 'launchers')


def ini_header(app, info, today):
    lines = [
        ';--------------------------------------------------------------------------------',
        '; py-PortaPack Project - py-Software collection',
        '; py-Launch %s - https://pyportapack.github.io/' % pl.PY_LAUNCH_VERSION,
        ';',
        '; Launcher released under the GNU General Public License v2.',
        '; Clone of X-Launcher 1.5.4 (c) Gabriele Tittonel and winPenPack Development Team',
        ';--------------------------------------------------------------------------------',
        '[Version]',
        'Ini Author=',
        'Ini Revision=1',
        'Ini Rev.Author=',
        'Ini Date=' + today,
        'Ini Locale=it',
        'Software=' + info.get('ProductName', app),
        'Soft.Author=' + info.get('CompanyName', ''),
        'Soft.Version=' + clean_version(info.get('ProductVersion') or info.get('FileVersion', '')),
        'Web=',
        'Launcher=' + pl.PY_LAUNCH_VERSION,
        'System=',
        '',
        '[Group]',
        'Category=',
        'Sub Category=',
        'License=',
        ';--------------------------------------------------------------------------------',
        '',
    ]
    return '\r\n'.join(lines).encode('mbcs', 'replace')


def create_project(exe, projects, name=None, icon_index=1, today=None, with_bin=False):
    """Crea py-<AppName> da un eseguibile. Restituisce (cartella, cartella programma)."""
    exe = os.path.abspath(exe)
    if not os.path.isfile(exe):
        raise BuildError('Eseguibile non trovato: "%s".' % exe)
    bin_root, app, rel = find_bin_root(exe)
    if app is None:
        app = os.path.basename(os.path.dirname(exe))
        rel = os.path.basename(exe)
        program_dir = os.path.dirname(exe)
        print('Avviso: "%s" non e\' in una cartella Bin\\<Nome>\\: il programma andra\' '
              'copiato in Bin\\%s\\ accanto al launcher.' % (exe, name or app))
    else:
        program_dir = os.path.join(bin_root, app)
    if name:
        app = name
    project = os.path.join(projects, PREFIX + app)
    if os.path.exists(project):
        print('Il progetto "%s" esiste gia\': non lo modifico, ricompilo soltanto.' % project)
        return project, program_dir

    icons = ie.extract_icons(exe)
    os.makedirs(os.path.join(project, 'graphics'))
    ico = os.path.join(project, 'graphics', 'x-icon.ico')
    if icons:
        if not 1 <= icon_index <= len(icons):
            raise BuildError('L\'eseguibile ha %d icone: --icon %d non valido.' % (len(icons), icon_index))
        with open(ico, 'wb') as f:
            f.write(icons[icon_index - 1])
    else:
        print('Avviso: nessuna icona in "%s": uso icon\\default.ico.' % exe)
        shutil.copy(os.path.join(REPO, 'icon', 'default.ico'), ico)

    today = today or datetime.date.today().strftime('%d/%m/%Y')
    ini = os.path.join(project, PREFIX + app + '.ini')
    with open(ini, 'wb') as f:
        f.write(ini_header(app, exe_strings(exe), today) + pl.DEFAULT_INI)
    pl.IniWrite(ini, 'Setup', 'AppName', app)
    pl.IniWrite(ini, 'FileToRun', 'PathToExe', '$Bin$\\$AppName$\\' + rel)
    # L'INI predefinito di X-Launcher e' un esempio (Java, Debug e cmd /c
    # attivi): per un programma si parte dalle opzioni degli INI wPP reali.
    for key, val in DRAFT_OPTIONS:
        pl.IniWrite(ini, 'Options', key, val)
    with open(os.path.join(project, BUILD_INI), 'wb') as f:
        text = BUILD_INI_TEXT.format(with_bin='true' if with_bin else 'false',
                                     platform=exe_platform(exe) or 'win64')
        f.write(text.replace('\n', '\r\n').encode('mbcs'))
    print('Progetto creato: "%s".' % project)
    return project, program_dir


def recipe_text(build_ini):
    """build_app.ini per il pacchetto: la sezione [Download] di build.ini, cosi'
    com'e' (commenti compresi), con un'intestazione."""
    with open(build_ini, 'rb') as f:
        raw = f.read()
    try:
        text = raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        text = raw.decode('mbcs')
    out, inside = [], False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith('[') and s.endswith(']'):
            inside = s[1:-1].strip().lower() == ba.SECTION.lower()
        if inside:
            out.append(line.rstrip())
    while out and not out[-1]:
        out.pop()
    head = ['; Ricetta di build_app: cosa scaricare al primo avvio e come estrarlo.',
            '; Per aggiornare il programma cambia Version (ed eventualmente le altre',
            '; chiavi), poi rimetti FirstRun=true nell\'INI del launcher oppure lancia',
            '; build_app.exe --dest <Bin\\Nome>.', '']
    return ('\r\n'.join(head + out) + '\r\n').encode('utf-8')


def read_project(project):
    project = os.path.abspath(project.rstrip('\\/'))
    base = os.path.basename(project)
    if not base.lower().startswith(PREFIX):
        raise BuildError('La cartella progetto deve chiamarsi %s<Nome>: "%s".' % (PREFIX, project))
    name = PREFIX + base[len(PREFIX):]
    ini = os.path.join(project, name + '.ini')
    if not os.path.isfile(ini):
        raise BuildError('INI del progetto non trovato: "%s".' % ini)
    get = lambda s, k: pl.IniRead(ini, s, k, '').strip()  # noqa: E731
    info = {
        'project': project, 'name': name, 'ini': ini,
        'app': get('Setup', 'AppName') or base[len(PREFIX):],
        'software': get('Version', 'Software'),
        'soft_author': get('Version', 'Soft.Author'),
        'soft_version': get('Version', 'Soft.Version'),
        'revision': get('Version', 'Ini Revision') or '1',
        'web': get('Version', 'Web'),
        'license': get('Group', 'License'),
        'path_to_exe': get('FileToRun', 'PathToExe'),
        'icon': os.path.join(project, 'graphics', 'x-icon.ico'),
        'splash': os.path.join(project, 'graphics', 'x-splash.jpg'),
        'xdefault': os.path.join(project, 'files', 'x-default'),
        'readme': os.path.join(project, 'ReadMe'),
        'bin_readme': os.path.join(project, 'BinReadMe'),
    }
    build_ini = os.path.join(project, BUILD_INI)
    flag = lambda k: pl.IniRead(build_ini, 'Build', k, 'false').strip().lower() == 'true'  # noqa: E731
    info['with_bin'] = flag('WithBin')
    info['free_graphics'] = flag('FreeGraphics')
    platform = pl.IniRead(build_ini, 'Build', 'Platform', 'win64').strip().lower() or 'win64'
    if platform not in PLATFORMS:
        raise BuildError('Platform=%s in "%s": valori ammessi %s.' % (platform, build_ini, ', '.join(PLATFORMS)))
    info['platform'] = platform
    old = [k for k in OLD_TOOL_FLAGS if flag(k)]
    if old:
        raise BuildError('%s in "%s" non e\' piu\' supportato da py-Launch %s: usa Download=true '
                         'e la ricetta [Download] (vedi CUSTOM_BUILD.md).'
                         % ('/'.join(old), build_ini, pl.PY_LAUNCH_VERSION))
    info['download'] = flag('Download')
    info['recipe'] = None
    if info['download']:
        try:
            info['recipe'] = ba.check_recipe(ba.read_ini_section(build_ini), ' in "%s"' % build_ini)
        except ba.BuildError as e:
            raise BuildError(str(e))
        info['recipe_text'] = recipe_text(build_ini)
        # la versione del programma e' scritta solo nella ricetta
        if info['soft_version'] != info['recipe']['version']:
            print('Soft.Version = %s (da [Download] in build.ini).' % info['recipe']['version'])
            pl.IniWrite(ini, 'Version', 'Soft.Version', info['recipe']['version'])
            info['soft_version'] = info['recipe']['version']
    if not os.path.isfile(info['icon']):
        info['icon'] = os.path.join(REPO, 'icon', 'default.ico')
    return info


# --- Compilazione -------------------------------------------------------------

def version_file_text(info):
    return version_resource(info['name'], 'py-PortaPack %s Launcher' % info['name'],
                            'py-PortaPack ' + info['name'], 'Ini Rev ' + info['revision'], pl.PY_LAUNCH_VERSION)


def version_resource(name, description, product, product_version, file_version):
    v = [int(x) for x in clean_version(file_version).split('.') if x.isdigit()]
    v = (v + [0, 0, 0, 0])[:4]
    s = lambda t: t.replace('\\', '\\\\').replace("'", "\\'")  # noqa: E731
    fields = [
        ('CompanyName', 'py-PortaPack'),
        ('FileDescription', description),
        ('FileVersion', '%d.%d.%d.%d' % tuple(v)),
        ('InternalName', name),
        ('LegalCopyright', 'GNU General Public License v2'),
        ('OriginalFilename', name + '.exe'),
        ('ProductName', product),
        ('ProductVersion', product_version),
        ('Comments', 'py-Launch %s - https://pyportapack.github.io/' % pl.PY_LAUNCH_VERSION),
    ]
    rows = ',\n'.join("        StringStruct('%s', '%s')" % (k, s(val)) for k, val in fields)
    return ('VSVersionInfo(\n  ffi=FixedFileInfo(filevers=(%d, %d, %d, %d), prodvers=(%d, %d, %d, %d),\n'
            '    mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),\n'
            '  kids=[\n    StringFileInfo([\n      StringTable(\'041004B0\', [\n%s\n      ])\n    ]),\n'
            '    VarFileInfo([VarStruct(\'Translation\', [0x0410, 1200])])\n  ]\n)\n') % (tuple(v) + tuple(v) + (rows,))


def compile_launcher(info, outdir):
    work = os.path.join(REPO, 'build', 'custom', info['name'])
    os.makedirs(work, exist_ok=True)
    vfile = os.path.join(work, 'version_info.txt')
    with open(vfile, 'w', encoding='utf-8') as f:
        f.write(version_file_text(info))
    cmd = [sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean', '--onefile', '--windowed', '--noupx',
           '--name', info['name'], '--icon', info['icon'], '--version-file', vfile,
           '--distpath', outdir, '--workpath', work, '--specpath', work]
    for key in ('splash', 'xdefault'):
        if os.path.isfile(info[key]):
            cmd += ['--add-data', info[key] + os.pathsep + 'custom']
    cmd.append(os.path.join(REPO, 'pylaunch.py'))
    print('Compilazione di %s.exe...' % info['name'])
    if subprocess.run(cmd).returncode != 0:
        raise BuildError('Compilazione non riuscita.')


def build_tool_exe(tool=BUILD_APP, compile_ok=True):
    """py-Launch\\tools\\<tool>.exe della cartella del progetto (senza progetto
    dist\\tools), compilato (console) se manca o e' piu' vecchio del sorgente."""
    src = os.path.join(REPO, tool + '.py')
    outdir = output_dir(('py-Launch', 'tools'), ('tools',))
    exe = os.path.join(outdir, tool + '.exe')
    if os.path.isfile(exe) and os.path.getmtime(exe) >= os.path.getmtime(src):
        return exe
    if not compile_ok:
        raise BuildError('Manca "%s" (compilazione disattivata).' % exe)
    import importlib
    mod = importlib.import_module(tool)
    work = os.path.join(REPO, 'build', 'tools', tool)
    os.makedirs(work, exist_ok=True)
    vfile = os.path.join(work, 'version_info.txt')
    with open(vfile, 'w', encoding='utf-8') as f:
        f.write(version_resource(tool, 'py-PortaPack %s - %s' % (tool, BUILD_APP_DESC),
                                 'py-PortaPack ' + tool, mod.VERSION, mod.VERSION))
    cmd = [sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean', '--onefile', '--console', '--noupx',
           '--name', tool, '--icon', os.path.join(REPO, 'icon', 'default.ico'), '--version-file', vfile,
           '--distpath', outdir, '--workpath', work, '--specpath', work, '--paths', REPO, src]
    print('Compilazione di %s.exe...' % tool)
    if subprocess.run(cmd).returncode != 0:
        raise BuildError('Compilazione di %s non riuscita.' % tool)
    return exe


def build_app_exe(compile_ok=True):
    return build_tool_exe(BUILD_APP, compile_ok)


def download_site(url):
    """Sito da cui build_app scarica il programma (per release.txt)."""
    import urllib.parse
    return urllib.parse.urlsplit(url).netloc or url


# --- Zip come gli X-Software di wPP --------------------------------------------

def find_lib_dir(program_dir, app):
    """Lib\\<App> accanto a Bin\\<App> (struttura wPP), se esiste: file del
    programma che l'INI sposta al primo avvio ([FirstRunOperations])."""
    if not program_dir:
        return ''
    root = os.path.dirname(os.path.dirname(os.path.abspath(program_dir)))
    for name in (app, os.path.basename(os.path.abspath(program_dir))):
        path = os.path.join(root, 'Lib', name)
        if os.path.isdir(path):
            return path
    return ''


def exe_in_bin(info):
    """Percorso dell'exe nel pacchetto (Bin\\<App>\\...), se PathToExe lo indica."""
    exe = info.get('path_to_exe', '')
    prefix = '$bin$\\$appname$\\'
    if exe.lower().startswith(prefix) and len(exe) > len(prefix):
        return 'Bin\\%s\\%s' % (info['app'], exe[len(prefix):])
    return ''


def release_txt(info, with_bin, today):
    title = '%s %s [rev %s]' % (info['name'], info['soft_version'], info['revision'])
    lines = [
        '---------------------------------------------------------------------',
        'py-PortaPack Project - py-Software collection',
        'https://pyportapack.github.io/',
        DOWNLOADS,
        '---------------------------------------------------------------------',
        '',
        '=====================================================================',
        title.replace('  ', ' '),
        'Original software: ' + (info['software'] or info['app']),
        'Original software Author: ' + info['soft_author'],
        'Original software Home: ' + info['web'],
        'Original software license: ' + info['license'],
        'Launcher: py-Launch %s (GNU General Public License v2)' % pl.PY_LAUNCH_VERSION,
        'Released on: ' + today,
        '=====================================================================',
        '',
    ]
    recipe = info.get('recipe')
    if not with_bin and recipe:
        tool_path = 'Lib\\%s\\%s.exe' % (info['app'], BUILD_APP)
        site = download_site(ba.expand(recipe['url'], recipe))
        check_it = 'la firma digitale' if recipe.get('signer') else 'l\'hash SHA-256'
        check_en = 'digital signature' if recipe.get('signer') else 'SHA-256 hash'
        lines += [
            'Il programma non e\' incluso: al primo avvio %s.exe lo scarica da' % info['name'],
            '%s (%s, ricetta in build_app.ini), ne' % (site, tool_path),
            'verifica %s e ne estrae i file in Bin\\%s\\.' % (check_it, info['app']),
            'Serve una connessione a internet solo la prima volta.',
            '',
            'The program is not included: on first start %s.exe downloads it' % info['name'],
            'from %s (%s, recipe in build_app.ini),' % (site, tool_path),
            'checks its %s and extracts it into Bin\\%s\\.' % (check_en, info['app']),
            'An internet connection is needed only the first time.',
            '',
        ]
    elif not with_bin:
        exe = exe_in_bin(info)
        lines += [
            'Questo pacchetto contiene solo il launcher: copiare il programma in',
            '  Bin\\%s\\' % info['app'],
        ] + (['in modo che ci sia', '  ' + exe] if exe else []) + [
            'e avviarlo con %s.exe.' % info['name'],
            '',
            'This package contains the launcher only: copy the program into',
            '  Bin\\%s\\' % info['app'],
        ] + (['so that there is', '  ' + exe] if exe else []) + [
            'and start it with %s.exe.' % info['name'],
            '',
        ]
    return '\r\n'.join(lines).encode('utf-8-sig')


def zip_name(info, with_bin):
    parts = [info['name']]
    if info['soft_version']:
        parts.append(info['soft_version'])
    parts += [info.get('platform') or 'win64', 'rev' + info['revision']]
    if not with_bin:
        parts.append('launcher')
    return '_'.join(parts) + '.zip'


def add_tree(src, prefix, dirs, entries):
    for base, subdirs, files in os.walk(src):
        subdirs.sort()
        rel = os.path.relpath(base, src).replace('\\', '/')
        here = prefix + ('' if rel == '.' else rel + '/')
        dirs.append(here)
        for f in sorted(files):
            entries.append((here + f, os.path.join(base, f)))


def make_zip(info, exe, outdir, with_bin, program_dir, today, tool_exe=None, lib_dir=''):
    app = info['app']
    entries = [(info['name'] + '.exe', exe), (info['name'] + '.ini', info['ini'])]
    dirs = ['User/%s/' % app, 'ReadMe/']
    texts = {'ReadMe/release.txt': release_txt(info, with_bin, today)}
    if tool_exe:  # programma scaricato al primo avvio, come i pacchetti Mozilla di wPP
        lib = 'Lib/%s/' % app
        dirs += ['Lib/', lib]
        entries.append((lib + BUILD_APP + '.exe', tool_exe))
        texts[lib + ba.RECIPE] = info['recipe_text']
    if with_bin:
        if not program_dir or not os.path.isdir(program_dir):
            raise BuildError('Per --with-bin serve la cartella del programma (--bin): "%s".' % program_dir)
        add_tree(program_dir, 'Bin/%s/' % app, dirs, entries)
        if lib_dir:  # come wPP: Lib\<App> spostato in Bin dall'INI al primo avvio
            dirs.append('Lib/')
            add_tree(lib_dir, 'Lib/%s/' % app, dirs, entries)
    else:
        dirs.append('Bin/%s/' % app)
        if not tool_exe:
            # BinReadMe\ del progetto: istruzioni proprie del programma al posto del txt fisso
            own = []
            if os.path.isdir(info.get('bin_readme', '')):
                own = [f for f in sorted(os.listdir(info['bin_readme']))
                       if os.path.isfile(os.path.join(info['bin_readme'], f))]
            for f in own:
                entries.append(('Bin/%s/%s' % (app, f), os.path.join(info['bin_readme'], f)))
            if not own:
                entries.append(('Bin/%s/%s' % (app, BIN_README), os.path.join(REPO, 'templates', 'bin_readme.txt')))
    if os.path.isdir(info['readme']):
        for f in sorted(os.listdir(info['readme'])):
            p = os.path.join(info['readme'], f)
            if os.path.isfile(p):
                entries.append(('ReadMe/' + f, p))
    entries.append(('ReadMe/py-Launch_license.txt', os.path.join(REPO, 'LICENSE')))

    path = os.path.join(outdir, zip_name(info, with_bin))
    write_zip(path, dirs, entries, texts)
    return path


def write_zip(path, dirs, entries, texts):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for d in dirs:
            zi = zipfile.ZipInfo(d, datetime.datetime.now().timetuple()[:6])
            zi.external_attr = 0x10
            z.writestr(zi, b'')
        for name, data in texts.items():
            z.writestr(name, data)
        for name, src in entries:
            z.write(src, name)


# --- Zip dei sorgenti (come i *.source.zip di wPP) ------------------------------

def source_zip_name(info):
    return '%s_launcher_%s_rev%s.source.zip' % (info['name'], pl.PY_LAUNCH_VERSION, info['revision'])


def is_graphics(rel):
    return rel.replace('\\', '/').lower().startswith('graphics/')


def source_release_txt(info, today):
    name = info['name']
    lines = [
        '---------------------------------------------------------------------',
        'py-PortaPack Project - py-Software collection',
        'https://pyportapack.github.io/',
        DOWNLOADS,
        '---------------------------------------------------------------------',
        '',
        '=====================================================================',
        '%s - launcher source [rev %s]' % (name, info['revision']),
        'Launcher: py-Launch %s (GNU General Public License v2)' % pl.PY_LAUNCH_VERSION,
        'Released on: ' + today,
        '=====================================================================',
        '',
        'IT',
        'Sorgenti del launcher %s.exe: il progetto (%s\\) e i sorgenti di' % (name, name),
        'py-Launch (py-Launch\\). Per ricompilarlo servono Windows 10/11 e',
        'Python 3.14 a 64 bit:',
        '  py-Launch\\build_custom.bat %s\\' % name,
        'Il programma non e\' incluso: vedi py-Launch\\CUSTOM_BUILD.md.',
    ]
    if not info['free_graphics']:
        lines += [
            'Icona e splash del programma non sono inclusi perche\' non sono liberi:',
            'estrai l\'icona dal programma con',
            '  python py-Launch\\py_iconextract.py <programma.exe>',
            'e salvala in %s\\graphics\\x-icon.ico (senza, si usa l\'icona standard).' % name,
        ]
    lines += [
        '',
        'EN',
        'Source of the %s.exe launcher: the project (%s\\) and the' % (name, name),
        'py-Launch source (py-Launch\\). To rebuild it you need Windows 10/11',
        'and 64-bit Python 3.14:',
        '  py-Launch\\build_custom.bat %s\\' % name,
        'The program is not included: see py-Launch\\CUSTOM_BUILD.en.md.',
    ]
    if not info['free_graphics']:
        lines += [
            'The program icon and splash are not included because they are not free:',
            'extract the icon from the program with',
            '  python py-Launch\\py_iconextract.py <program.exe>',
            'and save it as %s\\graphics\\x-icon.ico (otherwise the standard icon is used).' % name,
        ]
    lines.append('')
    return '\r\n'.join(lines).encode('utf-8-sig')


def make_source_zip(info, outdir, today):
    name = info['name']
    dirs, entries = ['%s/' % name, 'py-Launch/', 'ReadMe/'], []
    for base, subdirs, files in os.walk(info['project']):
        subdirs[:] = sorted(d for d in subdirs if not d.startswith('.'))
        rel = os.path.relpath(base, info['project'])
        if rel != '.' and is_graphics(rel + '/') and not info['free_graphics']:
            continue
        prefix = name + '/' + ('' if rel == '.' else rel.replace('\\', '/') + '/')
        if rel != '.':
            dirs.append(prefix)
        for f in sorted(files):
            entries.append((prefix + f, os.path.join(base, f)))
    for rel in LAUNCHER_SOURCES:
        src = os.path.join(REPO, *rel.split('/'))
        if not os.path.isfile(src):
            raise BuildError('Sorgente di py-Launch mancante: "%s".' % src)
        entries.append(('py-Launch/' + rel, src))
    path = os.path.join(outdir, source_zip_name(info))
    write_zip(path, dirs, entries, {'ReadMe/release.txt': source_release_txt(info, today)})
    return path


# --- Pulizia dopo gli zip ------------------------------------------------------

def recycle(path):
    """Manda file o cartella nel Cestino (Windows); altrove li cancella."""
    if not os.path.exists(path):
        return
    if sys.platform == 'win32':
        class SHFILEOPSTRUCTW(ctypes.Structure):
            _fields_ = [('hwnd', wt.HWND), ('wFunc', wt.UINT), ('pFrom', wt.LPCWSTR), ('pTo', wt.LPCWSTR),
                        ('fFlags', ctypes.c_ushort), ('fAnyOperationsAborted', wt.BOOL),
                        ('hNameMappings', ctypes.c_void_p), ('lpszProgressTitle', wt.LPCWSTR)]
        # FO_DELETE, FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_SILENT | FOF_NOERRORUI
        op = SHFILEOPSTRUCTW(None, 3, os.path.abspath(path) + '\0', None, 0x40 | 0x10 | 0x4 | 0x400, False, None, None)
        if ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op)) == 0 and not os.path.exists(path):
            return
    if os.path.isdir(path):
        shutil.rmtree(path)
    else:
        os.remove(path)


def clean_after_zip(info, outdir, keep):
    """Dopo gli zip riusciti restano solo i pacchetti finali: via exe e INI del
    launcher, la cartella di lavoro di PyInstaller e gli zip di versioni o
    revisioni precedenti (nel Cestino). keep: nomi degli zip appena creati;
    senza un nuovo .source.zip i sorgenti precedenti restano validi."""
    removed = []
    for f in (info['name'] + '.exe', info['name'] + '.ini'):
        p = os.path.join(outdir, f)
        if os.path.isfile(p):
            recycle(p)
            removed.append(f)
    new_source = any(k.endswith('.source.zip') for k in keep)
    for f in sorted(os.listdir(outdir)):
        if not (f.startswith(info['name'] + '_') and f.endswith('.zip')) or f in keep:
            continue
        if f.endswith('.source.zip') and not new_source:
            continue
        recycle(os.path.join(outdir, f))
        removed.append(f)
    work = os.path.join(REPO, 'build', 'custom', info['name'])
    if os.path.isdir(work):
        shutil.rmtree(work, ignore_errors=True)
    for f in removed:
        print('Tolto (Cestino): "%s"' % os.path.join(outdir, f))


# --- Principale ---------------------------------------------------------------

def run(args):
    today = datetime.date.today().strftime('%d/%m/%Y')
    target = os.path.abspath(args.target)
    program_dir = os.path.abspath(args.bin) if args.bin else None
    if os.path.isfile(target):
        project, found_dir = create_project(target, os.path.abspath(args.projects or default_projects_dir()),
                                            args.name, args.icon, today, args.with_bin)
        program_dir = program_dir or found_dir
    elif os.path.isdir(target):
        project = target
    else:
        raise BuildError('Non trovato: "%s" (serve un eseguibile o una cartella progetto).' % args.target)
    info = read_project(project)
    check_platform(info, program_dir)

    outdir = os.path.abspath(args.out or output_dir(('py-Software', info['name']), ('custom',)))
    os.makedirs(outdir, exist_ok=True)
    exe = os.path.join(outdir, info['name'] + '.exe')
    if not args.no_compile:
        compile_launcher(info, outdir)
    shutil.copy(info['ini'], os.path.join(outdir, info['name'] + '.ini'))
    print('Launcher: "%s"' % exe)

    if not args.no_zip:
        if not os.path.isfile(exe):
            raise BuildError('Exe non trovato per lo zip: "%s".' % exe)
        with_bin = (args.with_bin or info['with_bin']) and not args.no_bin
        if with_bin and not info['license']:
            print('Avviso: [Group] License e\' vuota: verificare che la licenza permetta '
                  'di ridistribuire il programma.')
        tool = build_app_exe(not args.no_compile) if info['download'] and not with_bin else None
        lib_dir = ''
        if with_bin:
            lib_dir = os.path.abspath(args.lib) if args.lib else find_lib_dir(program_dir, info['app'])
            if args.lib and not os.path.isdir(lib_dir):
                raise BuildError('Cartella --lib non trovata: "%s".' % lib_dir)
            if lib_dir:
                print('Lib: "%s" -> Lib\\%s\\' % (lib_dir, info['app']))
        made = [make_zip(info, exe, outdir, with_bin, program_dir, today, tool, lib_dir)]
        print('Zip: "%s"' % made[0])
        if not args.no_source:
            made.append(make_source_zip(info, outdir, today))
            print('Sorgenti: "%s"' % made[1])
        if not args.keep:
            clean_after_zip(info, outdir, [os.path.basename(m) for m in made])
    return 0


def parse(argv):
    p = argparse.ArgumentParser(prog='build_custom.bat', description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter, add_help=True)
    p.add_argument('target', help='eseguibile del programma o cartella progetto py-<Nome>')
    p.add_argument('--name')
    p.add_argument('--icon', type=int, default=1)
    p.add_argument('--projects')
    p.add_argument('--bin')
    p.add_argument('--lib')
    b = p.add_mutually_exclusive_group()
    b.add_argument('--with-bin', action='store_true')
    b.add_argument('--no-bin', action='store_true')
    p.add_argument('--no-zip', action='store_true')
    p.add_argument('--no-source', action='store_true')
    p.add_argument('--no-compile', action='store_true')
    p.add_argument('--keep', action='store_true')
    p.add_argument('--out')
    return p.parse_args(argv)


def main(argv=None):
    try:
        return run(parse(sys.argv[1:] if argv is None else argv))
    except (BuildError, ie.ExtractError) as e:
        print('Errore: %s' % e, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
