# -*- coding: utf-8 -*-
# make_icons.py by Daniele Lolli (UncleDan) feat. Claude Code - py-Launch
# Licenza GPL v2 o successiva, come py-Launch.
"""Genera le varianti colore della chiavetta in alternative-icons.

    make_icons.py NOME COLORE [NOME COLORE ...]   per esempio: giallo "#FFFF00"
    make_icons.py --check                         controlla le icone esistenti

Per ogni colore crea NOME.svg/.ico (chiavetta del colore) e NOME_pieno.svg/.ico
(sfondo pieno del colore, chiavetta in grigio sbiadito), partendo da
verde_O.svg e verde_O_pieno.svg. Le altre tinte della chiavetta si ricavano dal
colore come in tutte le icone esistenti: stessa tinta e saturazione (HLS), la
luminosita' moltiplicata (toni scuri) o avvicinata al bianco (toni chiari).
I .ico hanno 16, 24, 32, 48, 64, 128 e 256 px in PNG, resi con Inkscape
(quello installato, o l'inkscape.com indicato dalla variabile PY_INKSCAPE).
"""
from __future__ import annotations

import colorsys
import os
import shutil
import struct
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS = os.path.join(REPO, 'alternative-icons')
TEMPLATE = 'verde_O'
SIZES = (16, 24, 32, 48, 64, 128, 256)
# PY_INKSCAPE: un altro inkscape.com, per esempio quello di py-Inkscape
INKSCAPE = os.environ.get('PY_INKSCAPE') or r'C:\Program Files\Inkscape\bin\inkscape.com'

# tinte di verde_O.svg -> come si ricavano dal colore: ('dark', fattore di L)
# oppure ('light', frazione di avvicinamento al bianco)
DERIVED = {
    '#65E92C': ('light', 0.373),   # alto del corpo
    '#205609': ('dark', 0.685),    # basso del corpo
    '#194407': ('dark', 0.541),    # bordo del corpo
    '#1E5008': ('dark', 0.639),    # anello
    '#95F06E': ('light', 0.570),   # bordo dell'anello
    '#C1F6A9': ('light', 0.745),   # luce sotto "py"
    '#173D06': ('dark', 0.492),    # solco di "py"
    '#245F0A': ('dark', 0.759),    # fondo di "py"
}
BASE = '#2F7D0D'


def hls(color):
    return colorsys.rgb_to_hls(*(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def hexcolor(h, l, s):
    return '#%02X%02X%02X' % tuple(round(c * 255) for c in colorsys.hls_to_rgb(h, min(max(l, 0), 1), s))


def derive(color, how):
    h, l, s = hls(color)
    kind, k = how
    return hexcolor(h, l * k if kind == 'dark' else l + (1 - l) * k, s)


def normal_svg(color):
    with open(os.path.join(ICONS, TEMPLATE + '.svg'), encoding='utf-8') as f:
        text = f.read()
    text = text.replace(BASE, color.upper())
    for old, how in DERIVED.items():
        text = text.replace(old, derive(color, how))
    return text


def full_svg(color):
    with open(os.path.join(ICONS, TEMPLATE + '_pieno.svg'), encoding='utf-8') as f:
        return f.read().replace(BASE, color.upper())


def render_ico(svg_path, ico_path):
    tmp = tempfile.mkdtemp()
    try:
        pngs = []
        for size in SIZES:
            png = os.path.join(tmp, '%d.png' % size)
            subprocess.run([INKSCAPE, svg_path, '--export-type=png', '--export-filename=' + png,
                            '-w', str(size), '-h', str(size)], check=True, capture_output=True)
            with open(png, 'rb') as f:
                pngs.append(f.read())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    head = struct.pack('<HHH', 0, 1, len(SIZES))
    offset = 6 + 16 * len(SIZES)
    entries, data = b'', b''
    for size, png in zip(SIZES, pngs):
        entries += struct.pack('<BBBBHHII', size % 256, size % 256, 0, 0, 1, 32, len(png), offset + len(data))
        data += png
    with open(ico_path, 'wb') as f:
        f.write(head + entries + data)


def write(name, color):
    for suffix, text in (('', normal_svg(color)), ('_pieno', full_svg(color))):
        svg = os.path.join(ICONS, name + suffix + '.svg')
        with open(svg, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        render_ico(svg, os.path.join(ICONS, name + suffix + '.ico'))
        print('Creata: %s%s (.svg, .ico)' % (name, suffix))


def check():
    """Le icone esistenti seguono la regola? (scarto massimo per canale)"""
    import re
    worst = 0
    for f in sorted(os.listdir(ICONS)):
        if not f.endswith('.svg') or f.endswith('_pieno.svg') or f in (TEMPLATE + '.svg', 'azzurro_py-PortaPack.svg'):
            continue
        with open(os.path.join(ICONS, f), encoding='utf-8') as fh:
            got = re.findall(r'#[0-9A-Fa-f]{6}', fh.read())
        ref = re.findall(r'#[0-9A-Fa-f]{6}', normal_svg(got[1]))
        if len(ref) != len(got):
            print('%s: struttura diversa' % f)
            continue
        diff = max(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for a, b in zip(ref, got) for i in (1, 3, 5))
        worst = max(worst, diff)
        print('%-28s scarto massimo %d/255' % (f, diff))
    return worst


def main(argv):
    if argv == ['--check']:
        return 0 if check() <= 3 else 1
    if not argv or len(argv) % 2:
        print(__doc__)
        return 2
    for name, color in zip(argv[::2], argv[1::2]):
        if len(color) != 7 or color[0] != '#':
            print('Colore non valido: %s (serve #RRGGBB)' % color)
            return 2
        write(name, color)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
