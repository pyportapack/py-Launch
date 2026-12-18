# -*- coding: utf-8 -*-
# ------------------------------------------------------------------------------
#
#                py-Launch 1.4.1 - The Universal Python Launcher! (py-PortaPack)
#
# ------------------------------------------------------------------------------
#
#  Launcher di py-PortaPack. Clone Python "vibe coded" di X-Launcher 1.5.4
#  (winPenPack, AutoIt 3.2.12.1).
#  Obiettivo: comportamento identico all'originale (stessi file scritti, stesse
#  chiavi di registro, stesse variabili d'ambiente, stessa riga di comando
#  passata al programma, stessi codici di uscita, stessi testi dei messaggi).
#
#  Il programma e' distribuito "bytecoded": il BAT di build lo compila con
#  PyInstaller in un unico .exe che contiene solo bytecode Python (.pyc),
#  non il sorgente.
#
#  Script originale ............ X-Launcher 1.5.4.0
#  Autore originale ............ Gabriele Tittonel <tittoproject@gmail.com>
#  Contributori originali ...... winPenPack Team and winPenPack community
#                                (http://www.winpenpack.com)
#  Copyright originale ......... (c) 2005-2014 Danilo Leggieri and
#                                winPenPack Development Team
#  Clone Python ................ py-Launch (https://github.com/pyportapack/py-Launch)
#  Licenza ..................... GNU General Public License v2 (come l'originale)
#
#  Ogni funzione porta nel commento il nome della funzione AutoIt da cui deriva
#  e il file originale (x-launcher.au3, x-udf.au3, x-registry.au3,
#  image_get_size.au3). Anche i difetti dell'originale sono stati mantenuti
#  quando cambiano il comportamento osservabile: sono marcati con "FEDELTA'".
#
#  Differenze volute rispetto all'originale:
#   - nomi INI doppi: "py-Nome.ini" (prioritario) e "X-Nome.ini";
#   - parametro: --py-launch-config= (anche --py-launcher-config= e
#     --x-launcher-config=);
#   - variabile d'ambiente doppia: PYCONFIG (prioritaria) e XCONFIG;
#   - configurazione globale: py-Launch.cfg, poi py-Launcher.cfg e X-Launcher.cfg;
#   - il download automatico di Java (JavaGet) e' disattivato, vedi _JavaGet();
#   - i messaggi citano py-PortaPack al posto di winPenPack (TrayTip, titolo
#     del Java Installer).
#
# ------------------------------------------------------------------------------

from __future__ import annotations

import base64
import ctypes
import datetime
import os
import re
import subprocess
import sys
import threading
import time
from ctypes import wintypes as wt

PY_LAUNCH_VERSION = '1.4.1'
ORIGINAL_VERSION = '1.5.4'  # X-Launcher clonato
AUTOIT_VERSION = '3.2.12.1'

# Prefissi riconosciuti, in ordine di priorita' (confronto case-insensitive).
PY_PREFIXES = ('py-', 'X-')

# ==============================================================================
#  Risorse incorporate (FileInstall dell'originale)
# ==============================================================================

# x-launcher.ini originale (byte identici: cp1252, CRLF), in base64. Installato quando
# manca il file di configurazione o con --x-launcher-config senza "=".
_DEFAULT_INI_B64 = """
Oy0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tDQo7IHdpblBlblBhY2sgUHJvamVjdCCnIFgtU29mdHdh
cmUgY29sbGVjdGlvbg0KOyBDb3B5cmlnaHQgqSAyMDA1LTIwMTQgRGFuaWxvIExlZ2dpZXJpIGFu
ZCB3aW5QZW5QYWNrIERldmVsb3BtZW50IFRlYW0NCjsgWC1MYXVuY2hlciAxLjUuNCBDb3B5cmln
aHQgqSBHYWJyaWVsZSBUaXR0b25lbCBhbmQgd2luUGVuUGFjayBEZXZlbG9wbWVudCBUZWFtDQo7
DQo7IFdlYjogaHR0cDovL3d3dy53aW5wZW5wYWNrLmNvbS8NCjsgRS1tYWlsOiB3aW5wZW5wYWNr
QGdtYWlsLmNvbQ0KOw0KOyBSZWxlYXNlZCB1bmRlciB0aGUgdGVybXMgYW5kIGNvbmRpdGlvbnMg
b2YgdGhlIHdpblBlblBhY2sgTGljZW5zZSBBZ3JlZW1lbnQgDQo7IChzZWUgbGljZW5zZS50eHQg
b3IgaHR0cDovL3d3dy53aW5wZW5wYWNrLmNvbS9tYWluL3BhZ2UucGhwPzUpDQo7LS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0NCg0KDQo7PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09
PT09PT09PT09PT09PQ0KOyAqKiBYLUxhdW5jaGVyJ3MgY29uZmlndXJhdGlvbiBmaWxlICoqDQo7
PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PQ0KDQpbU2V0
dXBdDQpBcHBOYW1lPU15QXBwDQo7IEFwcFZlcj0NCjsgVXNlck5hbWU9VXNlcg0KOyBQcm9maWxl
PURlZmF1bHQNCjsgTGFuZz0lTEFORyUNCg0KOy0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0tLS0tLS0NCjsgW0ZpbGVTeXN0ZW1dDQo7IFJvb3Q9QFNjcmlwdERpckAN
CjsgVGVtcD1AVGVtcERpckBcJFNjcmlwdE5hbWUkDQo7IENhY2hlPUBUZW1wRGlyQFwkU2NyaXB0
TmFtZSRcQ2FjaGUNCjsgSG9tZT0uXCRVc2VyTmFtZSQNCjsgQmluPS5cQmluDQo7IExpYj0uXExp
Yg0KOyBEb2M9LlxEb2N1bWVudHMNCjsgQmFja3VwPS5cQmFja3Vwcw0KOyBEb3dubG9hZD0uXERv
d25sb2Fkcw0KDQo7LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLQ0KOyAqKiBQYXRoIHN5bnRheCAqKg0KOy0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0tLS0tLS0NCjsgQUxMIFJFTEFUSVZFIFBBVEhTIEFSRSBSRUxBVElWRSBU
TyAiUm9vdCIgKGFuZCAiUm9vdCIgaXMgcmVsYXRpdmUgdG8gIkBTY3JpcHREaXJAIikNCg0KOyBc
UGF0aCAtLT4gcGF0aCByZWxhdGl2ZSB0byByb290IGRyaXZlDQo7IC5cUGF0aCAtLT4gcGF0aCBy
ZWxhdGl2ZSB0byByb290DQo7IC4uXFBhdGggLS0+IHBhdGggcmVsYXRpdmUgdG8gb25lIGxldmVs
IHVwDQo7IC4uXC4uXFBhdGggLS0+IHVwIHR3byBsZXZlcywgYW5kIGdvIG9uDQo7IFg6XFBhdGgg
LT4gYWJzb2x1dGUgcGF0aA0KDQo7LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLQ0KW0ZpbGVUb1J1bl0NClBhdGhUb0V4ZT0kQmluJFwkQXBwTmFtZSRcJEFw
cE5hbWUkLmV4ZQ0KOyAqKiogZm9yIEphdmEgc29mdHdhcmUgdXNlOiANCjsgUGF0aFRvRXhlPSRK
YXZhJFxiaW5camF2YXcuZXhlDQpQYXJhbWV0ZXJzPQ0KV29ya2luZ0Rpcj0NCldpbkdldFByb2Nl
c3M9DQoNCjstLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
DQpbT3B0aW9uc10NCkRlbGV0ZVRlbXA9dHJ1ZQ0KTXVsdGlwbGVJc3RhbmNlcz10cnVlDQpGaXhB
cHBEYXRhPWZhbHNlDQpSdW5XYWl0PXRydWUNClNob3dTcGxhc2g9dHJ1ZQ0KU2hvd1RyYXlUaXA9
dHJ1ZQ0KV3JpdGVMb2c9ZmFsc2UNCkhpZGVTaGVsbFdpbmRvdz10cnVlDQo7ICoqKiB0byBleGVj
dXRlIFtGaXJzdFJ1bk9wZXJhdGlvbnNdIHNlY3Rpb24gKG9ubHkgYXQgdGhlIHZlcnkgZmlyc3Qg
cnVuKQ0KRmlyc3RSdW49dHJ1ZQ0KOyAqKiogdG8gYWN0aXZhdGUgSmF2YSBzb2Z0d2FyZQ0KSmF2
YT10cnVlDQo7ICoqKiB0byBhY3RpdmF0ZSB2ZXJib3NlIGxvZw0KRGVidWc9dHJ1ZQ0KDQo7LS0t
LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLQ0KW1NwbGFzaFNj
cmVlbl0NCkltYWdlPQ0KVGl0bGU9DQpUaW1lT3V0PTE1MDANCg0KOy0tLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0NCltUcmF5VGlwXQ0KVGl0bGU9DQpUaW1l
b3V0PTUwMDANCg0KOy0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLS0NCltFbnZpcm9ubWVudF0NCjsgSE9NRT0kSG9tZSRcJEFwcE5hbWUkDQo7IFBBVEg9JVBB
VEglO0BTY3JpcHREaXJADQo7IExBTkc9JExhbmckDQo7IFVTRVJQUk9GSUxFPSVIT01FJQ0KOyBN
WV9WQVI9TVlfVkFMVUV8KE9wdGlvbnMpID0gT3IgfiUyMFxcLyINCg0KOy0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0NCjsgKiogU3RyaW5nIHRyYW5zZm9y
bWF0aW9uICoqDQo7LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLQ0KOyA9IC0tPiByZXR1cm5zIHRoZSBvcmlnaW5hbCBzdHJpbmcgKG5vdCBpbnRlcnByZXRl
ZCBhcyBwYXRoKQ0KOyB+IC0tPiByZXR1cm5zIHRoZSA4LjMgc2hvcnQgcGF0aCtuYW1lIG9mIHRo
ZSBzdHJpbmcgcGFzc2VkDQo7ICUyMCAtLT4gcmVwbGFjZXMgYmxhbmNrIHNwYWNlcyB3aXRoICcl
MjAnDQo7IFxcIC0tPiByZXBsYWNlcyAnXCcgd2l0aCAnXFwnDQo7IC8gLS0+IHJlcGxhY2VzICdc
JyB3aXRoICcvJw0KOyAiIC0tPiByZXR1cm5zIHRoZSBzdHJpbmcgZW5jbG9zZWQgYmV0d2VlbiBh
cGV4ZXM6ICJTdHJpbmciDQo7LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLQ0KDQpbRnVuY3Rpb25zXQ0KOyBEaXJDb3B5PShTb3VyY2UpUGF0aHwoRGVzdGlu
YXRpb24pUGF0aHwoT3B0aW9uKSBvDQo7IERpckNyZWF0ZT1QYXRoMVxTdWJQYXRoMTtTdWJQYXRo
MnxQYXRoMnxQYXRoM1xTdWJQYXRoMw0KOyBEaXJNb3ZlPShTb3VyY2UpUGF0aHwoRGVzdGluYXRp
b24pTmV3UGF0aHwoT3B0aW9uKSBvDQo7IERpclJlbW92ZT1QYXRofChPcHRpb24pIGUNCjsgRmls
ZUNvcHk9KFNvdXJjZSlQYXRoXGZpbGUxO2ZpbGUyO2ZpbGUzfChEZXN0aW5hdGlvbilQYXRoXHwo
T3B0aW9uKSBvDQo7IEZpbGVDb3B5PShTb3VyY2UpUGF0aFxmaWxlfChEZXN0aW5hdGlvbilQYXRo
XChPcilGaWxlfChPcHRpb24pIG8NCjsgRmlsZURlbGV0ZT1QYXRoMVxmaWxlMTtmaWxlMnxQYXRo
MlxmaWxlMw0KOyBGaWxlQ3JlYXRlPVBhdGgxXGZpbGUxO2ZpbGUyfFBhdGgyXGZpbGUzDQo7IEZp
bGVNb3ZlPShTb3VyY2UpUGF0aFxGaWxlfChEZXN0aW5hdGlvbikgTmV3UGF0aFxOZXdGaWxlfChP
cHRpb24pIG8NCjsgQWRkRm9udHM9UGF0aFxGaWxlLkV4dCAoIioiIHdpbGRjYXJkIGFsbG93ZWQp
DQoNCjsgbyAtLT4gb3ZlcndyaXRlIG1vZGUNCjsgZSAtLT4gcmVtb3ZlIGlmIGVtcHR5DQoNCjst
LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tDQpbRmlyc3RS
dW5PcGVyYXRpb25zXQ0KOyBEaXJDb3B5PShTb3VyY2UpUGF0aHwoRGVzdGluYXRpb24pUGF0aHwo
T3B0aW9uKSBvDQo7IERpckNyZWF0ZT1QYXRoMVxTdWJQYXRoMTtTdWJQYXRoMnxQYXRoMnxQYXRo
M1xTdWJQYXRoMw0KOyBEaXJNb3ZlPShTb3VyY2UpUGF0aHwoRGVzdGluYXRpb24pTmV3UGF0aHwo
T3B0aW9uKSBvDQo7IERpclJlbW92ZT1QYXRofChPcHRpb24pIGUNCjsgRmlsZUNvcHk9KFNvdXJj
ZSlQYXRoXGZpbGUxO2ZpbGUyO2ZpbGUzfChEZXN0aW5hdGlvbilQYXRoXHwoT3B0aW9uKSBvDQo7
IEZpbGVDb3B5PShTb3VyY2UpUGF0aFxmaWxlfChEZXN0aW5hdGlvbilQYXRoXChPcilGaWxlfChP
cHRpb24pIG8NCjsgRmlsZURlbGV0ZT1QYXRoMVxmaWxlMTtmaWxlMnxQYXRoMlxmaWxlMw0KOyBG
aWxlQ3JlYXRlPVBhdGgxXGZpbGUxO2ZpbGUyfFBhdGgyXGZpbGUzDQo7IEZpbGVNb3ZlPShTb3Vy
Y2UpUGF0aFxGaWxlfChEZXN0aW5hdGlvbikgTmV3UGF0aFxOZXdGaWxlfChPcHRpb24pIG8NCjsg
UnVuRmlsZT1QYXRoXEZpbGV8UGFyYW1ldGVycw0KDQo7IG8gLS0+IG92ZXJ3cml0ZSBtb2RlDQo7
IGUgLS0+IHJlbW92ZSBpZiBlbXB0eQ0KDQo7LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0tLS0tLQ0KOyBbU3RyaW5nUmVwbGFjZT1QYXRoXEZpbGVdDQo7IEJlZ2lu
fEVuZHwobyk9UmVwbGFjZXwoT3B0aW9ucykgPSBPciB+JTIwXFwvIiANCg0KOy0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0NCjsgW1N0cmluZ1JlZ0V4cFJl
cGxhY2U9UGF0aFxGaWxlXQ0KOyBTcGFjZXJ8Q291bnRlcnwoT3B0aW9uKT1QYXR0ZXJuU3BhY2Vy
UmVwbGFjZQ0KDQo7LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLQ0KOyBbV3JpdGVUb0ZpbGU9UGF0aFxGaWxlXQ0KOyBMaW5lMT1UaGlzIGlzIHRoZSBmaXJz
dCBsaW5lDQo7IExpbmUyPVNvbWUgdGV4dA0KOyBMaW5lWD0NCjsgRU9GPVRoaXMgaXMgdGhlIGxh
c3QgbGluZQ0KDQo7LS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLQ0KOyBbV3JpdGVUb0luaT1QYXRoXEZpbGVdDQo7IFNlY3Rpb258S2V5PVZhbHVlfChPcHRp
b25zKSA9IE9yIH4lMjBcXC8iDQoNCjstLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0tDQo7IFtXcml0ZVRvUHJlZj1QYXRoXEZpbGVdDQo7IEZvcm1hdD1iZWdp
bltQUkVGXW1pZFtWQUxVRV1lbmQNCjsgTXlQcmVmPU15VmFsdWV8KE9wdGlvbnMpID0gT3IgfiUy
MFxcLyINCg0KOy0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0NCjsgW1dyaXRlVG9SZWc9UGF0aFxGaWxlXQ0KOyBNYWluS2V5PU1BSU5fS0VZDQo7IFZhbHVl
PUNvbnRlbnR8KE9wdGlvbnMpID0gT3IgfiUyMFxcLyINCjsgU3ViS2V5fFZhbHVlPUNvbnRlbnR8
KE9wdGlvbnMpID0gT3IgfiUyMFxcLyINCg0KOy0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tLS0tLS0tLS0NCjsgW1J1bkJlZm9yZV0NCjsgUmVnZWRpdD1QYXRoMVxGaWxl
MS5yZWc7RmlsZTIucmVnfFBhdGgyXEZpbGUzLnJlZw0KOyBSdW5GaWxlPVBhdGhcRmlsZXxQYXJh
bWV0ZXJzDQo7IEZpeERyaXZlTGV0dGVyPVBhdGhcRmlsZXwoT3B0aW9ucykgc2tpcCoNCg0KOyBz
a2lwPUFCQy4uLiAtLT4gZG8gbm90IHJlcGxhY2Ugc2tpcCBsZXR0ZXIocykNCjsgKiAtLT4gbm90
IGNhc2Ugc2Vuc2l0aXZlDQoNCjstLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0tLS0t
LS0tLS0tLS0tLS0tDQo7IFtSdW5BZnRlcl0NCjsgUnVuRmlsZT1QYXRoXEZpbGV8UGFyYW1ldGVy
cw0KOyBEaXJDb3B5PShTb3VyY2UpUGF0aHwoRGVzdGluYXRpb24pUGF0aHwoT3B0aW9uKSBvDQo7
IERpck1vdmU9KFNvdXJjZSlQYXRofChEZXN0aW5hdGlvbilOZXdQYXRofChPcHRpb24pIG8NCjsg
RGlyUmVtb3ZlPVBhdGgNCjsgRmlsZUNvcHk9KFNvdXJjZSlQYXRoXGZpbGUxO2ZpbGUyO2ZpbGUz
fChEZXN0aW5hdGlvbilQYXRoXHwoT3B0aW9uKSBvDQo7IEZpbGVDb3B5PShTb3VyY2UpUGF0aFxm
aWxlfChEZXN0aW5hdGlvbilQYXRoXChPcilGaWxlfChPcHRpb24pIG8NCjsgRmlsZURlbGV0ZT1Q
YXRoMVxmaWxlMTtmaWxlMnxQYXRoMlxmaWxlMw0KOyBGaWxlTW92ZT0oU291cmNlKVBhdGhcRmls
ZXwoRGVzdGluYXRpb24pIE5ld1BhdGhcTmV3RmlsZXwoT3B0aW9uKSBvDQoNCjsgbyAtLT4gb3Zl
cndyaXRlIG1vZGUNCjs9PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09
PT09PT09DQo=
"""
DEFAULT_INI = base64.b64decode(''.join(_DEFAULT_INI_B64.split()))

# graphics\x-splash.jpg originale (12433 byte), in base64.
_SPLASH_JPG_B64 = """
/9j/4AAQSkZJRgABAQEASABIAAD//gAXQ3JlYXRlZCB3aXRoIFRoZSBHSU1Q/9sAQwAFAwQEBAMF
BAQEBQUFBgcMCAcHBwcPCwsJDBEPEhIRDxERExYcFxMUGhURERghGBodHR8fHxMXIiQiHiQcHh8e
/9sAQwEFBQUHBgcOCAgOHhQRFB4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4e
Hh4eHh4eHh4eHh4e/8AAEQgA1QEzAwEiAAIRAQMRAf/EAB0AAAEEAwEBAAAAAAAAAAAAAAABBgcI
AgMFBAn/xABdEAABAwMCAwQEBgsKCQkJAAABAgMEAAURBgcSITEIEyJBFDJRYRUjQlJxkRYXGDdV
YnKBlKGzM1NXZ3WVpdLU5CdGgoSGsbTE4TQ1OEN2orLBwiVIVGNlkpPR8P/EABoBAQADAQEBAAAA
AAAAAAAAAAABBAUDAgb/xAAjEQEAAgIBBAMBAQEAAAAAAAAAAQIDEQQSITFRBRMiQWFx/9oADAMB
AAIRAxEAPwC5VFJmjNAtFJmjNAtFJmjNAtFJmjNAtFJmjNAtFJmjNAtFJmjNAtFJmjNAtFJmjNAt
FJmjNAtFJmjNAtFJmjNAtFJmjNAtFJmjNAtFJmjNAtFJmjNAtFJmjNAtFJmjNAtFJmjNAtFJmigx
zRmkooFzRmqN651ZuWrWE1V2vE+zyIFwkMofYmLU0sBw5DQBwnh9UgHpjIBBy7LHu3q9ws97qB+S
tpITz4QVY8ykDBPvxWlj+MyZK9VZUMnyGPHbpmFuM0ZqMNt9ypt+UmNOtK1kclSmeSR9IPn9B/NU
ltutuckqHFgEp8wD0yPzGqOXFbFbpt5W8WWuWvVXw2ZozSUVzdC5ozSUUC5ozSUUC5ozSUUC5ozS
UUC5ozSUUC5ozSUUC5ozSUUC5ozSUUC5ozSUUC5ozSUUC5ozSUUC5ozSUUC5ozSUUC5ozSUUC5oz
SUUC5opKKBKxWeFJPspc1itQSklRAFBWLebQeoNL6juGt9Ntt3e0S5Kpk+3ut953SlElaik9U5J5
jmM8+Vc7ROgNM62bi6qt6JNthuk99bSolIWk4JQ514Mg8jzFWKv99s9vQpxxauIdQlOc1DF23D0n
p9M+Hb7TKYjzFKW4lhOAhauqkjyz5gefP6bdeZkrXUTqfarbi45tuY3Hp3ZWpmrQgWLRcRlclvwq
kFOW2vckfKP08vpru7dW26N3V2c9cZDdylJHfF45LwGTjB5EDJ6dM8sVDe2W7Fuh330O/RVyo/eY
amqbCHlJ/HxyUf1/TUybmbs6NsOkC+w9ElKcZDqQ4DwMA5CVKA8RVkEBKfESD0AJFWZ2sxGj+ul9
ttlkwIV3nx2ZU90MxkDPE6onHq9QMkDPTmOfOvTMu1qhXKFbZlzhRp1wKxCjOvpQ7JKBxLDaScr4
QcnAOB1qrezVnuW5mto2uNW3KXFtEF5D9uiuOZkTXGz4HHT8lsHOEDHl7yp8drq4DTsLQev2lf8A
Meo0JdWPkMvNLS4f+6n66hKW4etNHTYseXD1ZYZMeTNECO61cWlodlEZDCSFYU4Qc8A8XuptaO3Z
0xcNJ2y66qveldM3Gc0496ArUsSUlLaX1tJWl5CglxJKOqeQVlPVJqq+w+nrpZty9vdt7oFHu7kv
VroKcBAXbWVN/nS4laD70muDtnaLVd9JL+FbbDnehbO3qXF9IZS53D6LtM4HUZHhWnJwocxk0Fld
a766is+r9X2uwbZq1JaNJR40q53Ri+NM8DL0cPhYaUglQCQv1Sr1c8sipItG4ujZ1tsUp/UVqtsi
+QWJsKDNmtNSVoeQFIAQVZJ545Z51VDaexbiapka103oiZpiJBumkNNQ7w7dkvF5LTlnShPcd2Cn
OC5ni/Fx5039zNCy4l73Lsfwho5i16ctumYMu9XqLIVLjBEVlttUTuG3FI7xSMODhPJQ95AXbj63
0XIvZscfV+n3bqH1xzBRcmVPh1Bwpvuwri4geRTjIqG9D9oq+3tvSd1vO1km0aa1TdEWq33Zq9NS
QZCnFthKmuBKkjiQvmcckkjPLMWfBFq+Hfh74NifC33Qvofp3cp7/uOLj7rjxxcHF4uHOM866vZv
0NuHrba7bNcy6aZh6IsF8N6iNtNvKuLzrEp/KXM/FgFanAOE+qQTkjFBae26v0nc7nItdt1RZJs+
MFKkRY89px1oJ9YqQlRKceeRypobl7w6Z0xtrftY6fnWjVi7MWA/Dg3VskF19DXiUgL4MceeaeeM
e+qjTmbOhnS910hpiJZNNzNPauTbpa3w5c54bgSAtctSUgDhVgNpyogZ59K2blWjTFq25C7Q0IVw
m7TWWTMjRoLaGHlKukTjfW6leVPFQAIKOY58flQXxg3e0z5823wbpClTICkomR2X0rcjKUMpDiQc
oJAyM4zXuqFOy0oMPbh226DGqmdVyXrvn5YcwWFo9jZQDwj3H21NWaBaKbe4t/mab00i6QYolvG5
W+L3PDkrQ/MZYWE+JI4+FxXDkgcWM8s01NR7uC221c+FpO5TG27NeLi6lyQy0ply3PIZdZX4lD11
EFaSrGElIXk8ISfRTLO4URF2kwZFhvbDcS4RrbKlrSwWWZMhthbTZ4XSo5MlpGUpKQo9ceKsr7qq
5R5jsWFDaadTFiDu5I4lIkynu7bQrgVghsJWpYBOQQQccyDyoqNnt5NNoS42zbb3JmIYacEJphsv
LcU73S2E5WEl1o8KljOAlSSCc4pXd5dJha0xmLpMS3IabUtllBSGVtFwyslYyyjhWhShzC0KAScZ
oJIopoaR3Bsmqbsu22pqcp1v0kuLcbSlKAy42hKj4s4dDiXGzjxIyTw9DzoG7Om5tyYtjMW6emvC
OAwplHEHHH+5W0fHjjZJSpwA+FKgQVE4oJAoqPbTujbZEeyd5bro8LjbbTNcmNx2m2WRcXFMxwtB
eUtJLiCClPHw8Q8RGSNd43f0/Z4i592td4hW43KTa4815LAaky2XnGi0k97lPEppwpU4EJwnmpNB
I1FMGBulZblbIcu1Wy53J+Vdl2hESKuM4tMhMZck5cD3dFPdIzxJcIyoDkc4H907MmIJ7FpvMq3I
scW/SZjTbQbjQ5HelC1hTgWSAytSkpSogDlnpQP6io5b3g00qfKgKiz0y2W+NphLkZ1x8mQ1HSgJ
beUW1qdfZSA6G/X8uFWM73uQbRqnTtsn2ebCF4jzUtwn20elrlNPxG2kIUHC1wqS+4oniIwkcxgg
hIdFN266qahaiFiYtN0uUlDDUmUqI22pMVp1xTaFr4lpJBLbnJAUcIUcdMt87r2cQYsw2S+91cG2
HrV8Wzm4tOyWI6XGvjeQ45LBIc4DwuA4PMUEhUUwY+59ukRZq/gW7xHY8KfJbTKSyA8qE8liQ0ng
cV4kuqSjphWcpKhT2gel+gx/TiyZfdJ78spIQV48XCCSQM5xkmg9FFJmjNAtFJmigTNYOoS4goUO
Rpc0ZoG/c9LxJmcnr5EU1LltXbJZJU02SfdUl5ozQQ8vZWzqVkx0fUK59z7Penbpe7bcp5ddTAzw
x1EFpznkcQ88HPLpzqcc0ZoGtZNHQbYgJYbQjAxyFenWGi9N6w0y5pvU9uFytjriHVsqdW3lSSCk
8SFJUMEeRpwZozQcNekNNL1rH1mbU38PR4Jt7UsLWCmOVFXBwA8HUnnjPPGcU37Ps5ttaIi4lu03
3DLlkfsKk+nSFZgPOredZypwnxOOLVxesM4BAAFPzNGaBt6M0JpPR0uZL03afQXpsaHFkK9Idc42
orXcx04WogcLfhyME9VZPOuRq7Z3bPVuqkao1FpKJcLungzIW66kL4MBPGhKgheAAPEDyAHSn3mj
NAz/ALWGhfwF/jH9lH/K3/8AnP8A+I9f/uep+LXZ0VpixaM0zE01pqB6BaofH3EfvVucHGtS1eJa
lKOVKUeZPX2V180ZoI6tuxu01t1KvUcHRUKPcVh5KlIddDRS82ppxPc8fd8KkLUOHhxz6ZrRB2C2
gg2i7WmJouO1Eu6ENzkiXI4nEIcS6lIWXOJCeNCFYSQDwjOakzNGaDjQ9K6fh6xn6vi2/ub3cI7c
aZJS85h5tHqBSOLgJGMBXDxY5ZxXbzWOaM0Hlu9tg3eIiLcGO+ZbksSkp4ynDrLqHmlZBB5LbQcd
DjByCRXGmaF0rLYUxItalNKbuDS0iS6AtE5ZclpVhXiS4s8WDkJIHDjAw480ZoGda9vLNG1Bc7xL
emzlyrgxNYZdmPltlTUVhhBUguFLqwWOMOLTxAqHPKQa7sfTtnYebfRGcW63ITJDjshxxRdSx3AU
oqUSo93y555+L1uddTNGaBvRND6UiXlu8R7M03PanyLih4LXkSH0BDy8Zx4kgDHTkCADzrzW/bnR
NvY7iHYGGm/g5+2cIcWR6K84XHG+auhUonPUZOCAadWaM0HBsujtN2V516024wnHWojLi2X3ElTc
UcLKSeLokciPlDkriFYRND6UiXlu8R7M03PanyLih4LXkSH0BDy8Zx4kgDHTkCADzpw5ozQN2Lof
SsWJHisWvgZjxrdFaT6Q6eFqA6XYiclWTwLUTk81dFcQ5VybZthpxpmSLsmRdXnrjNnIU5KfS3HV
IkuPgtN94UtOI7wJDqAlXIqyCoinxmjNBxoelrJF9BKI8l1cCYqdHdkTHn3A+plbJWpa1lS/i3Fp
wokAEYHIY4De2GnBd++WmQq1NWaDaI9tTKfQ0lmKt8pDmHMPpIeSnhcCvUOc8Rp8ZozQNFjbTRbL
KGU2ySppuKqGw25cZK0R2VONOcLQU4Q1hbDSklHCUlCeHFel/QelZEZDEm3vSAhh9hLj019x3hec
adcPeKWVlfGwyoLzxJKBwkU5c0ZoODO0fYJs9mfJjy1yWuXeCe+kuJDhcCHML+NQFqJShfElOSAA
DivJF290hGUktWtzDa2VspXMfWmP3T6JDaWkqWQ0gOtNq4EBKTwJBBAxTpzRmg4H2GaZ75h74N8b
Dsh1s9+5yVIlty3jji58T7SF4PIY4RhJILhzWOaM0GWaM1jmjNBlmisc0UGOaM0maM0ER7x9oDSu
1WpGrHqXT+p3FvsB+PJiRmFsPJzg8KlPJOQeRBAxy8iCWR92htf+AdY/ocb+0VIPaa2vY3S22kW5
htAvkDik2p1WB8aBzbJ8krA4T5A8J+TUIdit/b/VNpm6C1hoLSzup7MVKQ7MssdT8lniwoLKkZK2
1HBzzwU+wmgd33aG1/4B1j+hxv7RR92htf8AgHWP6HG/tFTH9qza/wDg10Z/MUb+pR9qza/+DXRn
8xRv6lBDn3aG1/4B1j+hxv7RWTXbO2tW4lCrJq9sKIBWqHHwn3nD5OPoFTD9qza/+DXRn8xRv6lN
fdPYjb/VmhLnZbPpLTtiubrfFCnQraywtp5PNOVISCUE8lD2E+eKCUbbOi3K3xrhAkNyYklpLzDz
ZylxChlKgfMEEGvRmqodiPcWfbpk/ZbWHHGutqdd+DUPHxAIJ72P7yk5Un3cXkkVa7NAua4mu9U2
jRekrjqe/Plm3wGS44UgFSz0ShIJGVKJCQMjmRXazVMe0zqa7b0by2vZfRj/ABW+DKxPfTzbL6Qe
8WrHVDKeIe9RUOfhoH392htf+AdY/ocb+0UfdobX/gHWP6HG/tFSrYNm9rbRZIVrToHTMwRWEtek
TLSw8+9gY41rUglSj1Jr3fas2v8A4NdGfzFG/qUEOfdobX/gHWP6HG/tFH3aG1/4B1j+hxv7RUx/
as2v/g10Z/MUb+pR9qza/wDg10Z/MUb+pQQ592htf+AdY/ocb+0VJmye8Vh3abuMjTlk1BEiQClD
sm4MNNtqWrnwJKHFEqA5nlyBHtFVl7VrOmL7uPZtntr9FaaiXYyUenSrfa2GV96oeFrvEIBCEJJW
vy6Z9U1bfafRFr260FbdKWlIU3Eby89w4VIePNbiveT5eQwOgoHXmjNJmjNAuaxddQ02px1aUISM
lSjgD89Rh2gtyxt7arSlhZTLuMrhJSlKlojowXVJCsp4vEkDII5+6q7bu3/VUeVHuT+qX7/YbgC5
brghWGljzQUdG3E9FIwMVc4/E+3U2tqJV8vI+vtEbXZQsLSFJUFJIyCDkEUuaoLpHeDWGmZKPgi8
PKa4ucV0d40v3cJ6fSMH31YHTPaAfnWAuXTTPotzGAgIf+JX7VYPiT+Tz+mul/jsu9Y/1DnHNxxG
79k85ozUCMbuahdkd4VwwjOe7DPh+jrn9dPLT260GSpLd2iGOT/1rJ4k/nT1H5s1GT43PSN63/xF
PkMN51vSSc0ZryW24wrlHEiBKakNH5Tas4+n2H6a9WaozExOpXImJjcFzRmkzRmoSXNGaTNGaBc0
ZpM0ZoFzRmkzRmgXNGaTNGaBc0UmaKDHNGaxzRmgyzVO+1vo+67ablWrfLRKO5CpafhJCB4ESOnE
oD5DqcpV7888rq4Wa5erLDbNUaauGnr1HEi33BhTD7Z6lJ8wfJQOCD5EA0Hi201jate6ItmqrMvM
ac0FFsnKmXByW2r3pUCPfjPQ0481SvYC/wB02G30uW0urZB+BLpIT6HJXybDiuTL48glxOEK9igM
nwmrpZoMs0ZrHNGaCqHbX2+uFlu9u3t0bxxblbnmvhNTI5gpIDUjHnjkhXtHDyxmp72S3Ct+5m3d
v1PC4G3lp7qdHSc+jyEgcaPo5gj2pUDTrusGHdbZKtlxjtyoctlTEhlwZS4hQIUk+4gmqU6Nuczs
v9oOdpq9vvq0VecLQ+UlWGST3T2B1Ug5QsDqMnB8NBP/AGsN1k7ZbcuJt76U6iu4VGtqQfE1y8b/
APkAjH4xT5ZpvdivapWitFK1dfGD9kWoGw4e8HjjxT4kIOeYUo4Wr/JB5pqKdsbbP7SXaFm681BG
cGkbE4kMRnRlKkpJLMf2Ek5cc69SOihV180GWaM1jmjNBlmo37RW5sXa3beXe8trusjMa1sK594+
RyUR5pQPEfoA6kVIUl9qNHckSHUMstIK3HFqAShIGSST0AFUlT6Z2ou0hk98NC6e+lIMcK/Ut9Q+
kJH4lBIPYf2zlQ7dK3Y1Slx+933jVCU/zWlhasreOflOnz+aM9FmrP5rVHaajsNx47SGmWkBDbaE
gJQkDAAA6ACs80GWaM1jmjNBXrtn7dan1babXqHTLfpi7Q28mVDCgFqbVwnjRnqRwnI6nljpVX9F
W/Ur8OTAkTmotqkf8oiSFZ41DooIz4VjyUMHy6ZFXO7VUybD2neMNbiEuzGW3lIOPBknB9xISKgG
33LS2uLe1bL03A05qNtPDFurLKWokv2JkoSAEK/+YkfSOVa3DpE4+q/eGZy8kxfpp2k04FssdlAQ
yrvnvlOesr6+g/NXWiyI7hAafTn2K5GvW1tnrNbdx4LXxP29wJfjBwF0pIylaR0Ug88EE5wcZxTR
XxtOKadQpC0EpUlQwUkdQRW9hyY5jVJ8MXLTJE7tB7sOOI8yK6UWY6nHipiQbrKjYCV8aPmr5j/h
ThtN1TPkNxWIEl2U4cJbZTx8Rrpbxt4r37HxZb/Pt8hL8OS6w6PlNqIP/EVMOgNc3q6N8Nwt6X2g
MelJ+Lyfo6H82KYmidBqPBKvSQV9RGSrIT+UR1PuHL3mpatFtShCEIbCUpGAAMACvnufysN/zWNz
7bnC42Wn6tOo9HFFltyEgpBSfYqt+a497vVj0pbfTr1MRHSf3Nvq46fYlPUn9Q88UydFboS9T7gO
Wh20ot1rXGUuItzJdccSU8lH1eaSo8I6Y6msnX9afVG9JOzRmsc0ZqEss0ZrHNGaDLNGaxzRmgyz
Rmsc0ZoMs0VjmigxopKKBaKSiggntk7UnX+gvh20R+PUdhQp5gIHjksdXGvaSMcSfeCB61ersg7r
/bG2+Tb7rJ49R2RKWJnErxSG+jb3vJAwr8YE8uIVNmTVK96bNcez1v5b9zdMRlfY3eHlekxm+SAV
HL8c+QCh8YjyBHIeCgurRXO05ebdqGwwb5aJKZMCcwl+O6n5SVDI+g+RHkciuhQLUU9p3ahvdXQB
hQwy3f7eov2t9w4HEccbSj5JWAPoISfI1KtFA0toNCWzbjQFu0rbOFfo6OOS+E4Mh9XruH6TyA8k
hI8qd1JRQLRSU1N2NcWzbvQdy1VdVBSIreGGeLCpDx5IbHvJ+oZPlQQb23dy5UaBE2n0spx+9X0o
TOSxzWllasIZGPlOHy+aMdF1LPZ420i7XbbxLGA2u6P4k3R9PPvH1DmkHzSgYSPoJ6k1BXY60RdN
aayue+WtQZEl+S4LZ3ieS3T4VugHolA+LQOg59OEVbmgWikooFoJxSVivpQcjWun4GrNLT9P3EqE
eY3wlSfWQoEFKh7woA/mqj+4eib/AKFvRt16jEIUSY8pvm0+keaT7faDzFXvKwDjJrmansVn1PZn
rRe4bcyI6OaF9UnyUk9UqHtFWePybYZ1/FfPx4yxv+qi7Zbq3TTDsaLPU5MgM+FlXV2Ok9Upz6zZ
82zy5AgpIBqZb9pTRO8NoFzsMyLB1ApBLa0HCXyBnCh1PvBHGn3jGYe3l2gvGhnnLlA725WAq5SA
n4yPnol0D6uIcj7icVy9jFyXddMR2ZLrbRQp1aEnksoGUk+8HBB6gjlV681mPtxzqYUqRaJ+q8bi
XStu1eq1agetd1hqtiY6+F15wZCh7W/ng+3p+flU46F0ZatPRg1AjfGKGHH183HPpPs9w5U8Wri/
c7emNc47ch5A+KkDwrT9PtrJ56Jao3fSSc4ylCep/wD721Tz8zLn/Mz29LeHi4sHePPt7bdCShHG
vCUpGSTyAFMjXe7kGzFVt0w0ifM9VcxQzHZPux659/q+89KaGutcTb+6u3QXOGIDgoaPgP0n5Z/V
XNsNjKyFLTxE9SRVbtDvubf5DGOxcL7cTdbtMdnyneZdcVnl7E+QHuHKnpZrGhaEoW0FA+RGaS16
VdQQ9bnfRnepQRxNr+lP/mMGnVZprdveRHv0Y21Z5JfVzjr/AMv5P+Vj6TUTO3qIiPDr2Nu8w20o
YlqfaH/UySVj6Av1h+fI91OFmYcBMphyKs8hx80KPuUOX5jg+6vdAhthtLgKVJIyCDkEV7ilJSUl
IKSMEEcjUJc2imNuzudpbbxyPb1MzrrfZYKo1mtbffPqQASVlOfAgYPPz54BwcOXSl6jaj0xa7/D
Q4iPcobUtpDmOJKXEBQCseYzg++g6lFJRQLRSUUC0UlFBjmjNJmjNAuaM0maM0C5pr7qaKte4WhL
lpS7ABqW38U8E5Uw8OaHE+8H6xkdCac+aM0FRex/ra66E1zdNjtaqMd5qS58GlavCh4c1NpJ+Q4P
Gg9Cc9eMVbvNVk7bm2kmda426mmEuM3uxcKpqmOS1sJOUvDHymjzz80k58IqUezpuZG3Q24i3hSm
0XaNiNdGE8uB4D1gPJKx4h9JHkaCSs0ZpM0ZoFzRmkzRmgXNUr3gu9x7RO/8DbjTUlY0xZnVekym
+aDwnD8j2HH7mjyJPXC6lrtk7rHQmhfsds8gp1FfkKaaKD448fot3lzBPqp95JHq10eyRtUNt9vE
y7nH4NR3lKZE7iHiYRjLbHu4Qcq/GJHPAoJb0/abfYbHCstpjIiwILCWI7SeiEJGAPefafM8692a
TNGaBc0ZpM0ZoFzQedJmjNBqdazzFaFJUnrXrJx1Na3HWx6yhQeV1KHWlsuoS42tJStChlKgeoIP
UVCeodpk6X1rE1roxhaojThM+1NjKg2oELUyPPAOeD3eHyFTTIlR0ZPEPrrmSr9EY6qH116rea+H
m1It5FoZZdhplsqS4ypHGlSehGM5qMtzNa/Y7MjN3e0N3SxXLjalo6OIUMFJSenQq5cunUU8XNWW
2BJW80Pins+kMA4S5nqofNX7/Pz8iGBrmdpjUFqfhy5jfAFcQSs8DqVDopIPMn3gEH31Ndal5tvc
PXYdN6evMUXTR9wRMi/LjrOHWT80g8/r/XTusNh4VBK0FJHUEVW2B8J6ZuKLjZbi6ysE8K0clhOe
i09COnLmPbU47dbvRZimouom2okrkBIA+Jc+nzQf1deY6V4dEt2qzpSkeADFdpUCK5GVHfZbdbUM
KStOQa12u5RJjSe5WkFQBAzyI9x869MuRHhxXZct9qPHZQXHXXVhKEJAyVKJ5AAeZoGjK0zd7GtU
nRtwDLeeJVtlZXHV+Tzyg/QR781G+rN7b5c1ydIaGsiUapZWWbjNfcS7CtflxcQ/dHOuEEAgg5BA
wefr/cq7bhNyrdo24u6f0WzxC4ajUe6emJT66Y3F6jfIgun346HNadxtx4a7YnQe2sRcKylXdOPM
pIemqPLA+VhXmT4ldDgciHq19r2Fpkz7VpG5v3bUM4kXnU7y+N95R9ZLSvIeQI5AAYyfFVxuz7b7
natltKwLw0tma1ATxtrGFIBJUlJHkQkpBFQ92Yuz0xYfRdY67jNvXfk5CtqwFIieYW4Ohc9g6J96
vVs3mgXNGaTNGaBc0ZpM0ZoFzRSZooMaKxzRmgyorHNGaDKisc0ZoG3ulqyzaJ0FdtR39KHYUZhQ
MdWD6SpXhS0AepUSB+ck8garX2AtJ3r4Q1Br9Sl22xzQqJGgt57uQsL4iocWTwt+qD1JUoZ5HPK3
3vlz353ztu1OlJB+ArVIV6XJR4mytPJ58+RCBlCfaonB8Qq3el7JbNNadgWCzRxHt8BhLDDY8kgd
SfMnmSfMkmg6lFY5ozQZUVjmjNBSztQWydoDtK2Hcu/xl6g07KkMvNNOjIZLIAUwMYGU/uic8iTz
zhVXJstzg3m0RLtbJKJUKYyl+O8g8loUMgj8xpt7v6Ftm4+gLjpW5cKO/TxxXyMmO+n1HB9B5H2p
Kh51Xzsba7uWmNSXLZHWfFGmw33fg0On1VpJLjAPmDzcSeh8XtFBbOisc0ZoMqKxzRmgyrW6vhFZ
ZrW6kKFB4pMlQzjNcuXJdwcKNdR+PmvC9FJ6igbdxdfOTxKptXL0hWeZp+PQgoHIrwP2pC/k0EW3
CI+snmquHKtkgqPI1L79iQr5P6q8jmnkn5P6qCG3rQ8TzSTWlFodScpSQamNWnEH5H6qwOmWz8j9
VAydH6mvmmloaQpTsTPOO4Tw9efCfknr0/ODXk3i3MtGoNVWyw6puUmFpSJaTcZMRSiBOlh7hS0v
h5uISkBQT0JOT05SAdMJKSktBST1BFRL2gNo71qC32+ZpmJ6VLjOKQtguJSSheOYUogciByJ8zQR
BuZuRetwZzWn7FDeiWbjS1EtzCfG/jknjCevlhI5Dl1xmpp2B2pj6OcZv97ZalX4jLaT4kQ8+SfI
r9qvLoPMlw7J7MQtEwkzZobm355GHZGPCyD1Q3ny9qup9w5VLMWzpGCQB+ag9ltuLq8cXEK7ceUs
gZNc6PDS2BgV7WmsUHQZc4+Vba80YYUforfmgyorHNGaDKisc0UGOaM0lFAuaM0lFAuahPtdbqjb
zQCrbapHBqK9JUxEKT4o7XRx73EA4T+Mc/JNS3qO827T1hnXy7yUxoEFhT77qvkpSMnHtPkB5nAq
oWydmuO/++9w3P1RGV9jtneT6LGc5oKk82I48iEj4xftJ5jx0Eu9j7av7X+gRebtH4NRX1CXpAWP
FHY6ts+0HnxKHtIB9UVOOaQ8zk0UC5ozSVg862yyt55xDbbaSpa1nCUgcyST0FBszRmkooFzVYO2
tt1MSmFu/pMOR7zZlNm4LYGFltBHdvj8Zs4BPzSPJNWerVLjsS4j0SUy2/HfbU2604niStChhSSP
MEEjFAx9hdxoW5u3cLUDXA3PR8RcY6T+4yEgcWB81WQoe446g0/s1Sm1uS+zJ2inLfIW8dD3/HCt
WSAwVHhWfatlRIPmUknHiFXTacQ60l1paVtrSFJUk5CgehB8xQZ5ozSUUC5ozXkus+JarXKuc97u
YkRlb77nCVcKEglRwMk8geQ501NN7q6B1Heo9ms1+9JnyeINNeiPo4uFJUeakADkD1NA9Tg9RWCm
0nyrOig0KjoPkK1qiIPya9dFB4DCR801gYKPZXSooOX6Cj2Gj0JHs/VXUooOaIaPm0voTZ+RXRpl
ak3V0Dpy9SLNeb96LPjcIda9EfXw8SQoc0oIPJQ6Ggc6IiU9E1tTHHsr0JIUAQcg8waWg0pZArYl
CRWVFADA6ClzSUUC5ozSUUC5opKKDGisc0ZoMqKxzUcdojcuNtjt1Ku6VIVdpOY9rZVz43iPXI80
oHiP0AeYoIS7XGsrprzXVr2Q0Ur0h1ySj4SKFeFb3VLaiPkNjxr9hA80GrI7Y6NtWgND23StoALM
NvDjpGFPunmtxXvUcn3DA6AVCHYq22kW20Sdz9Spcevl+ClRFP8ANaI6jxKdOflOnnn5oHzjVks0
GVFY5ozQZVWDtrbjzO6i7S6TD0q8XYo+EG4ySpzu1H4tgAc+JZwSPm4HRVTdvBru27c6BuGp7hwr
UyngisE4Mh9WeBsfSeZ9iQT5VBHY30Ncr9e7jvbrLikXG4vOi2FweaiQ6+B5Dq2keQCvdQPHsc7p
nXGh/scvEgq1DYkJacKz45EfohznzJHqq94BPrVO9U47Qtgueye9Nt3e0jHItNykn02Ojk2Hlc3W
lexLqcqHsUFYxwirYaR1Ba9VaZt+orM+H4E9hLzK/PB6pI8lA5BHkQRQdeisc0ZoI37Ru2cfc/bm
Tam0tpvMPMm1PK5cLwHNsnySseE+QPCfk1HHYq3Mfu1kkba6kWtq+WEFMVL/ACW5HSeEtkH5TR8O
PmlPzTVj81UntaaPum3+4Fr3w0WjuFCUj4TShPhQ/wBAtQHyHU5Qr3+9dBbiim1trrG1680TbdUW
hXxExrK2ycqZcHJbavelWR7+vQinHmgbW7P3r9UfyTJ/ZqqqPZz+/Pp78t79g5VrN2T/AIMNT/yV
J/ZqqqfZ0+/Np/8ALe/YOUFzp8uLAhPTZshuPGYQXHXXFYShIGSSaii4dojQEWUpllq8zUJOO+Yi
pCD7xxrSf1V1+0iXjs5eUsBZWtTCcJGSQXkZH1VX/a2yWl3QOvbhe4bAkRbcPRFymhlDikucPAVD
koqCenPpQWTsO52k75pS6ahtkp59m1x1vy43d8L6EpSVY4ScHIBwc4z514Nut39M65vb1ptUO7R3
2YypKlSmm0oKUqSCAUrUc+IeXkarXs24tLetWwohC9KzSoeRI4Mf6zXf7J/3xbh/Iz/7RqgmfRm+
OktVakiWGBAvTMmVx8C5DLQbHChSzkpcJ6JPl1rmRu0boN54NuQr9HSQT3jkZspGASB4XCefQcup
54HOoJ7P333bJ/nH+zuVp2Lt0K7brWS33GMzKiurd42nmwtCsMrIykgg8wDzoLK6M3t0Tqm9tWeM
ufBlPq4GBMZSlLqvJIKVKAJ8s4z0617Ne7u6M0bcVW24yZMqegAuR4bQWpvIyOIkhIOPLOaq/Cjs
w9+GYsZtLTLGp0ttoQMBKRKwAAOgAFZXFpFw37fjzUh9p/U5acSscQUgyeEgg9RjligshpDfDQup
LqzbGnp1ukvqCGRNZShK1HokKSpQBPvxVd+0Z9+fUP5bP7BuvLvhBiWbdm9Q7XHaiMMONFptlAQl
BLSFcgkADmSeVbu0ESd3r4TzJ7gn9HboJ5h9oTQHpTUJabuhsYQZSoqe6HvwFceP8nNPbWe4OldJ
WiLc7rcklqYnjiIYT3i304BykDywRzOBzHOqxdpOzWyx66hRLVBjQ2F2plxSGGktpKitwE4SAM4A
5+6ufvK4tTei21KJSnSsIpBPTPHn/UKCeIPaJ0BIlJZdZvURBOC89FQUD3ngWpX6qcWvd19L6Oh2
mZLTNuEe7NrdiuwEIWkpTw8yVLT14xjGeh6VXXeKzWy2aF28lwYMeO/OtRckraaSlTquBk5UQMqO
VHmc9a52uVqXtHt4VqKsC5AZ9gfTignZfaM0ElllYiX1SnAeJAjN8TfMjxZcx5Z5E8j7eVSVo/Ut
n1ZY2rzZJQkRXCUnI4VIUOqVA9CP+PSqoajs1sY7Oemb01BjIuEi6utuyEtJDi0gv8irGSPCnkT5
VLPY9P8Ag9ug/wDqy/2TVBN1FY5ozQZUVjmigSikooMJT7MWM7JkuoZYZQXHHFqwlCQMkknoAKpj
CRK7TXaJVJdS8ND6fxyOUgsBXJPuW8oZPmEg/MFO/ty7p/BNmTtxZZOJ1wbDl1WhXNqOfVa9xX1P
4o9iqi7ZLtFWva7RDWnbft56Y+pxT0yaq792qS4fMp7g8ICQABk4x7STQXyabbZaQ0y2httCQlCE
JwlIAwAAOgFZVUT7tP8Ai1/pz+70fdp/xa/05/d6C3dBIAyTgVUT7tP+LX+nP7vTd3H7V941fo6f
pmx6RVZZVyR6OZaLkZCwhXJSUJDSfEoeHOeWTjnjAdDXs6b2kO0FE0dZpDg0fYlKL8ls+FTaSA6/
7MqOEI68sHzVVxLXBh2u2xbbbozcaHEZSywy2MJbQkAJSPcABUYdmDa9G2e3bTM1lIv9z4ZNzX5o
VjwM59iASPyio9MVK9BwtwNKWrW+jrlpe8t8USeyUFQGVNL6ocT+MlQBH0eyqw9lnVV12w3Oumye
s3O6bdlEW9xR8CXyMgJJ+Q6nhUn8bHLKjVu6rx20dsXdRaYa1/p9taL9p9HG8WeS3oqTxEgjnxNn
Kx7ir3UFiKKpvYu2XcIlmhxbpoVFxnMspQ/LRdu5D6wMFfB3KuHPXGTXt+7T/i1/pz+70Fu65+pb
LbdR6fn2G8RkybfPYUxIbPmlQ6g+RHUHyIBqqn3af8Wv9Of3ej7tP+LX+nP7vQeLY+9XLYbfO47W
apkn4Bur6fRJK+SONXJl8eQCxhCvYoDJ8Jq5FfPHtB72Wvdu225Lmh/ge6W9w9zOTc++JaV6zak9
0nIzgg55EH2mrQ9kbdP7YOgU2y6yePUNlSlmUVK8Uhro297yQOFX4wz8oUEjbs/ew1P/ACVJ/Zqq
qfZ0+/Np/wDLe/YOVavdj72Gp/5Kk/s1VTTbrUn2Iazt+o/QvTfQ1LPcd73fHxIUj1sHHrZ6eVBc
3dHUTelNC3K/ORUyjGQnu2lHAUtSglOfdlQz7qqmyzqfc6PqG/XS8fEWSIqUpnhPAPCspQhAICR4
CCrr061J1517N3d2r1ZbrfpxcOTCEVxLaJPfl4F0qIA4E4IDfTnnNRJoXU9x03adTadZsjsx++xB
EUMqStggLGeEJJVyWeXLoKD0bOf45f8AZSd/6KcXZP8Avi3D+Rn/ANo1XF2LhyLjcdUwIqON+Tpm
Y00nOMqUWwP1mvJtbfrzoTWchxrTsmfPeiuQ/Q1BSHAVFJBwEk8ikcsc6DPs/ffdsn+cf7O5Wzs6
ffm0/wDlvfsHK19n/wC+5ZP84/2dytnZ1+/Np/8ALe/YOUGsf9IP/Sv/AHuj/wB4T/Sv/e6B/wBI
L/Sv/e69m41lvuj92JOoHrY89GRdvhBl0JPdOfG95wlQ6Hy9vn7KB7bxa30zaNyLvbpu39tushpT
feS3loC3CWkHnltRGAcdfKo+7QmDvBfSkYTljA93cN1rurd73T3Fk3WBZnmfhB5vjCMrbYSEpRlS
8AdE58snkBWztBpKd374k9QWAf8A8DdA4e1h98aB/I7H/jdpu7x/4m/9lIP/AK6cXav++Lb/AOR2
P/G7WjdnS95l6X0ZqCFBflRBp2LHdLSCotlKSrJA54PF16cveKDj6i0JZNO6c07d7xqK5D4chiS0
1FtSHO78KFEEqfTn1wAcc8HkK27johN7XaBTbpD8iN/7S4HH2A0s/HpzlAUoDnn5R/8AKvBqnUl0
1taNMafi2J7vbHEMRHccTq3+SBnhA8PJA5c/Ou1u5ZJmntutAWu4I4JLbU1bic54StxtePzcWKCc
+zrCjTdlrIiU0HEpckKTnyPfuVJMGFGhIUiK0G0qPErHmaj3sz/eZs35cj9uupJoFopKKBaKSigx
zRmkzRmg2IedQMJcUB7Aay9If/fV/XWnNGaDd6Q/++r+uj0h/wDfV/XWnNGaDd6Q/wDvq/rpDIfI
/dV/XWrNGaBcmjNJmjNAuaUEg5BwRWOaM0G70h/99X9dHpD/AO+r+utOaM0G70h/99X9dHpD/wC+
r+utOaM0G70h/wDfV/XWK3XF+usq+k1rzRmgHEpcQULGUnqK1ejtexf/AN6v/wB1tzRmg1pYaHF4
M8QweI5yPZzrD0KNw8JaBT83Jx9Vb80ZoNaGGkKCgnmBgZJOPrrAwopGO5Tw5zw+X1VvzRmg1CMy
MeAnHQFRIpUx2UlJCT4emVE4rZmjNBq9GZ+ZyznHEcfVSux2XVhbjaSodFef11szRmg1IjMIc7wN
jjHRR5n9dKqOyoqJSfFzOFEA1szRmg1qYaUri4SDgDkSP9VC47K2g0ppKkDoCOlbM0ZoNJhxjjia
CsdAokgVm4y2sgqTzAwCCRy/NWeaM0CNoS2nhQMDOayzSZozQLmjNJmjNAuaKTNFAlFFFAUUUUBR
RRQFFFFAUUUUBRRRQFFFFAUUUUBRRRQFFFFAUUUUBRRRQFFFFAUUUUBRRRQFFFFAUUUUBRRRQFFF
FAUUUUH/2Q==
"""


def bundled_custom_file(name):
    """File incluso da un build personalizzato (build_custom.bat), come i
    file che wPP compilava nel launcher di ogni programma con FileInstall:
    graphics\\x-splash.jpg e files\\x-default. None se non presente."""
    base = getattr(sys, '_MEIPASS', None)
    if not base:
        return None
    p = os.path.join(base, 'custom', name)
    try:
        with open(p, 'rb') as f:
            return f.read()
    except OSError:
        return None


def default_splash_bytes() -> bytes:
    custom = bundled_custom_file('x-splash.jpg')
    if custom is not None:
        return custom
    return base64.b64decode(''.join(_SPLASH_JPG_B64.split()))


# ==============================================================================
#  Errori fatali AutoIt
# ==============================================================================

class AutoItFatal(Exception):
    """Errore di runtime AutoIt: l'originale mostra un MsgBox "AutoIt Error"
    e termina con codice 1 (FEDELTA': riprodotto, anche se e' un bug)."""


ERR_SUBSCRIPT = ('Array variable has incorrect number of subscripts or '
                 'subscript dimension range exceeded.')
ERR_NONARRAY = 'Subscript used with non-Array variable.'


class _Exit(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def rows(arr):
    """Righe di un risultato IniReadSection (errore fatale se non e' un array)."""
    A(arr, 0)
    return arr[1:]


def A(arr, *idx):
    """Accesso ad array AutoIt con lo stesso errore fatale dell'originale."""
    if not isinstance(arr, list):
        raise AutoItFatal(ERR_NONARRAY)
    cur = arr
    for i in idx:
        if not isinstance(cur, list):
            raise AutoItFatal(ERR_SUBSCRIPT)
        try:
            i = int(i)
        except (TypeError, ValueError):
            raise AutoItFatal(ERR_SUBSCRIPT)
        if i < 0 or i >= len(cur):
            raise AutoItFatal(ERR_SUBSCRIPT)
        cur = cur[i]
    return cur


# ==============================================================================
#  Primitive stringa con la semantica AutoIt
# ==============================================================================

def alower(s: str) -> str:
    """Minuscolo solo ASCII (come _stricmp della build ANSI di AutoIt)."""
    return s.translate(_ALOWER)


_ALOWER = {c: c + 32 for c in range(65, 91)}


def ieq(a, b) -> bool:
    """Operatore '=' di AutoIt fra stringhe: case-insensitive."""
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    if isinstance(a, (int, float)) or isinstance(b, (int, float)):
        return au_number(a) == au_number(b)
    return alower(str(a)) == alower(str(b))


def au_number(v):
    """Number() di AutoIt: prefisso numerico della stringa, altrimenti 0."""
    if isinstance(v, (int, float)):
        return v
    m = re.match(r'\s*([+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?)', str(v))
    if not m:
        return 0
    t = m.group(1)
    try:
        return int(t)
    except ValueError:
        return float(t)


def StringSplit(s: str, delims: str, flag: int = 0):
    """StringSplit: ritorna (array, error). array[0] = numero di elementi."""
    s = str(s)
    if delims == '':
        parts = list(s)
        return [len(parts)] + parts, 0
    if flag == 1:
        parts = s.split(delims)
    else:
        parts = re.split('[' + re.escape(delims) + ']', s) if len(delims) > 1 else s.split(delims)
    if len(parts) == 1:
        return [1, s], 1
    return [len(parts)] + parts, 0


def StringInStr(hay, needle, casesense: int = 0, occurrence: int = 1) -> int:
    hay, needle = str(hay), str(needle)
    if needle == '':
        return 0
    if not casesense:
        hay, needle = alower(hay), alower(needle)
    if occurrence < 0:
        pos = len(hay)
        found = -1
        for _ in range(-occurrence):
            found = hay.rfind(needle, 0, pos)
            if found < 0:
                return 0
            pos = found + len(needle) - 1
        return found + 1
    pos = -1
    for _ in range(occurrence):
        pos = hay.find(needle, pos + 1)
        if pos < 0:
            return 0
    return pos + 1


def StringReplace(s, search, repl, occurrence: int = 0, casesense: int = 0) -> str:
    s, search, repl = str(s), str(search), str(repl)
    if search == '':
        return s
    flags = 0 if casesense else (re.IGNORECASE | re.ASCII)
    return re.sub(re.escape(search), lambda m: repl, s, count=max(occurrence, 0), flags=flags)


def StringLeft(s, n) -> str:
    n = int(n)
    return '' if n <= 0 else str(s)[:n]


def StringRight(s, n) -> str:
    n = int(n)
    return '' if n <= 0 else str(s)[-n:]


def StringTrimLeft(s, n) -> str:
    n = int(n)
    return str(s) if n <= 0 else str(s)[n:]


def StringTrimRight(s, n) -> str:
    n = int(n)
    return str(s) if n <= 0 else str(s)[:-n] if n < len(str(s)) else ''


def StringMid(s, start, count=-1) -> str:
    s = str(s)
    start = max(int(start), 1) - 1
    return s[start:] if count < 0 else s[start:start + count]


def StringIsDigit(s) -> bool:
    s = str(s)
    return s != '' and all('0' <= c <= '9' for c in s)


def StringIsInt(s) -> bool:
    return re.fullmatch(r'[+-]?\d+', str(s)) is not None


def IsInt(v) -> bool:
    """IsInt di AutoIt: vero solo per variabili numeriche intere.
    FEDELTA': le stringhe (anche "3") danno sempre False."""
    return isinstance(v, int) and not isinstance(v, bool)


def Dec(h) -> int:
    try:
        return int(str(h), 16) if str(h) else 0
    except ValueError:
        return 0


# ==============================================================================
#  Win32 via ctypes
# ==============================================================================

k32 = ctypes.WinDLL('kernel32', use_last_error=True)
u32 = ctypes.WinDLL('user32', use_last_error=True)
shell32 = ctypes.WinDLL('shell32', use_last_error=True)
gdi32 = ctypes.WinDLL('gdi32')
advapi32 = ctypes.WinDLL('advapi32')
shlwapi = ctypes.WinDLL('shlwapi')
version_dll = ctypes.WinDLL('version')

LRESULT = ctypes.c_ssize_t
HANDLE = wt.HANDLE
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value

k32.GetPrivateProfileStringW.argtypes = [wt.LPCWSTR, wt.LPCWSTR, wt.LPCWSTR, wt.LPWSTR, wt.DWORD, wt.LPCWSTR]
k32.GetPrivateProfileStringW.restype = wt.DWORD
k32.GetPrivateProfileSectionW.argtypes = [wt.LPCWSTR, wt.LPWSTR, wt.DWORD, wt.LPCWSTR]
k32.GetPrivateProfileSectionW.restype = wt.DWORD
k32.GetPrivateProfileSectionNamesW.argtypes = [wt.LPWSTR, wt.DWORD, wt.LPCWSTR]
k32.GetPrivateProfileSectionNamesW.restype = wt.DWORD
k32.WritePrivateProfileStringW.argtypes = [wt.LPCWSTR, wt.LPCWSTR, wt.LPCWSTR, wt.LPCWSTR]
k32.WritePrivateProfileStringW.restype = wt.BOOL
k32.GetFileAttributesW.argtypes = [wt.LPCWSTR]
k32.GetFileAttributesW.restype = wt.DWORD
k32.GetShortPathNameW.argtypes = [wt.LPCWSTR, wt.LPWSTR, wt.DWORD]
k32.GetShortPathNameW.restype = wt.DWORD
k32.GetTempPathW.argtypes = [wt.DWORD, wt.LPWSTR]
k32.GetTempPathW.restype = wt.DWORD
k32.GetWindowsDirectoryW.argtypes = [wt.LPWSTR, wt.UINT]
k32.GetSystemDirectoryW.argtypes = [wt.LPWSTR, wt.UINT]
k32.CopyFileW.argtypes = [wt.LPCWSTR, wt.LPCWSTR, wt.BOOL]
k32.CopyFileW.restype = wt.BOOL
k32.MoveFileExW.argtypes = [wt.LPCWSTR, wt.LPCWSTR, wt.DWORD]
k32.MoveFileExW.restype = wt.BOOL
k32.DeleteFileW.argtypes = [wt.LPCWSTR]
k32.DeleteFileW.restype = wt.BOOL
k32.CreateDirectoryW.argtypes = [wt.LPCWSTR, wt.LPVOID]
k32.CreateDirectoryW.restype = wt.BOOL
k32.RemoveDirectoryW.argtypes = [wt.LPCWSTR]
k32.RemoveDirectoryW.restype = wt.BOOL
k32.GetCommandLineW.restype = wt.LPCWSTR
k32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
k32.OpenProcess.restype = HANDLE
k32.TerminateProcess.argtypes = [HANDLE, wt.UINT]
k32.CloseHandle.argtypes = [HANDLE]
k32.CreateToolhelp32Snapshot.argtypes = [wt.DWORD, wt.DWORD]
k32.CreateToolhelp32Snapshot.restype = HANDLE
k32.GetModuleHandleW.argtypes = [wt.LPCWSTR]
k32.GetModuleHandleW.restype = wt.HMODULE
k32.GetComputerNameW.argtypes = [wt.LPWSTR, ctypes.POINTER(wt.DWORD)]
k32.SetEnvironmentVariableW.argtypes = [wt.LPCWSTR, wt.LPCWSTR]
k32.GetSystemDefaultUILanguage.restype = wt.WORD


class WIN32_FIND_DATAW(ctypes.Structure):
    _fields_ = [('dwFileAttributes', wt.DWORD), ('ftCreationTime', wt.FILETIME),
                ('ftLastAccessTime', wt.FILETIME), ('ftLastWriteTime', wt.FILETIME),
                ('nFileSizeHigh', wt.DWORD), ('nFileSizeLow', wt.DWORD),
                ('dwReserved0', wt.DWORD), ('dwReserved1', wt.DWORD),
                ('cFileName', wt.WCHAR * 260), ('cAlternateFileName', wt.WCHAR * 14)]


k32.FindFirstFileW.argtypes = [wt.LPCWSTR, ctypes.POINTER(WIN32_FIND_DATAW)]
k32.FindFirstFileW.restype = HANDLE
k32.FindNextFileW.argtypes = [HANDLE, ctypes.POINTER(WIN32_FIND_DATAW)]
k32.FindNextFileW.restype = wt.BOOL
k32.FindClose.argtypes = [HANDLE]


class PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [('dwSize', wt.DWORD), ('cntUsage', wt.DWORD), ('th32ProcessID', wt.DWORD),
                ('th32DefaultHeapID', ctypes.c_size_t), ('th32ModuleID', wt.DWORD),
                ('cntThreads', wt.DWORD), ('th32ParentProcessID', wt.DWORD),
                ('pcPriClassBase', ctypes.c_long), ('dwFlags', wt.DWORD),
                ('szExeFile', wt.WCHAR * 260)]


k32.Process32FirstW.argtypes = [HANDLE, ctypes.POINTER(PROCESSENTRY32W)]
k32.Process32NextW.argtypes = [HANDLE, ctypes.POINTER(PROCESSENTRY32W)]

u32.MessageBoxW.argtypes = [wt.HWND, wt.LPCWSTR, wt.LPCWSTR, wt.UINT]
u32.MessageBoxW.restype = ctypes.c_int

FILE_ATTRIBUTE_DIRECTORY = 0x10
INVALID_FILE_ATTRIBUTES = 0xFFFFFFFF


def MsgBox(flags: int, title, text) -> int:
    return u32.MessageBoxW(None, str(text), str(title), flags)


# --- INI (stesse API Win32 usate da AutoIt: comportamento identico) ----------

def IniRead(filename, section, key, default):
    buf = ctypes.create_unicode_buffer(65536)
    k32.GetPrivateProfileStringW(str(section), str(key), str(default), buf, 65536, str(filename))
    return buf.value


def IniWrite(filename, section, key, value) -> int:
    return 1 if k32.WritePrivateProfileStringW(str(section), str(key), str(value), str(filename)) else 0


def _multisz(buf, n):
    raw = buf[:n]
    return [x for x in raw.split('\0') if x != '']


def IniReadSection(filename, section):
    """Ritorna lista AutoIt [[n,''],[key,value],...] oppure None (@error)."""
    if not FileExists(filename):
        return None
    buf = ctypes.create_unicode_buffer(32767)
    n = k32.GetPrivateProfileSectionW(str(section), buf, 32767, str(filename))
    lines = _multisz(buf, n)
    if not lines:
        return None
    out = [[len(lines), '']]
    for line in lines:
        if '=' in line:
            k, v = line.split('=', 1)
        else:
            k, v = line, ''
        out.append([k, v])
    return out


def IniReadSectionNames(filename):
    """Ritorna lista AutoIt [n, nome1, ...] oppure None (@error)."""
    if not FileExists(filename):
        return None
    buf = ctypes.create_unicode_buffer(32767)
    n = k32.GetPrivateProfileSectionNamesW(buf, 32767, str(filename))
    names = _multisz(buf, n)
    if not names:
        return None
    return [len(names)] + names


# --- File system ---------------------------------------------------------------

def _attrs(path) -> int:
    if path is None or str(path) == '':
        return INVALID_FILE_ATTRIBUTES
    return k32.GetFileAttributesW(str(path))


def FindFiles(pattern):
    """FileFindFirstFile/FileFindNextFile: [(nome, is_dir)], senza . e .."""
    fd = WIN32_FIND_DATAW()
    h = k32.FindFirstFileW(str(pattern), ctypes.byref(fd))
    if h is None or h == INVALID_HANDLE_VALUE:
        return None
    out = []
    try:
        while True:
            name = fd.cFileName
            if name not in ('.', '..'):
                out.append((name, bool(fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY)))
            if not k32.FindNextFileW(h, ctypes.byref(fd)):
                break
    finally:
        k32.FindClose(h)
    return out


def FileExists(path) -> int:
    p = str(path)
    if p == '':
        return 0
    if '*' in p or '?' in p:
        r = FindFiles(p)
        return 1 if r else 0
    return 0 if _attrs(p) == INVALID_FILE_ATTRIBUTES else 1


def IsDir(path) -> bool:
    a = _attrs(path)
    return a != INVALID_FILE_ATTRIBUTES and bool(a & FILE_ATTRIBUTE_DIRECTORY)


def FileGetAttrib(path) -> str:
    a = _attrs(path)
    if a == INVALID_FILE_ATTRIBUTES:
        return ''
    out = ''
    for bit, ch in ((0x01, 'R'), (0x20, 'A'), (0x04, 'S'), (0x02, 'H'), (0x80, 'N'),
                    (0x10, 'D'), (0x1000, 'O'), (0x800, 'C'), (0x100, 'T')):
        if a & bit:
            out += ch
    return out


def FileGetSize(path) -> int:
    try:
        return os.path.getsize(str(path))
    except OSError:
        return 0


def FileGetShortName(path) -> str:
    buf = ctypes.create_unicode_buffer(32768)
    n = k32.GetShortPathNameW(str(path), buf, 32768)
    return buf.value if n else str(path)


def FullPathName(path) -> str:
    return os.path.abspath(str(path)) if str(path) else ''


def _bom_decode(data: bytes) -> tuple[str, str]:
    if data.startswith(b'\xef\xbb\xbf'):
        return data[3:].decode('utf-8', 'replace'), 'utf-8-sig'
    if data.startswith(b'\xff\xfe'):
        return data[2:].decode('utf-16-le', 'replace'), 'utf-16'
    if data.startswith(b'\xfe\xff'):
        return data[2:].decode('utf-16-be', 'replace'), 'utf-16-be-bom'
    return data.decode('mbcs', 'replace'), 'mbcs'


def FileRead(path) -> str | None:
    """FileOpen(file,0)+FileRead: riconosce i BOM Unicode, altrimenti ANSI."""
    try:
        with open(str(path), 'rb') as f:
            data = f.read()
    except OSError:
        return None
    return _bom_decode(data)[0]


def _encode(text: str, enc: str) -> bytes:
    if enc == 'utf-8-sig':
        return text.encode('utf-8')
    if enc == 'utf-16':
        return text.encode('utf-16-le')
    if enc == 'utf-16-be-bom':
        return text.encode('utf-16-be')
    return text.encode('mbcs', 'replace')


class AuFile:
    """Handle di FileOpen in scrittura (modo 1 = append, 2 = sovrascrivi,
    +8 = crea le cartelle). Scrive in ANSI come la build ANSI di AutoIt;
    in append mantiene la codifica di un file con BOM gia' esistente."""

    def __init__(self, path, mode):
        self.path = str(path)
        self.ok = False
        self.enc = 'mbcs'
        self.prefix = b''
        try:
            if mode & 8:
                d = os.path.dirname(os.path.abspath(self.path))
                if d:
                    DirCreate(d)
            if mode & 2:
                self.fh = open(self.path, 'wb')
            else:
                if os.path.exists(self.path):
                    with open(self.path, 'rb') as f:
                        head = f.read(3)
                    _, self.enc = _bom_decode(head) if head[:2] in (b'\xff\xfe', b'\xfe\xff') or head == b'\xef\xbb\xbf' else ('', 'mbcs')
                self.fh = open(self.path, 'ab')
            self.ok = True
        except OSError:
            self.fh = None

    def write(self, text: str):
        if self.fh:
            self.fh.write(_encode(str(text), self.enc))

    def write_line(self, text: str):
        text = str(text)
        if not (text.endswith('\r') or text.endswith('\n')):
            text += '\r\n'
        self.write(text)

    def close(self):
        if self.fh:
            self.fh.close()
            self.fh = None


def FileOpen(path, mode):
    h = AuFile(path, mode)
    return h if h.ok else None


def FileReadLine(path, line=1) -> str:
    txt = FileRead(path)
    if txt is None:
        return ''
    lines = txt.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    return lines[line - 1] if 0 < line <= len(lines) else ''


def DirCreate(path) -> int:
    p = str(path)
    if p == '':
        return 0
    if IsDir(p):
        return 1
    try:
        os.makedirs(FullPathName(p), exist_ok=True)
        return 1
    except OSError:
        return 0


# SHFileOperation: AutoIt la usa per DirCopy, DirMove e DirRemove ricorsivo.
FO_MOVE, FO_COPY, FO_DELETE = 1, 2, 3
FOF_SILENT, FOF_NOCONFIRMATION, FOF_NOCONFIRMMKDIR, FOF_NOERRORUI = 0x4, 0x10, 0x200, 0x400


class SHFILEOPSTRUCTW(ctypes.Structure):
    _pack_ = 1 if ctypes.sizeof(ctypes.c_void_p) == 4 else 8
    _fields_ = [('hwnd', wt.HWND), ('wFunc', wt.UINT), ('pFrom', ctypes.c_wchar_p),
                ('pTo', ctypes.c_wchar_p), ('fFlags', wt.WORD), ('fAnyOperationsAborted', wt.BOOL),
                ('hNameMappings', wt.LPVOID), ('lpszProgressTitle', wt.LPCWSTR)]


shell32.SHFileOperationW.argtypes = [ctypes.POINTER(SHFILEOPSTRUCTW)]
shell32.SHFileOperationW.restype = ctypes.c_int


def _shfileop(func, src, dst=None) -> bool:
    op = SHFILEOPSTRUCTW()
    op.wFunc = func
    op.pFrom = src + '\0'
    op.pTo = (dst + '\0') if dst is not None else None
    op.fFlags = FOF_SILENT | FOF_NOCONFIRMATION | FOF_NOCONFIRMMKDIR | FOF_NOERRORUI
    return shell32.SHFileOperationW(ctypes.byref(op)) == 0 and not op.fAnyOperationsAborted


def DirCopy(src, dst, flag=0) -> int:
    """Util_CopyDir di AutoIt: se la destinazione esiste e flag=0 fallisce."""
    s = FullPathName(src).rstrip('\\')
    d = FullPathName(dst).rstrip('\\')
    if not IsDir(s):
        return 0
    if IsDir(d):
        if not (flag & 1):
            return 0
    elif not DirCreate(d):
        return 0
    return 1 if _shfileop(FO_COPY, s + '\\*.*', d) else 0


def DirMove(src, dst, flag=0) -> int:
    """Util_MoveDir di AutoIt: con flag=1 e destinazione esistente la
    sorgente viene spostata DENTRO la destinazione."""
    s = FullPathName(src).rstrip('\\')
    d = FullPathName(dst).rstrip('\\')
    if not IsDir(s):
        return 0
    if IsDir(d) and not (flag & 1):
        return 0
    return 1 if _shfileop(FO_MOVE, s, d) else 0


def DirRemove(path, recurse=0) -> int:
    p = FullPathName(path).rstrip('\\')
    if not IsDir(p):
        return 0
    if recurse:
        return 1 if _shfileop(FO_DELETE, p) else 0
    return 1 if k32.RemoveDirectoryW(p) else 0


def _expand_wild_part(src: str, dst: str) -> str:
    if '*' in dst:
        i = dst.index('*')
        return dst[:i] + src
    if '?' in dst:
        out = ''
        for i, c in enumerate(dst):
            if c == '?':
                if i < len(src):
                    out += src[i]
            else:
                out += c
        return out
    return dst


def _split_name_ext(name: str):
    i = name.rfind('.')
    return (name, '') if i < 0 else (name[:i], name[i + 1:])


def _expand_wild(srcname: str, dstpat: str) -> str:
    """Util_ExpandFilenameWildcard: nome ed estensione separati (senza punto)."""
    if '*' not in dstpat and '?' not in dstpat:
        return dstpat
    sn, se = _split_name_ext(srcname)
    dn, de = _split_name_ext(dstpat)
    name = _expand_wild_part(sn, dn)
    ext = _expand_wild_part(se, de)
    return name + '.' + ext if ext else name


def _file_copy_move(src, dst, flag, move) -> int:
    """Util_CopyFile / Util_MoveFile di AutoIt (caratteri jolly ammessi)."""
    src, dst = str(src), str(dst)
    if src == '' or dst == '':
        return 0
    overwrite = bool(flag & 1)
    s_full = FullPathName(src)
    s_dir = os.path.dirname(s_full)
    if dst.endswith('\\') or dst.endswith('/') or IsDir(dst):
        d_dir, d_pat = FullPathName(dst).rstrip('\\'), '*.*'
    else:
        d_full = FullPathName(dst)
        d_dir, d_pat = os.path.dirname(d_full), os.path.basename(d_full)
    if flag & 8:
        DirCreate(d_dir)
    if not IsDir(d_dir):
        return 0
    found = FindFiles(s_full)
    if not found:
        return 0
    ok = 1
    for name, is_dir in found:
        if is_dir:
            continue
        s = os.path.join(s_dir, name)
        t = os.path.join(d_dir, _expand_wild(name, d_pat))
        if move:
            if overwrite and FileExists(t):
                k32.DeleteFileW(t)
            r = k32.MoveFileExW(s, t, 0x2)  # MOVEFILE_COPY_ALLOWED
        else:
            r = k32.CopyFileW(s, t, not overwrite)
        if not r:
            ok = 0
    return ok


def FileCopy(src, dst, flag=0) -> int:
    return _file_copy_move(src, dst, flag, False)


def FileMove(src, dst, flag=0) -> int:
    return _file_copy_move(src, dst, flag, True)


def FileDelete(pattern) -> int:
    p = str(pattern)
    if p == '':
        return 0
    found = FindFiles(p)
    if not found:
        return 0
    base = os.path.dirname(FullPathName(p))
    ok = 0
    for name, is_dir in found:
        if not is_dir and k32.DeleteFileW(os.path.join(base, name)):
            ok = 1
    return ok


k32.SetCurrentDirectoryW.argtypes = [wt.LPCWSTR]
k32.SetCurrentDirectoryW.restype = wt.BOOL


def FileChangeDir(path) -> int:
    # SetCurrentDirectoryW come AutoIt. os.chdir() di Python imposta anche la
    # variabile nascosta "=C:" (cartella corrente per unità), che verrebbe
    # ereditata dal programma lanciato: l'originale non lo fa.
    return 1 if k32.SetCurrentDirectoryW(str(path)) else 0


# --- Processi --------------------------------------------------------------------

TH32CS_SNAPPROCESS = 0x2


def ProcessList(name=None):
    """[(nome, pid, ppid)] dei processi (filtro per nome case-insensitive)."""
    snap = k32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    out = []
    if snap is None or snap == INVALID_HANDLE_VALUE:
        return out
    try:
        pe = PROCESSENTRY32W()
        pe.dwSize = ctypes.sizeof(PROCESSENTRY32W)
        ok = k32.Process32FirstW(snap, ctypes.byref(pe))
        while ok:
            if name is None or alower(pe.szExeFile) == alower(str(name)):
                out.append((pe.szExeFile, pe.th32ProcessID, pe.th32ParentProcessID))
            ok = k32.Process32NextW(snap, ctypes.byref(pe))
    finally:
        k32.CloseHandle(snap)
    return out


def ProcessExists(name) -> int:
    name = str(name)
    if name == '':
        return 0
    if name.isdigit():
        pid = int(name)
        return pid if any(p[1] == pid for p in ProcessList()) else 0
    lst = ProcessList(name)
    return lst[0][1] if lst else 0


def ProcessClose(name) -> int:
    pid = ProcessExists(name)
    if not pid:
        return 0
    h = k32.OpenProcess(0x0001, False, pid)  # PROCESS_TERMINATE
    if not h:
        return 0
    try:
        return 1 if k32.TerminateProcess(h, 0) else 0
    finally:
        k32.CloseHandle(h)


SW_HIDE, SW_SHOWNORMAL = 0, 1


def _popen(cmd, workdir, show):
    si = subprocess.STARTUPINFO()
    si.dwFlags = subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = show
    wd = str(workdir) if workdir else None
    if wd and not os.path.isdir(wd):
        raise OSError('workdir')
    return subprocess.Popen(str(cmd), cwd=wd, startupinfo=si, close_fds=False)


def Run(cmd, workdir='', show=SW_SHOWNORMAL):
    """Ritorna (pid, error)."""
    try:
        return _popen(cmd, workdir, show).pid, 0
    except OSError:
        return 0, 1


def RunWait(cmd, workdir='', show=SW_SHOWNORMAL):
    """Ritorna (exit code, error)."""
    try:
        p = _popen(cmd, workdir, show)
    except OSError:
        return 0, 1
    return p.wait(), 0


# --- Finestre ----------------------------------------------------------------------

WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
u32.EnumWindows.argtypes = [WNDENUMPROC, wt.LPARAM]
u32.GetWindowTextW.argtypes = [wt.HWND, wt.LPWSTR, ctypes.c_int]
u32.GetClassNameW.argtypes = [wt.HWND, wt.LPWSTR, ctypes.c_int]
u32.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]


def WinGetProcess(title, match_mode=2) -> int:
    """WinGetProcess con WinTitleMatchMode 2 (sottostringa, case-sensitive).
    Supporta anche la sintassi avanzata [CLASS:..], [TITLE:..], [REGEXPTITLE:..]."""
    title = str(title)
    adv = None
    m = re.fullmatch(r'\[(.*)\]', title.strip())
    if m:
        adv = {}
        for part in m.group(1).split(';'):
            if ':' in part:
                k, v = part.split(':', 1)
                adv[k.strip().upper()] = v
    found = []

    def cb(hwnd, _):
        buf = ctypes.create_unicode_buffer(512)
        u32.GetWindowTextW(hwnd, buf, 512)
        wtitle = buf.value
        ok = True
        if adv is not None:
            if 'CLASS' in adv:
                cbuf = ctypes.create_unicode_buffer(256)
                u32.GetClassNameW(hwnd, cbuf, 256)
                ok = ok and cbuf.value == adv['CLASS']
            if 'TITLE' in adv:
                ok = ok and wtitle == adv['TITLE']
            if 'REGEXPTITLE' in adv:
                try:
                    ok = ok and re.search(adv['REGEXPTITLE'], wtitle) is not None
                except re.error:
                    ok = False
        else:
            ok = title in wtitle if title != '' else True
        if ok:
            pid = wt.DWORD()
            u32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            found.append(pid.value)
            return False
        return True

    u32.EnumWindows(WNDENUMPROC(cb), 0)
    return found[0] if found else -1


# --- Registro ------------------------------------------------------------------------

_HKEYS = {
    'HKEY_LOCAL_MACHINE': 0x80000002, 'HKLM': 0x80000002,
    'HKEY_CURRENT_USER': 0x80000001, 'HKCU': 0x80000001,
    'HKEY_CLASSES_ROOT': 0x80000000, 'HKCR': 0x80000000,
    'HKEY_USERS': 0x80000003, 'HKU': 0x80000003,
    'HKEY_CURRENT_CONFIG': 0x80000005, 'HKCC': 0x80000005,
}


def _split_key(key):
    key = str(key)
    root, _, sub = key.partition('\\')
    return _HKEYS.get(root.upper()), sub


def RegRead(key, value):
    import winreg
    root, sub = _split_key(key)
    if root is None:
        return ''
    try:
        with winreg.OpenKey(root, sub) as h:
            data, typ = winreg.QueryValueEx(h, str(value))
    except OSError:
        return ''
    if typ in (winreg.REG_SZ, winreg.REG_EXPAND_SZ):
        return data
    if typ == winreg.REG_MULTI_SZ:
        return '\n'.join(data)
    if typ in (winreg.REG_DWORD, winreg.REG_QWORD):
        return data
    if isinstance(data, bytes):
        return data.hex().upper()
    return str(data) if data is not None else ''


shlwapi.SHDeleteKeyW.argtypes = [wt.HKEY, wt.LPCWSTR]
shlwapi.SHDeleteKeyW.restype = wt.LONG


def RegDelete(key) -> int:
    root, sub = _split_key(key)
    if root is None or sub == '':
        return 2
    return 1 if shlwapi.SHDeleteKeyW(wt.HKEY(root), sub) == 0 else 0


# --- Varie -------------------------------------------------------------------------

def EnvGet(name) -> str:
    return os.environ.get(str(name), '')


def EnvSet(name, value='') -> int:
    name, value = str(name), str(value)
    try:
        if value == '':
            os.environ.pop(name, None)
            k32.SetEnvironmentVariableW(name, None)
        else:
            os.environ[name] = value
        return 1
    except (OSError, ValueError):
        return 0


def FileGetVersion(path) -> str:
    path = str(path)
    size = version_dll.GetFileVersionInfoSizeW(path, None)
    if not size:
        return '0.0.0.0'
    buf = ctypes.create_string_buffer(size)
    if not version_dll.GetFileVersionInfoW(path, 0, size, buf):
        return '0.0.0.0'
    ptr = ctypes.c_void_p()
    ln = wt.UINT()
    if not version_dll.VerQueryValueW(buf, '\\', ctypes.byref(ptr), ctypes.byref(ln)) or not ln.value:
        return '0.0.0.0'
    ffi = ctypes.cast(ptr, ctypes.POINTER(wt.DWORD * 13)).contents
    ms, ls = ffi[2], ffi[3]
    return '%d.%d.%d.%d' % (ms >> 16, ms & 0xFFFF, ls >> 16, ls & 0xFFFF)


def _shfolder(csidl) -> str:
    buf = ctypes.create_unicode_buffer(260)
    if shell32.SHGetFolderPathW(None, csidl, None, 0, buf) == 0:
        return buf.value
    return ''


def _sysdir(fn) -> str:
    buf = ctypes.create_unicode_buffer(260)
    fn(buf, 260)
    return buf.value


def TempDir() -> str:
    buf = ctypes.create_unicode_buffer(32768)
    k32.GetTempPathW(32768, buf)
    return buf.value.rstrip('\\')


def OSLang() -> str:
    return '%04X' % k32.GetSystemDefaultUILanguage()


def OSVersion() -> str:
    v = sys.getwindowsversion()
    if v.major >= 10:
        return 'WIN_11' if v.build >= 22000 else 'WIN_10'
    if (v.major, v.minor) == (6, 3):
        return 'WIN_81'
    if (v.major, v.minor) == (6, 2):
        return 'WIN_8'
    if (v.major, v.minor) == (6, 1):
        return 'WIN_7'
    if (v.major, v.minor) == (6, 0):
        return 'WIN_VISTA'
    return 'WIN_XP'


def Sleep(ms):
    """Sleep che continua a smistare i messaggi della coda (come AutoIt)."""
    end = time.monotonic() + max(int(ms), 0) / 1000.0
    while True:
        pump_messages()
        left = end - time.monotonic()
        if left <= 0:
            break
        time.sleep(min(left, 0.02))


class MSG(ctypes.Structure):
    _fields_ = [('hwnd', wt.HWND), ('message', wt.UINT), ('wParam', wt.WPARAM),
                ('lParam', wt.LPARAM), ('time', wt.DWORD), ('pt', wt.POINT)]


u32.PeekMessageW.argtypes = [ctypes.POINTER(MSG), wt.HWND, wt.UINT, wt.UINT, wt.UINT]
u32.TranslateMessage.argtypes = [ctypes.POINTER(MSG)]
u32.DispatchMessageW.argtypes = [ctypes.POINTER(MSG)]


def pump_messages():
    msg = MSG()
    while u32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 1):  # PM_REMOVE
        u32.TranslateMessage(ctypes.byref(msg))
        u32.DispatchMessageW(ctypes.byref(msg))


# --- SplashImageOn / SplashOff -------------------------------------------------

u32.CreateWindowExW.argtypes = [wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD, ctypes.c_int, ctypes.c_int,
                                ctypes.c_int, ctypes.c_int, wt.HWND, wt.HMENU, wt.HINSTANCE, wt.LPVOID]
u32.CreateWindowExW.restype = wt.HWND
u32.SendMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
u32.SendMessageW.restype = LRESULT
u32.DestroyWindow.argtypes = [wt.HWND]
u32.ShowWindow.argtypes = [wt.HWND, ctypes.c_int]
u32.UpdateWindow.argtypes = [wt.HWND]
u32.AdjustWindowRectEx.argtypes = [ctypes.POINTER(wt.RECT), wt.DWORD, wt.BOOL, wt.DWORD]
gdi32.DeleteObject.argtypes = [wt.HGDIOBJ]

_splash = {'hwnd': None, 'hbm': None}


def _gdiplus_hbitmap(path):
    gp = ctypes.WinDLL('gdiplus')

    class StartupInput(ctypes.Structure):
        _fields_ = [('GdiplusVersion', ctypes.c_uint32), ('DebugEventCallback', ctypes.c_void_p),
                    ('SuppressBackgroundThread', wt.BOOL), ('SuppressExternalCodecs', wt.BOOL)]
    token = ctypes.c_size_t()
    si = StartupInput(1, None, False, False)
    if gp.GdiplusStartup(ctypes.byref(token), ctypes.byref(si), None) != 0:
        return None
    bmp = ctypes.c_void_p()
    gp.GdipCreateBitmapFromFile.argtypes = [wt.LPCWSTR, ctypes.POINTER(ctypes.c_void_p)]
    if gp.GdipCreateBitmapFromFile(str(path), ctypes.byref(bmp)) != 0:
        return None
    hbm = wt.HBITMAP()
    gp.GdipCreateHBITMAPFromBitmap.argtypes = [ctypes.c_void_p, ctypes.POINTER(wt.HBITMAP), wt.DWORD]
    r = gp.GdipCreateHBITMAPFromBitmap(bmp, ctypes.byref(hbm), 0xFFFFFFFF)
    gp.GdipDisposeImage.argtypes = [ctypes.c_void_p]
    gp.GdipDisposeImage(bmp)
    return hbm if r == 0 else None


def SplashImageOn(title, path, width, height, opt):
    """opt 1 = finestra senza titolo con bordo sottile, -1 = con barra del
    titolo. Sempre in primo piano e centrata (default AutoIt)."""
    SplashOff()
    hbm = _gdiplus_hbitmap(path)
    if not hbm:
        return
    WS_POPUP, WS_BORDER, WS_CAPTION = 0x80000000, 0x00800000, 0x00C00000
    WS_EX_TOPMOST, WS_EX_TOOLWINDOW = 0x8, 0x80
    SS_BITMAP, SS_REALSIZECONTROL = 0x0E, 0x40
    style = WS_POPUP | (WS_BORDER if opt == 1 else WS_CAPTION)
    ex = WS_EX_TOPMOST | WS_EX_TOOLWINDOW
    rc = wt.RECT(0, 0, int(width), int(height))
    u32.AdjustWindowRectEx(ctypes.byref(rc), style, False, ex)
    w, h = rc.right - rc.left, rc.bottom - rc.top
    sx, sy = u32.GetSystemMetrics(0), u32.GetSystemMetrics(1)
    hwnd = u32.CreateWindowExW(ex, 'STATIC', str(title), style | SS_BITMAP | SS_REALSIZECONTROL,
                               (sx - w) // 2, (sy - h) // 2, w, h, None, None,
                               k32.GetModuleHandleW(None), None)
    if not hwnd:
        gdi32.DeleteObject(hbm)
        return
    u32.SendMessageW(hwnd, 0x0172, 0, hbm.value)  # STM_SETIMAGE, IMAGE_BITMAP
    u32.ShowWindow(hwnd, 5)
    u32.UpdateWindow(hwnd)
    _splash['hwnd'], _splash['hbm'] = hwnd, hbm
    pump_messages()


def SplashOff():
    if _splash['hwnd']:
        u32.DestroyWindow(_splash['hwnd'])
        _splash['hwnd'] = None
    if _splash['hbm']:
        gdi32.DeleteObject(_splash['hbm'])
        _splash['hbm'] = None


# --- Icona nell'area di notifica (TraySetState / TrayTip) ----------------------

class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [('cbSize', wt.DWORD), ('hWnd', wt.HWND), ('uID', wt.UINT), ('uFlags', wt.UINT),
                ('uCallbackMessage', wt.UINT), ('hIcon', wt.HICON), ('szTip', wt.WCHAR * 128),
                ('dwState', wt.DWORD), ('dwStateMask', wt.DWORD), ('szInfo', wt.WCHAR * 256),
                ('uTimeout', wt.UINT), ('szInfoTitle', wt.WCHAR * 64), ('dwInfoFlags', wt.DWORD),
                ('guidItem', ctypes.c_byte * 16), ('hBalloonIcon', wt.HICON)]


shell32.Shell_NotifyIconW.argtypes = [wt.DWORD, ctypes.POINTER(NOTIFYICONDATAW)]
shell32.ExtractIconW.argtypes = [wt.HINSTANCE, wt.LPCWSTR, wt.UINT]
shell32.ExtractIconW.restype = wt.HICON


class Tray:
    """Icona del launcher nell'area di notifica (l'originale e' #NoTrayIcon
    e la mostra solo durante il TrayTip)."""

    def __init__(self, exe_path, tooltip):
        self.exe = exe_path
        self.tooltip = tooltip
        self.hwnd = None
        self.visible = False
        self.lock = threading.Lock()

    def _nid(self):
        nid = NOTIFYICONDATAW()
        nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        nid.hWnd = self.hwnd
        nid.uID = 1
        return nid

    def show(self):
        with self.lock:
            if self.visible:
                return
            if not self.hwnd:
                self.hwnd = u32.CreateWindowExW(0, 'STATIC', 'py-Launch tray', 0, 0, 0, 0, 0,
                                                None, None, k32.GetModuleHandleW(None), None)
            nid = self._nid()
            nid.uFlags = 0x2 | 0x4  # NIF_ICON | NIF_TIP
            nid.hIcon = shell32.ExtractIconW(k32.GetModuleHandleW(None), self.exe, 0)
            nid.szTip = self.tooltip[:127]
            shell32.Shell_NotifyIconW(0, ctypes.byref(nid))  # NIM_ADD
            self.visible = True

    def tip(self, title, text, timeout_s, flags):
        self.show()
        with self.lock:
            nid = self._nid()
            nid.uFlags = 0x10  # NIF_INFO
            nid.szInfo = str(text)[:255]
            nid.szInfoTitle = str(title)[:63]
            nid.uTimeout = int(timeout_s) * 1000
            nid.dwInfoFlags = (flags & 0x3) | (0x10 if flags & 16 else 0)  # NIIF_INFO.. | NIIF_NOSOUND
            shell32.Shell_NotifyIconW(1, ctypes.byref(nid))  # NIM_MODIFY

    def hide(self):
        with self.lock:
            if self.visible:
                nid = self._nid()
                shell32.Shell_NotifyIconW(2, ctypes.byref(nid))  # NIM_DELETE
                self.visible = False


# --- Font ------------------------------------------------------------------------

gdi32.AddFontResourceW.argtypes = [wt.LPCWSTR]
gdi32.RemoveFontResourceW.argtypes = [wt.LPCWSTR]
u32.SendMessageTimeoutW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM, wt.UINT, wt.UINT,
                                    ctypes.POINTER(ctypes.c_size_t)]


def _broadcast_fontchange(timeout):
    res = ctypes.c_size_t()
    u32.SendMessageTimeoutW(wt.HWND(0xFFFF), 0x001D, 0, 0, 0x0002 | 0x0008, timeout, ctypes.byref(res))


# ==============================================================================
#  Riga di comando ($CmdLine di AutoIt)
# ==============================================================================

def autoit_cmdline_args(raw: str) -> list[str]:
    """Divide la riga di comando come AutoIt 3.2: spazi come separatori,
    virgolette per raggruppare (nessun escape con backslash)."""
    args = []
    i, n = 0, len(raw)
    while i < n:
        while i < n and raw[i] in ' \t':
            i += 1
        if i >= n:
            break
        if raw[i] == '"':
            j = raw.find('"', i + 1)
            if j < 0:
                j = n
            args.append(raw[i + 1:j])
            i = j + 1
        else:
            j = i
            while j < n and raw[j] not in ' \t':
                j += 1
            args.append(raw[i:j])
            i = j
    return args


def get_cmdline() -> list[str]:
    if getattr(sys, 'frozen', False):
        args = autoit_cmdline_args(k32.GetCommandLineW() or '')
        return args[1:]
    return sys.argv[1:]


# ==============================================================================
#  Launcher: porting di x-launcher.au3 + x-udf.au3 + x-registry.au3
# ==============================================================================

class Launcher:
    """Ogni attributo con nome in CamelCase e' una variabile globale AutoIt ed
    e' quindi espandibile come $Nome$ nelle stringhe lette dall'INI
    (Opt ExpandVarStrings=1). Gli attributi interni iniziano con py_."""

    # Messaggi del JavaGet (FEDELTA': testi originali). Indici [msg][lingua].
    aMessage = [
        ["Installazione interrotta dall'utente!", "Installation interrupted by user!"],
        ["Impossibile installare java!", "Unable to install java!"],
        ["Java non presente nel pacchetto.\r\nVuoi scaricarlo ed installarlo?",
         "Java not found in the package.\r\nDo you want to download and install it?"],
        ["E' disponibile una nuova versione di Java.\r\nDesideri fare l'aggiornamento?",
         "A new version of Java is available.\r\nDo you want to upgrade?"],
        ["Installazione di Java in corso", "Java installation in progress"],
        ["Impossibile effettuare il download!", "Unable to download!"],
        ["Download in corso...", "Downloading..."],
        ["Java \u00e8 in esecuzione!\r\nChiudere tutte le applicazioni Java.",
         "Java is running!\r\nClose all Java applications."],
    ]

    def __init__(self, script_full_path: str, cmdline: list[str]):
        self.py_script_full_path = os.path.abspath(script_full_path)
        self.py_script_dir = os.path.dirname(self.py_script_full_path).rstrip('\\')
        self.py_script_name = os.path.basename(self.py_script_full_path)
        self.py_expand = True          # Opt('ExpandEnvStrings') / Opt('ExpandVarStrings')
        self.py_tray = None
        self.py_pid = os.getpid()
        # $CmdLine (anche gli argomenti vengono espansi quando valutati)
        self.py_cmdline = [len(cmdline)] + list(cmdline)

        # Global AutoIt (dichiarate senza valore = stringa vuota)
        for name in ('Root', 'ScriptIni', 'GlobalConfig', 'Temp', 'TempLog', 'DeleteTemp', 'ExeName',
                     'ScriptName', 'ProcName', 'VirtualMachine', 'Cmd1', 'ScriptIniDir', 'NoIni',
                     'PleaseCheck', 'Lang', 'AppName', 'AppVer', 'Profile', 'UserName', 'Cache', 'Home',
                     'Bin', 'Lib', 'Doc', 'Backup', 'Download', 'Drive', 'DefaultFile', 'WorkingDir',
                     'PathToExe', 'ExeDir', 'FixAppData', 'MultipleIstances', 'RunWait', 'ShowSplash',
                     'WriteLog', 'Log', 'IsRunning', 'IsClosing', 'CheckIni', 'FileNotFound',
                     'AlreadyRunning', 'StillClosing', 'WinGetProcess', 'Image', 'Title_SS', 'Title_TT',
                     'TimeOut_SS', 'TimeOut_TT', 'UserProfile', 'AppData', 'Desktop', 'Documents',
                     'Favorites', 'Parameters', 'Cmd', 'StringToExe', 'ProcList', 'PreRoot', 'TempDir',
                     'HomeDir', 'BinDir', 'LibDir', 'DocDir', 'BackupDir', 'DownloadDir',
                     'HideShellWindow', 'Java', 'TrayTipOn', 'ShowTrayTip', 'FirstRun',
                     'PackShowSplash', 'PackShowTrayTip', 'Debug', 'DebugFile', 'RootName', 'TempName',
                     'HomeName', 'BinName', 'LibName', 'DocName', 'BackupName', 'DownloadName',
                     'sJBak', 'iMsgBoxAnswer'):
            setattr(self, name, '')
        self.sJGAppName = 'py-PortaPack Java Installer'
        # Il server non esiste piu': vedi _JavaGet().
        self.sJavaURL = 'http://www.winpenpack.com/main/request.php?956'  # URL dell'originale, non piu' attivo
        self.LocalAppData = RegRead('HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Shell Folders', 'Local AppData')
        self.LocalSettings = RegRead('HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Shell Folders', 'Local Settings')

    # ------------------------------------------------------------------
    #  Espansione $Var$ / @Macro@ / %Env% (Opt ExpandVarStrings/EnvStrings)
    # ------------------------------------------------------------------

    def macro(self, name: str):
        n = alower(name)
        now = datetime.datetime.now()
        simple = {
            'scriptdir': lambda: self.py_script_dir,
            'scriptname': lambda: self.py_script_name,
            'scriptfullpath': lambda: self.py_script_full_path,
            'workingdir': lambda: os.getcwd(),
            'tempdir': TempDir,
            'windowsdir': lambda: _sysdir(k32.GetWindowsDirectoryW),
            'systemdir': lambda: _sysdir(k32.GetSystemDirectoryW),
            'appdatadir': lambda: _shfolder(0x1A),
            'appdatacommondir': lambda: _shfolder(0x23),
            'localappdatadir': lambda: _shfolder(0x1C),
            'desktopdir': lambda: _shfolder(0x10),
            'desktopcommondir': lambda: _shfolder(0x19),
            'mydocumentsdir': lambda: _shfolder(0x05),
            'documentscommondir': lambda: _shfolder(0x2E),
            'favoritesdir': lambda: _shfolder(0x06),
            'favoritescommondir': lambda: _shfolder(0x1F),
            'programfilesdir': lambda: _shfolder(0x26),
            'commonfilesdir': lambda: _shfolder(0x2B),
            'programsdir': lambda: _shfolder(0x02),
            'programscommondir': lambda: _shfolder(0x17),
            'startmenudir': lambda: _shfolder(0x0B),
            'startmenucommondir': lambda: _shfolder(0x16),
            'startupdir': lambda: _shfolder(0x07),
            'startupcommondir': lambda: _shfolder(0x18),
            'userprofiledir': lambda: EnvGet('USERPROFILE'),
            'homedrive': lambda: EnvGet('HOMEDRIVE'),
            'homepath': lambda: EnvGet('HOMEPATH'),
            'homeshare': lambda: EnvGet('HOMESHARE'),
            'logondomain': lambda: EnvGet('USERDOMAIN'),
            'logonserver': lambda: EnvGet('LOGONSERVER'),
            'logondnsdomain': lambda: EnvGet('USERDNSDOMAIN'),
            'username': lambda: EnvGet('USERNAME'),
            'computername': lambda: EnvGet('COMPUTERNAME'),
            'comspec': lambda: EnvGet('COMSPEC'),
            'oslang': OSLang,
            'osversion': OSVersion,
            'ostype': lambda: 'WIN32_NT',
            'osbuild': lambda: str(sys.getwindowsversion().build),
            'osservicepack': lambda: sys.getwindowsversion().service_pack,
            'osarch': lambda: 'X64' if os.environ.get('PROCESSOR_ARCHITEW6432', os.environ.get('PROCESSOR_ARCHITECTURE', '')).upper() == 'AMD64' else 'X86',
            'cpuarch': lambda: 'X64' if os.environ.get('PROCESSOR_ARCHITEW6432', os.environ.get('PROCESSOR_ARCHITECTURE', '')).upper() == 'AMD64' else 'X86',
            'autoitexe': lambda: self.py_script_full_path,
            'autoitversion': lambda: AUTOIT_VERSION,
            'autoitpid': lambda: self.py_pid,
            'crlf': lambda: '\r\n', 'cr': lambda: '\r', 'lf': lambda: '\n', 'tab': lambda: '\t',
            'year': lambda: '%04d' % now.year, 'mon': lambda: '%02d' % now.month,
            'mday': lambda: '%02d' % now.day, 'hour': lambda: '%02d' % now.hour,
            'min': lambda: '%02d' % now.minute, 'sec': lambda: '%02d' % now.second,
            'msec': lambda: '%02d' % (now.microsecond // 1000),
            'wday': lambda: str(now.isoweekday() % 7 + 1), 'yday': lambda: '%03d' % now.timetuple().tm_yday,
            'error': lambda: 0, 'extended': lambda: 0,
        }
        f = simple.get(n)
        return None if f is None else f()

    def py_globals(self) -> dict:
        return {alower(k): v for k, v in vars(self).items()
                if not k.startswith('py_') and not callable(v)}

    def _expand_env(self, s: str) -> str:
        out, i, n = [], 0, len(s)
        while i < n:
            c = s[i]
            if c == '%':
                j = s.find('%', i + 1)
                if j > i + 1:
                    name = s[i + 1:j]
                    if name in os.environ:
                        out.append(os.environ[name])
                        i = j + 1
                        continue
            out.append(c)
            i += 1
        return ''.join(out)

    def _expand_vars(self, s: str) -> str:
        if '$' not in s and '@' not in s:
            return s
        g = None
        out, i, n = [], 0, len(s)
        while i < n:
            c = s[i]
            if c in '$@':
                if i + 1 < n and s[i + 1] == c:
                    out.append(c)
                    i += 2
                    continue
                j = s.find(c, i + 1)
                if j > i + 1:
                    name = s[i + 1:j]
                    if re.fullmatch(r'\w+', name):
                        if c == '$':
                            if g is None:
                                g = self.py_globals()
                            if alower(name) in g:
                                v = g[alower(name)]
                                out.append('' if isinstance(v, list) else str(v))
                                i = j + 1
                                continue
                        else:
                            v = self.macro(name)
                            if v is not None:
                                out.append(str(v))
                                i = j + 1
                                continue
            out.append(c)
            i += 1
        return ''.join(out)

    def X(self, s):
        """Valuta una stringa con ExpandEnvStrings/ExpandVarStrings attivi."""
        if not self.py_expand or not isinstance(s, str):
            return s
        return self._expand_vars(self._expand_env(s))

    def IniRead(self, f, sect, key, default):
        return self.X(IniRead(f, sect, key, self.X(default)))

    def IniReadSection(self, f, sect):
        r = IniReadSection(f, sect)
        if r is None:
            return None
        return [r[0]] + [[self.X(k), self.X(v)] for k, v in r[1:]]

    def Exit(self, code=0):
        raise _Exit(code)

    # ------------------------------------------------------------------
    #  x-udf.au3
    # ------------------------------------------------------------------

    def _DirCopy(self, string):
        _dircopy, _ = StringSplit(string, '|')
        source = self._FullPath(A(_dircopy, 1))
        destination = self._FullPath(A(_dircopy, 2))
        if _dircopy[0] == 3 and ieq(A(_dircopy, 3), 'o'):
            iError = DirCopy(source, destination, 1)
        else:
            iError = DirCopy(source, destination)
        return iError

    def _DirCreate(self, string):
        _paths, _ = StringSplit(string, '|')
        iError = ''
        for i in range(1, _paths[0] + 1):
            _dirs, _ = StringSplit(A(_paths, i), ';')
            path1 = self._FullPath(A(_dirs, 1))
            path = self._FileInfo(path1, 0)
            DirCreate(path1)
            for d in range(2, _dirs[0] + 1):
                iError = DirCreate(path + '\\' + A(_dirs, d))
        return iError

    def _DirRemove(self, sPathPlus):
        if sPathPlus == '':
            return 0
        aPath, _ = StringSplit(sPathPlus, '|')
        sPath = self._FullPath(A(aPath, 1))
        if sPath == '':
            return 0
        if aPath[0] > 1 and StringInStr(A(aPath, 2), 'e', 1):
            return self._DirRemoveEmpty(sPath)
        return DirRemove(sPath, 1)

    def _DirRemoveEmpty(self, sDirPath):
        """Ritorna (valore, error, extended) come la UDF originale."""
        sDirPath = re.sub(r'[\\/ ]+$', '', sDirPath)
        if sDirPath == '':
            return 0
        if not FileExists(sDirPath):
            return 0
        if 'D' not in FileGetAttrib(sDirPath):
            return 0
        if DirRemove(sDirPath, 0) == 1:
            return 1
        found = FindFiles(sDirPath + '\\*')
        if found is None:
            return 0
        removed_any = False
        for name, _ in found:
            nxt = sDirPath + '\\' + name
            if 'D' in FileGetAttrib(nxt):
                if self._DirRemoveEmpty(nxt):
                    removed_any = True
        if DirRemove(sDirPath, 0) == 1:
            return 2
        return 3 if removed_any else 0

    def _DirMove(self, string):
        _split, _ = StringSplit(string, '|')
        source = self._FullPath(A(_split, 1))
        destination = self._FullPath(A(_split, 2))
        if _split[0] == 2:
            return DirMove(source, destination, 0)
        if ieq(A(_split, 3), 'o'):
            self._DirMoveEx(source, destination, 1)
        else:
            self._DirMoveEx(source, destination, 0)
        return DirRemove(source, 1)

    def _DirMoveEx(self, sSource, sDest, iFlag=0):
        if sSource == '' or sDest == '':
            return 0
        if not FileExists(sSource):
            return 0
        if 'D' not in FileGetAttrib(sSource):
            return 0
        fInside = False
        new = re.sub(r'[\\/]+$', '', sDest)
        if new != sDest:
            fInside = True
        sDest = new
        new = re.sub(r'[\\/]+$', '', sSource)
        if new != sSource:
            fInside = False
        sSource = new
        if fInside:
            m = re.fullmatch(r'.*?[\\/]([^\\/]+)[\\/]*', sSource, re.S)
            if not m:
                return 0
            sDest += '\\' + m.group(1)
        iError = 0
        if not FileExists(sDest):
            iError = DirMove(sSource, sDest)
        if iError == 1:
            return 1
        if DirCreate(sDest) == 0:
            return 0
        FileMove(sSource + '\\*', sDest, iFlag)
        found = FindFiles(sSource + '\\*')
        if found is None:
            DirRemove(sSource)
            return 2
        for name, _ in found:
            ns, nd = sSource + '\\' + name, sDest + '\\' + name
            if 'D' in FileGetAttrib(ns):
                self._DirMoveEx(ns, nd, iFlag)
        DirRemove(sSource)
        return 3

    def _DirName(self, path):
        _path, _ = StringSplit(self._NormalPath(path), '\\')
        return A(_path, _path[0])

    def _FileCreatePlus(self, string):
        _paths, _ = StringSplit(string, '|')
        for i in range(1, _paths[0] + 1):
            _files, _ = StringSplit(A(_paths, i), ';')
            file1 = self._FullPath(A(_files, 1))
            path = self._FileInfo(file1, 0)
            self._EmptyFileCreate(file1)
            for d in range(2, _files[0] + 1):
                self._EmptyFileCreate(path + '\\' + A(_files, d))

    def _EmptyFileCreate(self, filepath):
        h = FileOpen(filepath, 10)
        if h:
            h.write('')
            h.close()

    def _FileCopy(self, string):
        _paths, err = StringSplit(string, '|')
        iError = ''
        if not err:
            destination = self._FullPath(A(_paths, 2))
            _source, _ = StringSplit(A(_paths, 1), ';')
            source = self._FullPath(A(_source, 1))
            flag = 9 if (_paths[0] == 3 and ieq(A(_paths, 3), 'o')) else 8
            if _source[0] != 1:
                # FEDELTA': anche il primo elemento ("Pathile1") viene
                # accodato a source_dir, quindi con piu' file il primo non
                # viene mai copiato (difetto dell'originale).
                for f in range(1, _source[0] + 1):
                    source_dir = self._FileInfo(source, 0)
                    iError = FileCopy(source_dir + '\\' + A(_source, f), destination, flag)
            else:
                iError = FileCopy(source, destination, flag)
        return iError

    def _FileDelete(self, string):
        _paths, _ = StringSplit(string, '|')
        iError = ''
        for i in range(1, _paths[0] + 1):
            files, _ = StringSplit(A(_paths, i), ';')
            path = self._FileInfo(A(files, 1), 0)
            FileDelete(self._FullPath(A(files, 1)))
            for f in range(2, files[0] + 1):
                iError = FileDelete(self._FullPath(path + '\\' + A(files, f)))
        return iError

    def _FileInfo(self, filepath, flag):
        filepath = self._NormalPath(filepath)
        pos = StringInStr(filepath, '\\', 0, -1)
        path = StringLeft(filepath, pos - 1)
        file = StringTrimLeft(filepath, pos)
        dot = StringInStr(file, '.', 0, -1)
        if dot == 0:
            name, ext = file, ''
        else:
            name, ext = StringLeft(file, dot - 1), StringTrimLeft(file, dot)
        return {0: path, 1: file, 2: name, 3: ext}.get(flag, '')

    def _FileMove(self, string):
        _split, _ = StringSplit(string, '|')
        source = self._FullPath(A(_split, 1))
        destination = self._FullPath(A(_split, 2))
        if _split[0] == 3 and ieq(A(_split, 3), 'o'):
            return FileMove(source, destination, 9)
        return FileMove(source, destination, 8)

    @staticmethod
    def _read_lines(file):
        """FileOpen(0)+FileRead+StringStripCR+StringSplit(@LF)+taglio delle
        righe vuote finali: ritorna (array AutoIt, ultima riga utile)."""
        txt = FileRead(file) or ''
        txt = txt.replace('\r', '')
        _read, _ = StringSplit(txt, '\n')
        lines = _read[0]
        while lines > 0 and _read[lines] == '':
            lines -= 1
        return _read, lines

    def _FixDriveLetter(self, string, sBase):
        _string, _ = StringSplit(string, '|')
        file = self._FullPath(A(_string, 1), sBase)
        casesense = 1
        driveletter = StringLeft(sBase, 1)
        if _string[0] > 1:
            skip = driveletter + A(_string, 2)
            if StringInStr(skip, '*'):
                casesense = 0
        else:
            skip = driveletter
        _replace = [L for L in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if not StringInStr(skip, L, casesense)]
        replaces = False
        if FileExists(file):
            _read, lines = self._read_lines(file)
            # FEDELTA': il contenuto del file viene "valutato" con
            # ExpandVarStrings attivo, quindi $var$/@macro@/%env% noti
            # vengono espansi anche nelle righe riscritte.
            _read = [_read[0]] + [self.X(x) for x in _read[1:]]
            _write = [None] * (lines + 1)
            for l in range(1, lines + 1):
                for X in _replace:
                    for sep in (':\\', ':/'):
                        if StringInStr(_read[l], X + sep, casesense):
                            _read[l] = StringReplace(_read[l], X + sep, driveletter + sep, 0, casesense)
                            replaces = True
                _write[l] = _read[l]
            if replaces:
                h = FileOpen(file, 2)
                if h:
                    for l in range(1, lines + 1):
                        h.write_line(_write[l])
                    h.close()

    def _FixUserProfile(self, userprofile, dir_, name):
        cfgfile = userprofile + '\\x-launcher.cfg'
        if FileExists(cfgfile):
            old = self.IniRead(cfgfile, 'UserProfile', name, '')
            if not ieq(dir_, old):
                DirMove(userprofile + '\\' + old, userprofile + '\\' + dir_)
                IniWrite(cfgfile, 'UserProfile', name, dir_)
        else:
            DirCreate(userprofile)
            IniWrite(cfgfile, 'UserProfile', name, dir_)

    def _FullPath(self, string, sBase=None):
        if sBase is None:
            sBase = self.Root
        string = str(string)
        if string == '':
            return string
        if StringLeft(string, 2) == '\\\\':
            return string
        _slash, _ = StringSplit(self._NormalPath(string), '\\')
        first = _slash[1]
        if first == '':
            fullpath = StringLeft(sBase, 2) + string
        elif first == '.':
            fullpath = sBase + StringTrimLeft(string, 1)
        elif first == '..':
            up, _ = StringSplit(string, '..', 1)
            cd, _ = StringSplit(sBase, '\\')
            diff = cd[0] - up[0] + 1
            if diff <= 0:
                self.Exit(10)
            fullpath = cd[1]
            for i in range(2, diff + 1):
                fullpath = fullpath + '\\' + cd[i]
            fullpath = fullpath + up[up[0]]
        else:
            fullpath = string
        return fullpath

    def _FullPathPlus(self, string):
        _string, err = StringSplit(string, '|')
        if err:
            return self._FullPath(string)
        options = _string[_string[0]]
        if StringInStr(options, '='):
            newstring = _string[1]
            for s in range(2, _string[0]):
                newstring = newstring + '|' + _string[s]
            return newstring
        newstring = self._FullPath(_string[1])
        if StringInStr(options, '~'):
            newstring = FileGetShortName(newstring)
        if StringInStr(options, '%20'):
            newstring = self._PathEncode(newstring)
        if StringInStr(options, '\\\\'):
            newstring = StringReplace(newstring, '\\', '\\\\')
        if StringInStr(options, '/'):
            newstring = StringReplace(newstring, '\\', '/')
        if StringInStr(options, '"'):
            newstring = '"' + newstring + '"'
        return newstring

    def _IniReadPlus(self, filename, section, key, default):
        var = self.IniRead(filename, section, key, default)
        return default if var == '' else var

    # --- Java -------------------------------------------------------------

    def _JavaCheck(self, AppName, ScriptIni, LibPath, RootPath):
        iLang = self._Language()
        s_JavaWinPath, s_JavaWinVer = '', '0'
        s_JavaPackVer = '0'
        self._DebugWrite('Javacheck : executing')
        JavaNeeded = self.IniRead(ScriptIni, 'Options', 'Java', 'false')
        s_JavaPackPath = self.X('$Lib$\\Java')
        s_version = RegRead('HKEY_LOCAL_MACHINE\\SOFTWARE\\JavaSoft\\Java Runtime Environment', 'CurrentVersion')
        if s_version != '':
            s_JavaWinPath = RegRead('HKEY_LOCAL_MACHINE\\SOFTWARE\\JavaSoft\\Java Runtime Environment\\' + str(s_version), 'JavaHome')
            if not FileExists(s_JavaWinPath):
                s_JavaWinPath = ''
        if ieq(JavaNeeded, 'false') and s_JavaWinPath == '':
            return s_JavaPackPath
        if ieq(JavaNeeded, 'true') or ieq(JavaNeeded, 'optional'):
            self._JavaGet(AppName, ScriptIni, LibPath, RootPath, iLang, s_JavaWinPath)
        if ieq(JavaNeeded, 'optional') and s_JavaWinPath == '' and not FileExists(s_JavaPackPath + '\\bin\\javaw.exe'):
            IniWrite(ScriptIni, 'Options', 'Java', 'false')
            return s_JavaPackPath
        if FileExists(str(s_JavaWinPath) + '\\bin\\javaw.exe'):
            s_JavaWinVer = FileGetVersion(str(s_JavaWinPath) + '\\bin\\javaw.exe')
        if FileExists(s_JavaPackPath + '\\bin\\javaw.exe'):
            s_JavaPackVer = FileGetVersion(s_JavaPackPath + '\\bin\\javaw.exe')
        # FEDELTA': confronto fra stringhe (lessicografico) come in AutoIt.
        if alower(s_JavaWinVer) >= alower(s_JavaPackVer):
            return s_JavaWinPath
        return s_JavaPackPath

    def _JavaGet(self, AppName, ScriptIni, LibPath, RootPath, iLang, s_JavaWinPath):
        """JavaGet: installa/aggiorna il JRE portatile in $Lib$\\Java.

        A cosa serve Java in un launcher scritto in Python? A niente per il
        launcher stesso: serve ai programmi Java portatili lanciati da
        py-Launch (PathToExe=$Java$\\bin\\javaw.exe), che hanno bisogno di
        un JRE. _JavaCheck sceglie il JRE piu' recente fra quello installato
        nel PC e quello del pacchetto ($Lib$\\Java) e lo espone come $Java$.

        PERCHE' IL DOWNLOAD NON FUNZIONA PIU': l'originale scaricava il setup
        di Java da http://www.winpenpack.com/main/request.php?956, un
        redirect gestito dal sito winPenPack, oggi non piu' raggiungibile.
        Inoltre quel setup (JRE 6/7 con core.zip e file .pack da
        decomprimere con unpack200) non esiste piu': Oracle distribuisce
        JRE/JDK in formati diversi e unpack200 e' stato rimosso da Java 14.
        Per questo il caso "1 = Download" mostra un avviso e si comporta
        come se l'utente avesse annullato. Restano attivi i casi
        "2 = Aggiornamento" e "3 = Installazione" da un setup gia' presente
        in $Lib$\\Java\\setup, che non richiedono la rete."""
        s7Zip = '..\\7za\\7z.exe'
        sJava, sJavaw = 'bin\\java.exe', 'bin\\javaw.exe'
        sUnPack = 'bin\\unpack200.exe'
        sSetup = 'setup\\*.exe'
        self._DebugWrite('Javaget : executing')
        if not FileExists(LibPath + '\\Java'):
            self._DirCreate(LibPath + '\\Java')
        FileChangeDir(LibPath + '\\Java')
        action = self._JavaSearch(sJava, sJavaw, sSetup, s_JavaWinPath)
        if action == 0:
            return 0
        if action == 1:
            # Download disattivato: server dell'originale dismesso (vedi docstring).
            msg = ["Java non presente nel pacchetto.\r\n"
                   "Il download automatico non \u00e8 pi\u00f9 disponibile (server dell'X-Launcher originale dismesso).\r\n"
                   "Copiare manualmente un JRE in \"" + LibPath + "\\Java\".",
                   "Java not found in the package.\r\n"
                   "Automatic download is no longer available (original X-Launcher server discontinued).\r\n"
                   "Please copy a JRE manually into \"" + LibPath + "\\Java\"."]
            MsgBox(48, AppName, msg[iLang])
            return 0
        if action == 2:
            self.iMsgBoxAnswer = MsgBox(49, AppName, self.aMessage[3][iLang])
            if self.iMsgBoxAnswer == 2:
                return 1
        if self._JavaRunning() != 0:
            self.iMsgBoxAnswer = MsgBox(1 + 48 + 262144, AppName, self.aMessage[7][iLang])
            if self.iMsgBoxAnswer == 2:
                return 2
        if self._JavaRunning() != 0:
            return 2
        self._tray().tip(AppName, self.aMessage[4][iLang], 10, 1)
        self._JavaBackup(self.sJBak)
        if not self._UnZip(sSetup, '.\\', s7Zip):
            self._Error_Msg(1, iLang)
        # FEDELTA': nell'originale "If @error" dopo FileDelete non scatta mai
        # (FileDelete non imposta @error).
        FileDelete('patchjre.exe')
        FileDelete('zipper.exe')
        if not self._UnZip('core.zip', '.\\', s7Zip):
            self._Error_Msg(1, iLang)
        FileDelete('core.zip')
        FileMove('regutils.dll', 'bin\\regutils.dll', 1)
        FileCopy('bin\\msvcr71.dll', 'bin\\new_plugin\\msvcr71.dll', 1)
        FileCopy('bin\\npdeploytk.dll', 'bin\\new_plugin\\npdeploytk.dll', 1)
        self._UnPack('lib\\*.pack', sUnPack)
        self._UnPack('lib\\ext\\*.pack', sUnPack)
        self._UnPack('lib\\servicetag\\*.pack', sUnPack)
        RunWait(sJava + ' -Xshare:dump', os.getcwd(), SW_HIDE)
        FileDelete('setup\\*.*')
        DirRemove(self.sJBak, 1)
        self._tray().hide()
        return 0

    def _Language(self):
        return 0 if OSLang() in ('0410', '0810') else 1

    def _Error_Msg(self, iMsg, iLang):
        MsgBox(16 + 262144, self.sJGAppName, self.aMessage[iMsg][iLang])
        self._JavaResume(self.sJBak)

    def _JavaSearch(self, sJava, sJavaw, sSetup, s_JavaWinPath):
        iAction = 2
        if not FileExists(sJava) or FileGetSize(sJavaw) < 1000:
            iAction += 1
        sPath = self._SearchSetup(sSetup)
        if sPath == '' or not FileExists(sPath):
            iAction -= 2
        if s_JavaWinPath != '' and iAction == 1:
            iAction = 0
        return iAction

    @staticmethod
    def _SearchSetup(sSearch):
        found = FindFiles(sSearch)
        if not found:
            return ''
        sDir = re.sub(r'[^\\/]+$', '', sSearch, count=1)
        return sDir + found[0][0]

    @staticmethod
    def _JavaBackup(sBackup):
        if not FileExists('bin'):
            return 0
        DirRemove(sBackup, 1)
        DirCreate(sBackup)
        FileMove('*', sBackup + '\\*', 0)
        DirMove('bin', sBackup + '\\bin', 0)
        DirMove('lib', sBackup + '\\lib', 0)
        return 1

    @staticmethod
    def _JavaResume(sBackup):
        if not FileExists(sBackup):
            return 0
        FileDelete('*.*')
        FileMove(sBackup + '\\*', '*', 0)
        DirMove(sBackup + '\\bin', 'bin', 0)
        DirMove(sBackup + '\\lib', 'lib', 0)
        DirRemove(sBackup, 1)
        return 1

    @staticmethod
    def _UnPack(sSearch, sUnPack):
        if not FileExists(sUnPack):
            return 0
        found = FindFiles(sSearch)
        if found is None:
            return 0
        sDir = re.sub(r'[^\\/]+$', '', sSearch, count=1)
        count = 0
        for name, is_dir in found:
            if 'D' in FileGetAttrib(name):
                continue
            dest = re.sub(r'\.pack$', '.jar', name, count=1)
            code, err = RunWait(sUnPack + ' -r -q ' + sDir + name + ' ' + sDir + dest, os.getcwd(), SW_HIDE)
            if err or code > 1:
                continue
            count += 1
        return count

    @staticmethod
    def _UnZip(sZipPath, sDestDir, s7Zip):
        if not FileExists(s7Zip):
            return 0
        param = ' x "' + sZipPath + '" -o"' + sDestDir + '"' + ' -aoa'
        code, err = RunWait(s7Zip + param, os.getcwd(), SW_HIDE)
        if err or code != 0:
            return 0
        return 1

    @staticmethod
    def _JavaRunning():
        return ProcessExists('javaw.exe') or ProcessExists('java.exe')

    # --- percorsi -----------------------------------------------------------

    @staticmethod
    def _NormalPath(path):
        parts, _ = StringSplit(str(path).replace('/', '\\'), '\\')
        normal = parts[1]
        for p in parts[2:]:
            if p != '':
                normal = normal + '\\' + p
        return normal

    @staticmethod
    def _PathEncode(path):
        out = []
        for b in str(path).encode('utf-8'):
            if 45 <= b <= 58 or 65 <= b <= 90 or b == 92 or b == 95 or 97 <= b <= 122 or b == 126:
                out.append(chr(b))
            else:
                out.append('%%%02X' % b)
        return ''.join(out)

    def _ProcessExistsOther(self, sProcessName=''):
        """Vero se ci sono almeno 2 istanze del launcher.
        Nota PyInstaller --onefile: ogni istanza e' composta da 2 processi
        con lo stesso nome (bootloader + figlio Python); si contano solo
        quelli il cui padre non ha lo stesso nome, cioe' le istanze reali."""
        if sProcessName == '':
            sProcessName = self.py_script_name
        procs = ProcessList(sProcessName)
        if getattr(sys, 'frozen', False):
            pids = {p[1] for p in procs}
            procs = [p for p in procs if p[2] not in pids]
        return len(procs) >= 2

    def _Run(self, commandLine, runWait, hideShellWindow):
        if ieq(hideShellWindow, 'true'):
            if ieq(runWait, 'true'):
                self._DebugWrite('===== RunWait program : ' + commandLine)
                RunWait(EnvGet('COMSPEC') + ' /c ' + commandLine, '', SW_HIDE)
            else:
                self._DebugWrite('===== Run program : ' + commandLine)
                Run(EnvGet('COMSPEC') + ' /c ' + commandLine, '', SW_HIDE)
        else:
            if ieq(runWait, 'true'):
                self._DebugWrite('===== RunWait program : ' + commandLine)
                RunWait(commandLine)
            else:
                self._DebugWrite('===== Run program : ' + commandLine)
                Run(commandLine)

    def _RunWait(self, string, sBase):
        """Ritorna l'@error della UDF: 0 ok, 3 avvio fallito, 4 exit code <> 0."""
        _split, _ = StringSplit(string, '|')
        filepath = self._FullPath(A(_split, 1), sBase)
        ext = self._FileInfo(filepath, 3)
        if _split[0] == 2 and A(_split, 2) != '':
            p = _split[2]
            parameters = (' ' + p) if StringLeft(p, 1) in ('-', '/') else (' "' + p + '"')
        else:
            parameters = ''
        ste = '"' + filepath + '"' + parameters
        if any(ieq(ext, e) for e in ('exe', 'bat', 'com', 'pif')):
            code, err = RunWait(ste)
        else:
            code, err = RunWait(EnvGet('COMSPEC') + ' /c ' + ste, '', SW_HIDE)
        self.py_last_run = (filepath, code, err)  # per il messaggio di errore del primo avvio
        if err:
            return 3
        if code != 0:
            return 4
        return 0

    def _SetPath(self, string, log, logfile):
        if string != '':
            _paths, _ = StringSplit(string, ';')
            path = self._FullPath(_paths[1])
            for i in range(2, _paths[0] + 1):
                path = path + ';' + self._FullPath(_paths[i])
            EnvSet('PATH', path)
            if ieq(log, 'true'):
                IniWrite(logfile, 'Environment', 'PATH', path)

    def _SetEnv(self, var, value, log, logfile):
        value = self._FullPathPlus(value)
        EnvSet(var, value)
        if ieq(log, 'true'):
            IniWrite(logfile, 'Environment', var, value)

    def _SplashScreen(self, title, img, time_, tempdir, rootdir):
        if img != '':
            img = self._FullPath(img, rootdir)
        if img == '' or not FileExists(img):
            img = tempdir + '\\x-splash.jpg'
            try:
                with open(img, 'wb') as f:
                    f.write(default_splash_bytes())
            except OSError:
                pass
        if not FileExists(img):
            return False
        size = self._ImageGetSize(img)
        if not isinstance(size, list):
            return False
        width, height = size
        t = au_number(time_)
        if t < 500:
            t = 3000
        opt = -1 if title != '' else 1
        SplashImageOn(title, img, width, height, opt)
        Sleep(t)
        SplashOff()
        return True

    def _tray(self):
        if self.py_tray is None:
            self.py_tray = Tray(self.py_script_full_path, self.py_script_name)
        return self.py_tray

    def _TrayTipOn(self, title, time_):
        tray = self._tray()
        tray.show()
        tray.tip(title, 'Software made portable with py-PortaPack Technology\r\nhttps://pyportapack.github.io/', 3, 1 + 16)
        # AdlibEnable("_TrayTipOff", $time)
        t = threading.Timer(max(au_number(time_), 0) / 1000.0, self._TrayTipOff)
        t.daemon = True
        t.start()
        return True

    def _TrayTipOff(self):
        if self.py_tray is not None:
            self.py_tray.hide()

    def _StringReplace(self, file, begin, end, replace, overwrite=False):
        if not FileExists(file):
            return
        _read, lines = self._read_lines(file)
        _read = [_read[0]] + [self.X(x) for x in _read[1:]]  # FEDELTA': vedi _FixDriveLetter
        replaces = False
        _write = [None] * (lines + 1)
        for l in range(1, lines + 1):
            line = _read[l]
            if StringInStr(line, begin) != 0 and StringInStr(line, end) != 0:
                _begin, _ = StringSplit(line, begin, 1)
                _end, _ = StringSplit(line, end, 1)
                if overwrite:
                    _write[l] = A(_begin, 1) + replace + A(_end, 2)
                else:
                    _write[l] = A(_begin, 1) + begin + replace + end + A(_end, 2)
                if _write[l] != line:
                    replaces = True
            else:
                _write[l] = line
        if replaces:
            h = FileOpen(file, 2)
            if h:
                for l in range(1, lines + 1):
                    h.write_line(_write[l])
                h.close()

    def _StringRegExpReplace(self, file, string, flag):
        count, modifier = 0, ''
        delimiter, _ = StringSplit(flag, '|')
        if delimiter[0] > 1 and IsInt(delimiter[2]):  # FEDELTA': sempre falso
            count = delimiter[2]
        if delimiter[0] > 2 and delimiter[3] != '':
            modifier = delimiter[3]
        pattern, err = StringSplit(string, delimiter[1], 1)
        if err or pattern[0] != 2:
            return 0
        p1 = self._RegExpProtector(pattern[1], 1)
        p2 = self._RegExpProtector(pattern[2], 2, modifier)
        if not FileExists(file):
            return 0
        read = FileRead(file)
        if read is None:
            return 0
        try:
            write = re.sub(pcre_to_python(p1), autoit_repl_to_python(p2), read, count=count)
        except (re.error, IndexError):
            return 0
        if write == read:
            return 0
        h = FileOpen(file, 2)
        if h:
            h.write(write)
            h.close()
        return 1

    def _RegExpProtector(self, pattern, type_=1, modifier=''):
        matches = re.findall(r'(.*?)(\{([$@%])([a-zA-Z_]+\w*)\3\})', pattern, re.S)
        if not matches:
            return pattern
        result, length = '', 0
        g = self.py_globals()
        for before, whole, kind, name in matches:
            if kind == '@':
                v = self.macro(name)
                sValue = '' if v is None else str(v)
            elif kind == '$':
                v = g.get(alower(name), '')
                sValue = '' if isinstance(v, list) else str(v)
            else:
                sValue = EnvGet(name)
            if modifier != '':
                sValue = self._FullPathPlus(sValue + '|' + modifier)
            protect = r'[\\$^\[\](){}*+?.|]' if type_ == 1 else r'[\\$]'
            sValue = re.sub(protect, lambda m: '\\' + m.group(0), sValue)
            result += before + sValue
            length += len(before) + len(whole)
        result += pattern[length:]
        return result

    def _WriteToFile(self, file, line, content):
        if ieq(line, 'EOF'):
            h = FileOpen(file, 9)
            if h:
                h.write_line(content)
                h.close()
        elif StringInStr(line, 'Line'):
            lineNum = StringTrimLeft(line, 4)
            if StringIsInt(lineNum):
                n = int(lineNum)
                if FileExists(file):
                    _read, lines = self._read_lines(file)
                    _read = [_read[0]] + [self.X(x) for x in _read[1:]]  # FEDELTA'
                    h = FileOpen(file, 2)
                    if n <= lines:
                        if n < 0:
                            if h:
                                h.close()
                            raise AutoItFatal(ERR_SUBSCRIPT)
                        _read[n] = content
                    if h:
                        for l in range(1, lines + 1):
                            h.write_line(_read[l])
                        if n > lines:
                            for _ in range(lines + 1, n):
                                h.write_line('')
                            h.write_line(content)
                        h.close()
                else:
                    h = FileOpen(file, 9)
                    if h:
                        for _ in range(1, n):
                            h.write_line('')
                        h.write_line(content)
                        h.close()

    def _WriteToPref(self, file, begin, mid, end, pref, value):
        newline = begin + pref + mid + value + end
        if FileExists(file):
            _read, lines = self._read_lines(file)
            _read = [_read[0]] + [self.X(x) for x in _read[1:]]  # FEDELTA'
            replaces = exists = False
            _write = [None] * (lines + 1)
            for l in range(1, lines + 1):
                if StringInStr(_read[l], begin + pref + mid) != 0:
                    _write[l] = newline
                    if _write[l] != _read[l]:
                        replaces = True
                    exists = True
                else:
                    _write[l] = _read[l]
            if replaces:
                h = FileOpen(file, 2)
                if h:
                    for l in range(1, lines + 1):
                        h.write_line(_write[l])
                    h.close()
            if not exists:
                h = FileOpen(file, 1)
                if h:
                    h.write_line(newline)
                    h.close()
        else:
            h = FileOpen(file, 9)
            if h:
                h.write_line(newline)
                h.close()

    def _ExpandMultiPath(self, szMultiPath, bOnlyIfExist=False):
        array = [0]
        paths, _ = StringSplit(szMultiPath, '|')
        for p in paths[1:]:
            if re.search(r'\*|\?', p):
                full = self._FullPath(p)
                d, f = os.path.split(full)
                found = FindFiles(full)
                if found:
                    for name, is_dir in found:
                        if not is_dir:
                            array.append(d + '\\' + name if d else name)
                            array[0] += 1
            else:
                if not bOnlyIfExist or FileExists(p):
                    array.append(p)
                    array[0] += 1
        return array

    def _FirstRun(self):
        """Ritorna l'@error: 0 ok, 3 errore."""
        self._DebugWrite('[FirstRunOperations] : about to execute ')
        statusfirstrun = self.IniRead(self.TempLog, 'Status', 'FirstRun', 'false')
        if ieq(statusfirstrun, 'true') and self._ProcessExistsOther():
            if ieq(self.Lang, 'it'):
                msg = '"' + self.py_script_name + '"\r\nsta gi\u00e0 eseguendo operazioni per la prima esecuzione'
            else:
                msg = '"' + self.py_script_name + '"\r\nalready executing first run operations'
            MsgBox(48, self.ScriptName, msg)
            self.Exit(3)
        DirCreate(self.Temp)
        IniWrite(self.TempLog, 'Status', 'FirstRun', 'true')
        ops = self.IniReadSection(self.ScriptIni, 'FirstRunOperations')
        if ops is not None:
            for key, val in ops[1:]:
                self._DebugWrite('--> ' + key + '=' + val)
                if val == '':
                    continue
                k = alower(key)
                if k == 'dircopy':
                    self._DirCopy(val)
                elif k == 'dircreate':
                    self._DirCreate(val)
                elif k == 'dirmove':
                    self._DirMove(val)
                elif k == 'dirremove':
                    self._DirRemove(val)
                elif k == 'filecopy':
                    self._FileCopy(val)
                elif k == 'filecreate':
                    self._FileCreatePlus(val)
                elif k == 'filedelete':
                    self._FileDelete(val)
                elif k == 'filemove':
                    self._FileMove(val)
                elif k == 'runfile':
                    self.py_last_run = None
                    if self._RunWait(val, self.Root):
                        return 3
        IniWrite(self.ScriptIni, 'Options', 'FirstRun', 'false')
        IniWrite(self.TempLog, 'Status', 'FirstRun', 'false')
        self._DebugWrite('[FirstRunOperations] : executed ')
        return 0

    # Codici di uscita di build_app (e di build_mozilla/build_lazarus della 1.1)
    py_tool_errors = {
        1: ('ricetta o parametri non validi', 'invalid recipe or parameters'),
        2: ('download non riuscito: controlla la connessione', 'download failed: check the connection'),
        3: ('firma digitale o hash non validi', 'invalid digital signature or hash'),
        4: ('estrazione non riuscita', 'extraction failed'),
        5: ('programma aperto: chiudilo e riprova', 'program is open: close it and retry'),
    }

    def _FirstRunErrorText(self, it=True):
        """Dettaglio dell'errore del primo avvio (vuoto se non e' un RunFile)."""
        last = getattr(self, 'py_last_run', None)
        if not last:
            return ''
        path, code, err = last
        name = os.path.basename(path)
        if err and not os.path.isfile(path):
            if it:
                return 'File non trovato:\r\n' + path + '\r\n(manca la cartella Lib del pacchetto?)'
            return 'File not found:\r\n' + path + '\r\n(is the Lib folder of the package missing?)'
        if err:
            return ('Impossibile avviare:\r\n' if it else 'Cannot start:\r\n') + path
        if it:
            text = name + ' è terminato con codice ' + str(code)
        else:
            text = name + ' exited with code ' + str(code)
        stem = alower(os.path.splitext(name)[0])
        if stem in ('build_app', 'build_mozilla', 'build_lazarus') and code in self.py_tool_errors:
            text += ':\r\n' + self.py_tool_errors[code][0 if it else 1]
        return text

    def _SystemLanguage(self, sLang):
        sLang = EnvGet('LANG')
        if sLang == '':
            sLang = 'it' if OSLang() in ('0410', '0810') else 'en'
        return sLang

    def _AddFonts(self, string):
        self._DebugWrite('AddFonts : about to execute')
        for font in self._ExpandMultiPath(string, True)[1:]:
            self._DebugWrite('AddFonts : adding ' + font)
            gdi32.AddFontResourceW(font)
        self._DebugWrite('AddFonts : announcing')
        _broadcast_fontchange(50)
        self._DebugWrite('AddFonts : executed')

    def _RemoveFonts(self, string):
        self._DebugWrite('RemoveFonts : about to execute')
        for font in self._ExpandMultiPath(string, True)[1:]:
            self._DebugWrite('RemoveFonts : removing ' + font)
            gdi32.RemoveFontResourceW(font)
        self._DebugWrite('RemoveFonts : announcing')
        _broadcast_fontchange(100)
        self._DebugWrite('RemoveFonts : executed')

    def _DebugWrite(self, string):
        if not (ieq(self.Debug, 'true') or ieq(self.Debug, 'false')):
            if FileExists(self.ScriptIni):
                self.Debug = self._IniReadPlus(self.ScriptIni, 'Options', 'Debug', 'false')
                if ieq(self.Debug, 'true'):
                    self.DebugFile = self.py_script_dir + '\\' + self.ScriptName + '.dbg'
            else:
                self.Debug = 'false'
        if ieq(self.Debug, 'true'):
            now = datetime.datetime.now()
            msg = now.strftime('%Y-%m-%d %H:%M:%S') + ' : ' + str(string)
            h = FileOpen(self.DebugFile, 1)
            if h:
                h.write_line(msg)
                h.close()

    # --- image_get_size.au3 ------------------------------------------------

    @staticmethod
    def _FileReadAtOffsetHEX(sFile, nOffset, nBytes):
        try:
            with open(sFile, 'rb') as f:
                f.seek(max(nOffset - 1, 0))
                data = f.read(nBytes)
        except OSError:
            data = b''
        data = data + b'\0' * (nBytes - len(data))
        return data.hex().upper()

    @staticmethod
    def _Dec(sHexStr, nByteOrder):
        if nByteOrder:
            return Dec(sHexStr)
        t = ''
        while len(sHexStr) > 0:
            t += sHexStr[-2:]
            sHexStr = sHexStr[:-2]
        return Dec(t)

    def _ImageGetSize(self, sFile):
        sHeader = self._FileReadAtOffsetHEX(sFile, 1, 24)
        idents = ['FFD8', '424D', '89504E470D0A1A', '4749463839', '4749463837', '4949', '4D4D']
        for i, ident in enumerate(idents, 1):
            if sHeader.startswith(ident):
                if i == 1:
                    return self._ImageGetSizeJPG(sFile)
                if i == 2:
                    return self._ImageGetSizeSimple(sHeader, 19, 23, 0)
                if i == 3:
                    return self._ImageGetSizeSimple(sHeader, 19, 23, 1)
                if i in (4, 5):
                    return self._ImageGetSizeSimple(sHeader, 7, 9, 0)
                if i == 6:
                    return self._ImageGetSizeTIF(sFile, 0)
                if i == 7:
                    return self._ImageGetSizeTIF(sFile, 1)
        return ''

    def _ImageGetSizeSimple(self, sHeader, nXoff, nYoff, nByteOrder):
        return [self._Dec(StringMid(sHeader, nXoff * 2 - 1, 4), nByteOrder),
                self._Dec(StringMid(sHeader, nYoff * 2 - 1, 4), nByteOrder)]

    def _ImageGetSizeJPG(self, sFile):
        size = [0, 0]
        nFileSize = FileGetSize(sFile)
        nPos = 3
        while nPos < nFileSize:
            sData = self._FileReadAtOffsetHEX(sFile, nPos, 4)
            if sData[:2] == 'FF':
                if StringInStr('C0 C2 CA C1 C3 C5 C6 C7 C9 CB CD CE CF', sData[2:4]):
                    sSeg = self._FileReadAtOffsetHEX(sFile, nPos + 5, 4)
                    size[1] = Dec(sSeg[:4])
                    size[0] = Dec(sSeg[-4:])
                    return size
                nPos = nPos + Dec(sData[-4:]) + 2
            else:
                break
        return ''

    def _ImageGetSizeTIF(self, sFile, nByteOrder):
        size = [0, 0]
        nTagsOffset = self._Dec(self._FileReadAtOffsetHEX(sFile, 5, 4), nByteOrder) + 1
        nFieldCount = self._Dec(self._FileReadAtOffsetHEX(sFile, nTagsOffset, 2), nByteOrder)
        for i in range(nFieldCount):
            sField = self._FileReadAtOffsetHEX(sFile, nTagsOffset + 2 + 12 * i, 12)
            sTag = sField[:4]
            if nByteOrder:
                sTag = sTag[-2:] + sTag[:2]
            if sTag == '0001':
                size[0] = self._Dec(sField[-8:], nByteOrder)
            elif sTag == '0101':
                size[1] = self._Dec(sField[-8:], nByteOrder)
        if size[0] == 0 or size[1] == 0:
            return ''
        return size

    # ------------------------------------------------------------------
    #  x-registry.au3
    # ------------------------------------------------------------------

    @staticmethod
    def _RegKeyGet(file):
        keys = IniReadSectionNames(file)
        return keys[1] if keys else ''

    def _RegFileInstall(self, string, backupdir):
        DirCreate(backupdir)
        _files, _ = StringSplit(string, '|')
        for i in range(1, _files[0] + 1):
            _regs, _ = StringSplit(_files[i], ';')
            reg1 = self._FullPath(_regs[1])
            path = self._FileInfo(reg1, 0)
            self._RegKeyLoad(reg1, backupdir + '\\backup-' + str(i) + '1' + '.reg')
            for r in range(2, _regs[0] + 1):
                self._RegKeyLoad(path + '\\' + _regs[r], backupdir + '\\backup-' + str(i) + str(r) + '.reg')

    def _RegKeyLoad(self, regfile, backupfile):
        keys = IniReadSectionNames(regfile)
        if keys is not None:
            self._RegEdit(backupfile, 'EXPORT', keys[1])
            RegDelete(keys[1])
            self._RegEdit(regfile)

    def _RegFileRestore(self, string, backupdir):
        _files, _ = StringSplit(string, '|')
        star = _files[_files[0]] == '*'
        _f = _files[0] - 1 if star else _files[0]
        for i in range(1, _f + 1):
            _regs, _ = StringSplit(_files[i], ';')
            reg1 = self._FullPath(_regs[1])
            key1 = self._RegKeyGet(reg1)
            self._RegEdit(reg1, 'EXPORT', key1)
            path = self._FileInfo(reg1, 0)
            if not star:
                RegDelete(key1)
            for r in range(2, _regs[0] + 1):
                reg = path + '\\' + _regs[r]
                key = self._RegKeyGet(reg)
                self._RegEdit(reg, 'EXPORT', key)
                if not star:
                    RegDelete(key)
        if not star:
            for name, is_dir in (FindFiles(backupdir + '\\*.reg') or []):
                self._RegEdit(backupdir + '\\' + name)
        DirRemove(backupdir, 1)

    def _WriteToReg(self, file, mainkey, subkey, name, value):
        self.py_expand = False
        try:
            sRegVersion = ''
            if FileExists(file) and ieq(self._RegKeyGet(file), mainkey):
                sRegVersion = FileReadLine(file, 1)
            if not (ieq(sRegVersion, 'REGEDIT4') or ieq(sRegVersion, 'Windows Registry Editor Version 5.00')):
                h = FileOpen(file, 10)
                if h:
                    h.write_line('REGEDIT4')
                    h.write_line('[' + mainkey + ']')
                    h.close()
            if not (subkey == '' and name == '' and value == ''):
                key = mainkey if subkey == '' else mainkey + '\\' + subkey
                if value != '':
                    value = self._FullPathPlus(value)
                IniWrite(file, key, name, value)
        finally:
            self.py_expand = True

    def _RegEdit(self, sFile='', sOperation='IMPORT', sKey=''):
        sExePath = _sysdir(k32.GetSystemDirectoryW)
        sCommand = sExePath + '\\reg.exe'
        sPostOpt = ' /y'
        sRegManager = self._RegManager()
        if sRegManager:
            sCommand = sRegManager
            sPostOpt = ''
        if sOperation == 'IMPORT':
            sCommand += ' IMPORT "' + sFile + '"'
        elif sOperation == 'EXPORT':
            FileDelete(sFile)
            sCommand += ' EXPORT "' + sKey + '" "' + sFile + '"' + sPostOpt
        else:
            return 0
        _, err = RunWait(sCommand, sExePath, SW_HIDE)
        return 0 if err else 1

    def _RegManager(self):
        sRequireAdmin = self.IniRead(self.ScriptIni, 'Options', 'RegEdit', 'RequireAdmin')
        if ieq(sRequireAdmin, 'True') or ieq(sRequireAdmin, 'request'):
            return self._RegManagerExt()
        return ''

    def _RegManagerExt(self):
        sRegManager = self.IniRead(self.GlobalConfig, 'FileToRun', 'RegEdit', '')
        if sRegManager == '':
            sRegManager = self.IniRead(self.ScriptIni, 'FileToRun', 'RegEdit', '')
        if sRegManager == '':
            return ''
        sRegManager = self._FullPath(sRegManager, self.Root)
        if not FileExists(sRegManager) or 'D' in FileGetAttrib(sRegManager):
            return ''
        return sRegManager

    # ------------------------------------------------------------------
    #  x-launcher.au3 (corpo principale)
    # ------------------------------------------------------------------

    def resolve_script_ini(self):
        """$ScriptIni: variabile d'ambiente, altrimenti INI accanto all'exe.
        Novita' py-Launch: PYCONFIG prima di XCONFIG; per i nomi con
        prefisso py-/X- si cerca prima py-Nome.ini e poi X-Nome.ini. Se non
        esiste nessuno dei due si usa il nome dell'exe (verra' creato)."""
        for var in ('PYCONFIG', 'XCONFIG'):
            if EnvGet(var) != '':
                return EnvGet(var)
        own = self.py_script_dir + '\\' + self.ScriptName + '.ini'
        base = None
        for pfx in PY_PREFIXES:
            if alower(self.ScriptName).startswith(alower(pfx)):
                base = self.ScriptName[len(pfx):]
                break
        if base is not None:
            for pfx in PY_PREFIXES:
                cand = self.py_script_dir + '\\' + pfx + base + '.ini'
                if FileExists(cand):
                    return cand
        return own

    @staticmethod
    def is_config_switch(arg: str) -> bool:
        return bool(StringInStr(arg, '--py-launch-config') or StringInStr(arg, '--py-launcher-config')
                    or StringInStr(arg, '--x-launcher-config'))

    def global_config(self):
        for name in ('py-Launch.cfg', 'py-Launcher.cfg', 'X-Launcher.cfg'):
            cand = self.py_script_dir + '\\' + name
            if FileExists(cand):
                return cand
        return self.ScriptIni

    def main(self):
        cmd = self.py_cmdline
        self.ScriptName = self._FileInfo(self.py_script_full_path, 2)
        self.ScriptIni = self.resolve_script_ini()

        if cmd[0] != 0 and self.is_config_switch(cmd[1]):
            self.Cmd1 = 2
            _xcmd, _ = StringSplit(cmd[1], '=')
            if _xcmd[0] == 2:
                self.ScriptIni = self._FullPath(self.X(_xcmd[2]), self.py_script_dir)
                self.ScriptName = self._FileInfo(self.ScriptIni, 2)
            else:
                if not FileExists(self.ScriptIni):
                    try:
                        with open(self.ScriptIni, 'wb') as f:
                            f.write(DEFAULT_INI)
                    except OSError:
                        pass
                self.Exit(1)
        else:
            self.Cmd1 = 1

        self.ScriptIniDir = self._FileInfo(self.ScriptIni, 0)

        # FEDELTA': nell'originale _SystemLanguage($Lang) scarta il valore
        # restituito, quindi $Lang resta vuota e questi due messaggi sono
        # sempre in inglese.
        self._SystemLanguage(self.Lang)
        if ieq(self.Lang, 'it'):
            self.NoIni = ('Il file di configurazione "' + self.ScriptIni + '" non esiste.\r\n\r\n'
                          'Ne verr\u00e0 creato uno con le opzioni predefinite.')
            self.PleaseCheck = 'Si prega di controllare le impostazioni prima di proseguire.'
        else:
            self.NoIni = ('The configuration file "' + self.ScriptIni + '" does not exist.\r\n\r\n'
                          'One with the default options will be created.')
            self.PleaseCheck = 'Please check the settings before continue.'

        if not FileExists(self.ScriptIni):
            MsgBox(48, self.ScriptName, self.NoIni)
            MsgBox(48, self.ScriptName, self.PleaseCheck)
            DirCreate(self.ScriptIniDir)
            if not FileExists(self.ScriptIni):
                try:
                    with open(self.ScriptIni, 'wb') as f:
                        f.write(DEFAULT_INI)
                except OSError:
                    pass
            FileChangeDir(self.ScriptIniDir)
            RunWait(EnvGet('COMSPEC') + ' /c "' + self.ScriptIni + '"', '', SW_HIDE)
            self.Exit(1)

        self._DebugWrite('================ ' + self.ScriptName + ' === application started ================')

        # Script Setup
        self.AppName = self._IniReadPlus(self.ScriptIni, 'Setup', 'AppName', 'MyApp')
        self.AppVer = self._IniReadPlus(self.ScriptIni, 'Setup', 'AppVer', '')
        self.Profile = self._IniReadPlus(self.ScriptIni, 'Setup', 'Profile', 'Default')

        # Global Preferences
        self._DebugWrite('Setting Global Preferences')
        self.GlobalConfig = self.global_config()
        G, S = self.GlobalConfig, self.ScriptIni
        self.UserName = self._IniReadPlus(G, 'Setup', 'UserName', 'User')
        self.Lang = self._IniReadPlus(G, 'Setup', 'Lang', self.Lang)
        tmp = TempDir()
        self.Root = self._IniReadPlus(G, 'FileSystem', 'Root', self.py_script_dir)
        self.Temp = self._IniReadPlus(G, 'FileSystem', 'Temp', tmp + '\\' + self.ScriptName)
        self.Cache = self._IniReadPlus(G, 'FileSystem', 'Cache', tmp + '\\' + self.ScriptName + '\\Cache')
        self.Home = self._IniReadPlus(G, 'FileSystem', 'Home', '.\\' + self.UserName)
        self.Bin = self._IniReadPlus(G, 'FileSystem', 'Bin', '.\\Bin')
        self.Lib = self._IniReadPlus(G, 'FileSystem', 'Lib', '.\\Lib')
        self.Doc = self._IniReadPlus(G, 'FileSystem', 'Doc', '.\\Documents')
        self.Backup = self._IniReadPlus(G, 'FileSystem', 'Backup', '.\\Backups')
        self.Download = self._IniReadPlus(G, 'FileSystem', 'Download', '.\\Downloads')
        self.PackShowSplash = self._IniReadPlus(G, 'Options', 'ShowSplash', '')
        self.PackShowTrayTip = self._IniReadPlus(G, 'Options', 'ShowTrayTip', '')

        # User Preferences
        self._DebugWrite('Setting User Preferences')
        if FileExists(S):
            self.UserName = self._IniReadPlus(S, 'Setup', 'UserName', self.UserName)
            self.Lang = self._IniReadPlus(S, 'Setup', 'Lang', self.Lang)
            self.Root = self._IniReadPlus(S, 'FileSystem', 'Root', self.Root)
            self.Temp = self._IniReadPlus(S, 'FileSystem', 'Temp', self.Temp)
            self.Cache = self._IniReadPlus(S, 'FileSystem', 'Cache', self.Cache)
            self.Home = self._IniReadPlus(S, 'FileSystem', 'Home', self.Home)
            self.Bin = self._IniReadPlus(S, 'FileSystem', 'Bin', self.Bin)
            self.Lib = self._IniReadPlus(S, 'FileSystem', 'Lib', self.Lib)
            self.Doc = self._IniReadPlus(S, 'FileSystem', 'Doc', self.Doc)
            self.Backup = self._IniReadPlus(S, 'FileSystem', 'Backup', self.Backup)
            self.Download = self._IniReadPlus(S, 'FileSystem', 'Download', self.Download)

        # Path
        self.Root = self._FullPath(self.Root, self.py_script_dir)
        for name in ('Temp', 'Cache', 'Home', 'Bin', 'Lib', 'Doc', 'Backup', 'Download'):
            setattr(self, name, self._FullPath(getattr(self, name), self.Root))
        self.PreRoot = self._FullPath('..', self.Root)
        self.Drive = StringLeft(self.Root, 2)

        def lastname(p):
            return re.sub(r'^.*?\\([^\\]+)\\?$', r'\1', p, flags=re.S)
        for name in ('Root', 'Temp', 'Home', 'Bin', 'Lib', 'Doc', 'Backup', 'Download'):
            setattr(self, name + 'Name', lastname(getattr(self, name)))

        self.TempLog = self.Temp + '\\' + self.ScriptName + '.log'

        # Options
        self.DeleteTemp, self.FixAppData, self.MultipleIstances = 'true', 'false', 'true'
        self.RunWait, self.WriteLog, self.HideShellWindow = 'true', 'false', 'false'
        self.FirstRun, self.ShowSplash, self.ShowTrayTip = 'false', 'false', 'false'
        opts = self.IniReadSection(S, 'Options')
        if opts is not None:
            self._DebugWrite('[Options] : about to execute')
            names = {'deletetemp': 'DeleteTemp', 'fixappdata': 'FixAppData',
                     'multipleistances': 'MultipleIstances', 'runwait': 'RunWait',
                     'showsplash': 'ShowSplash', 'writelog': 'WriteLog',
                     'hideshellwindow': 'HideShellWindow', 'firstrun': 'FirstRun',
                     'showtraytip': 'ShowTrayTip'}
            for key, val in opts[1:]:
                self._DebugWrite('--> ' + key + '=' + val)
                if ieq(val, 'true') or ieq(val, 'false'):
                    attr = names.get(alower(key))
                    if attr:
                        setattr(self, attr, val)
            self._DebugWrite('[Options] : executed')

        if ieq(self.Debug, 'true') and ieq(self.WriteLog, 'false'):
            self.WriteLog = 'true'

        # Merge Global and User Preferences
        if ieq(self.ShowSplash, 'true') and ieq(self.PackShowSplash, 'false'):
            self.ShowSplash = 'false'
        if ieq(self.ShowTrayTip, 'true') and ieq(self.PackShowTrayTip, 'false'):
            self.ShowTrayTip = 'false'

        # First Run Operations
        if ieq(self.FirstRun, 'true'):
            if self._FirstRun() != 0:
                it = ieq(self.Lang, 'it')
                detail = self._FirstRunErrorText(it)
                self._DebugWrite('[FirstRunOperations] : error ' + detail.replace('\r\n', ' '))
                detail = ('\r\n\r\n' + detail + '\r\n') if detail else '\r\n'
                if it:
                    msg = '"' + self.py_script_name + '"\r\nErrore durante la prima esecuzione' + detail + 'Si prega di riprovare'
                else:
                    msg = '"' + self.py_script_name + '"\r\nError during first run operations' + detail + 'Please retry'
                MsgBox(48, self.ScriptName, msg)
                self.Exit(3)

        # FileToRun
        self.sJBak = self.Lib + '\\Java\\old_java'
        self.Java = self._JavaCheck(self.AppName, S, self.Lib, self.Root)
        self.WorkingDir = self._FullPath(self.IniRead(S, 'FileToRun', 'WorkingDir', ''), self.Root)
        self.PathToExe = self._FullPath(self.IniRead(S, 'FileToRun', 'PathToExe', ''), self.Root)

        if not StringInStr(self.PathToExe, '\\'):
            for d in (self.WorkingDir, self.py_script_dir, _sysdir(k32.GetWindowsDirectoryW),
                      _sysdir(k32.GetSystemDirectoryW)):
                if FileExists(d + '\\' + self.PathToExe):
                    self.PathToExe = d + '\\' + self.PathToExe
                    break

        self.ExeDir = self._FileInfo(self.PathToExe, 0)
        self.ExeName = self._FileInfo(self.PathToExe, 1)
        self.VirtualMachine = ieq(self.ExeName, 'javaw.exe')

        # Status
        self.IsClosing = self.IniRead(self.TempLog, 'Status', 'IsClosing', '')
        self.IsRunning = self.IniRead(self.TempLog, 'Status', 'IsRunning', '')
        if ProcessExists(self.ExeName) == 0:
            self.IsRunning = 'false'

        if ieq(self.Lang, 'it'):
            self.CheckIni = 'Si prega di controllare le opzioni in "' + S + '".'
            self.FileNotFound = 'ERRORE! "' + self.PathToExe + '" non trovato!'
            self.AlreadyRunning = '"' + self.AppName + '" \u00e8 gi\u00e0 in esecuzione.'
            self.StillClosing = '"' + self.AppName + '" \u00e8 ancora in chiusura.'
        else:
            self.CheckIni = 'Please check options in "' + S + '".'
            self.FileNotFound = 'ERROR! "' + self.PathToExe + '" not found!'
            self.AlreadyRunning = '"' + self.AppName + '" is already running.'
            self.StillClosing = '"' + self.AppName + '" is still closing.'

        if not FileExists(self.PathToExe) and not self.VirtualMachine:
            self._DebugWrite('>>>>>> Stopped - File To Run Error=' + self.PathToExe)
            MsgBox(48, self.ScriptName, self.FileNotFound)
            MsgBox(48, self.ScriptName, self.CheckIni)
            RunWait(EnvGet('COMSPEC') + ' /c "' + S + '"', '', SW_HIDE)
            self.Exit(2)

        if ieq(self.IsClosing, 'true') and self._ProcessExistsOther():
            self._DebugWrite('>>>>>>  Stopped - Previous istance still Closing')
            MsgBox(48, self.ScriptName, self.StillClosing)
            self.Exit(3)

        if self.VirtualMachine:
            if self.Cmd1 == 2:
                self.MultipleIstances = 'false'
            if ieq(self.IsRunning, 'true') and ieq(self.MultipleIstances, 'false'):
                self._DebugWrite('===== ' + self.ScriptName + ' === secondary running stopped - MultipleIstances not allowed (Virtual Machine) =====')
                MsgBox(48, self.ScriptName, self.AlreadyRunning)
                self.Exit(4)
        elif ieq(self.MultipleIstances, 'false'):
            self.WinGetProcess = self.IniRead(S, 'FileToRun', 'WinGetProcess', '')
            if self.WinGetProcess == '':
                if ProcessExists(self.ExeName):
                    self._DebugWrite('===== ' + self.ScriptName + ' === secondary running stopped - MultipleIstances not allowed =====')
                    MsgBox(48, self.ScriptName, self.AlreadyRunning)
                    self.Exit(4)
            elif WinGetProcess(self.WinGetProcess) != -1:
                self._DebugWrite('=====  ' + self.ScriptName + ' === secondary running stopped - MultipleIstances not allowed (WinGetProcess) =====')
                MsgBox(48, self.ScriptName, self.AlreadyRunning)
                self.Exit(4)

        # Working files
        DirCreate(self.Root)
        DirCreate(self.Temp)
        self._DebugWrite('Installing default files')
        xdef = self.Temp + '\\x-default'
        if not FileExists(xdef):  # FileInstall senza sovrascrittura
            try:
                with open(xdef, 'wb') as f:
                    f.write(bundled_custom_file('x-default') or b'')
            except OSError:
                pass

        # Log
        self.Log = self.py_script_dir + '\\' + self.ScriptName + '.log'
        if ieq(self.WriteLog, 'true'):
            L = self.Log
            for sect, key, val in (
                    ('Setup', 'AppName', self.AppName), ('Setup', 'AppVer', self.AppVer),
                    ('Setup', 'UserName', self.UserName), ('Setup', 'Profile', self.Profile),
                    ('Setup', 'ScriptName', self.ScriptName), ('Setup', 'Lang', self.Lang),
                    ('FileSystem', 'Root', self.Root), ('FileSystem', 'Temp', self.Temp),
                    ('FileSystem', 'Cache', self.Cache), ('FileSystem', 'Home', self.Home),
                    ('FileSystem', 'Bin', self.Bin), ('FileSystem', 'Lib', self.Lib),
                    ('FileSystem', 'Doc', self.Doc), ('FileSystem', 'Backup', self.Backup),
                    ('FileSystem', 'Download', self.Download),
                    ('FileToRun', 'WorkingDir', self.WorkingDir), ('FileToRun', 'PathToExe', self.PathToExe),
                    ('FileToRun', 'ExeDir', self.ExeDir), ('FileToRun', 'ExeName', self.ExeName),
                    ('Environment', 'DRIVE', self.Drive), ('Environment', 'TEMP', self.Temp),
                    ('Environment', 'LANG', self.Lang), ('Local', 'AppData', self.LocalAppData),
                    ('Local', 'Settings', self.LocalSettings), ('Appl', 'Java', self.Java)):
                IniWrite(L, sect, key, val)
            jw = str(self.Java) + '\\bin\\javaw.exe'
            IniWrite(L, 'Appl', 'JavaVer', FileGetVersion(jw) if FileExists(jw) else '')

        # SplashScreen
        self.Image = self._FullPath(self._IniReadPlus(S, 'SplashScreen', 'Image', ''), self.Root)
        self.Title_SS = self._IniReadPlus(S, 'SplashScreen', 'Title', '')
        # FEDELTA': la chiave originale e' 'TimeOut ' (con lo spazio finale).
        self.TimeOut_SS = self._IniReadPlus(S, 'SplashScreen', 'TimeOut ', '')
        if not StringIsDigit(self.TimeOut_SS):
            self.TimeOut_SS = '1500'

        # TrayTip
        self.Title_TT = self._IniReadPlus(S, 'TrayTip', 'Title', self.ScriptName)
        self.TimeOut_TT = self._IniReadPlus(S, 'TrayTip', 'TimeOut ', '')
        if not StringIsDigit(self.TimeOut_TT):
            self.TimeOut_TT = '5000'

        # Environment
        env = self.IniReadSection(S, 'Environment')
        if env is not None:
            self._DebugWrite('[Environment] : about to execute')
            for key, val in env[1:]:
                self._DebugWrite('--> ' + key + '=' + val)
                if ieq(key, 'USERPROFILE'):
                    self.UserProfile = self._FullPath(val, self.Root)
                    EnvSet('USERPROFILE', self.UserProfile)
                    if ieq(self.WriteLog, 'true'):
                        IniWrite(self.Log, 'Environment', 'USERPROFILE', self.UserProfile)
                    if ieq(self.FixAppData, 'true'):
                        self.AppData = self._DirName(self.macro('AppDataDir'))
                        self._FixUserProfile(self.UserProfile, self.AppData, 'AppData')
                        EnvSet('APPDATA', self.UserProfile + '\\' + self.AppData)
                        if ieq(self.WriteLog, 'true'):
                            IniWrite(self.Log, 'Environment', 'APPDATA', self.AppData)
                        self.Desktop = self._DirName(self.macro('DesktopDir'))
                        self._FixUserProfile(self.UserProfile, self.Desktop, 'Desktop')
                        DirCreate(self.UserProfile + '\\' + self.Desktop)
                        self.Documents = self._DirName(self.macro('MyDocumentsDir'))
                        self._FixUserProfile(self.UserProfile, self.Documents, 'Documents')
                        DirCreate(self.UserProfile + '\\' + self.Documents)
                        self.Favorites = self._DirName(self.macro('FavoritesDir'))
                        self._FixUserProfile(self.UserProfile, self.Favorites, 'Favorites')
                elif ieq(key, 'PATH'):
                    self._SetPath(val, self.WriteLog, self.Log)
                else:
                    self._SetEnv(key, val, self.WriteLog, self.Log)
            self._DebugWrite('[Environment] : executed')

        # Functions
        funcs = self.IniReadSection(S, 'Functions')
        if funcs is not None:
            self._DebugWrite('[Functions] : about to execute')
            for key, val in funcs[1:]:
                self._DebugWrite('--> ' + key + '=' + val)
                if val == '':
                    continue
                k = alower(key)
                f = {'dircopy': self._DirCopy, 'dircreate': self._DirCreate, 'dirmove': self._DirMove,
                     'dirremove': self._DirRemove, 'filecopy': self._FileCopy,
                     'filecreate': self._FileCreatePlus, 'filedelete': self._FileDelete,
                     'filemove': self._FileMove, 'addfonts': self._AddFonts}.get(k)
                if f:
                    f(val)
            self._DebugWrite('[Functions] : executed')

        # Sections
        self._DebugWrite('[Sections] : about to execute')
        sections = IniReadSectionNames(S)
        for i in range(1, A(sections, 0) + 1):
            secname = self.X(sections[i])
            _file, err = StringSplit(secname, '=')
            if err:
                continue
            self._DebugWrite('--> ' + _file[1] + '=' + _file[2])
            raw = IniReadSection(S, sections[i])  # Opt Expand* = 0 durante la lettura
            kind = alower(_file[1])
            if kind == 'stringreplace':
                for FileToRewrite in self._ExpandMultiPath(_file[2], True)[1:]:
                    overwrite = False
                    for k_, v_ in rows(raw):
                        k_, v_ = self.X(k_), self.X(v_)
                        _delimiters, _ = StringSplit(k_, '|')
                        if _delimiters[0] == 3 and ieq(_delimiters[3], 'o'):
                            overwrite = True
                        self._StringReplace(FileToRewrite, A(_delimiters, 1), A(_delimiters, 2),
                                            self._FullPathPlus(v_), overwrite)
            elif kind == 'stringregexpreplace':
                files = self._ExpandMultiPath(_file[2], True)
                if files[0] > 0:
                    self.py_expand = False
                    try:
                        for FileToRewrite in files[1:]:
                            for k_, v_ in rows(raw):
                                self._StringRegExpReplace(FileToRewrite, v_, k_)
                    finally:
                        self.py_expand = True
            elif kind == 'writetofile':
                FileToWrite = self._FullPath(_file[2], self.Root)
                for k_, v_ in rows(raw):
                    self._WriteToFile(FileToWrite, self.X(k_), self.X(v_))
            elif kind == 'writetoini':
                IniFile = self._FullPath(_file[2], self.Root)
                for k_, v_ in rows(raw):
                    _stw, _ = StringSplit(self.X(k_), '|')
                    IniWrite(IniFile, A(_stw, 1), A(_stw, 2), self._FullPathPlus(self.X(v_)))
            elif kind == 'writetopref':
                PrefsFile = self._FullPath(_file[2], self.Root)
                Format = self.X(A(raw, 1, 1))
                _begin, _ = StringSplit(Format, '[PREF]', 1)
                _mid, _ = StringSplit(A(_begin, 2), '[VALUE]', 1)
                _end, _ = StringSplit(Format, '[VALUE]', 1)
                Begin, Mid = _begin[1], _mid[1]
                End = _end[2] if _end[0] == 2 else ''
                for k_, v_ in raw[2:]:
                    self._WriteToPref(PrefsFile, Begin, Mid, End, self.X(k_), self._FullPathPlus(self.X(v_)))
            elif kind == 'writetoreg':
                RegFile = self._FullPath(_file[2], self.Root)
                MainKey = self.X(A(raw, 1, 1))
                self._WriteToReg(RegFile, MainKey, '', '', '')
                for k_, v_ in raw[2:]:
                    _stw, _ = StringSplit(self.X(k_), '|')
                    if _stw[0] == 1:
                        self._WriteToReg(RegFile, MainKey, '', _stw[1], self.X(v_))
                    elif _stw[0] == 2:
                        self._WriteToReg(RegFile, MainKey, _stw[1], _stw[2], self.X(v_))
        self._DebugWrite('[Sections] : executed')

        # RunBefore
        rb = self.IniReadSection(S, 'RunBefore')
        if rb is not None:
            self._DebugWrite('[RunBefore] : about to execute')
            for idx, (key, val) in enumerate(rb[1:], 1):
                self._DebugWrite('--> ' + key + '=' + val)
                if val == '':
                    continue
                if ieq(key, 'FixDriveLetter'):
                    self._FixDriveLetter(val, self.Root)
                elif ieq(key, 'Regedit'):
                    if not ieq(self.IsRunning, 'true'):
                        self._RegFileInstall(val, self.Temp + '\\Regedit\\backup' + str(idx))
                elif ieq(key, 'RunFile'):
                    self._RunWait(val, self.Root)
            self._DebugWrite('[RunBefore] : executed')

        # Parameters
        self.Parameters = self.IniRead(S, 'FileToRun', 'Parameters', '')
        if self.Parameters != '':
            if StringLeft(self.Parameters, 1) in ('-', '/'):
                self.Parameters = ' ' + self.Parameters
            else:
                self.Parameters = ' "' + self.Parameters + '"'

        # CommandLine
        self.Cmd = ''
        if cmd[0] >= self.Cmd1:
            for i in range(self.Cmd1, cmd[0] + 1):
                arg = self.X(cmd[i])
                if StringLeft(arg, 1) in ('-', '/'):
                    self.Cmd += ' ' + arg
                else:
                    self.Cmd += ' "' + arg + '"'

        # ChangeDir
        self.StringToExe = '"' + self.PathToExe + '"' + self.Parameters + self.Cmd
        if self.WorkingDir != '' and FileExists(self.WorkingDir):
            FileChangeDir(self.WorkingDir)
        else:
            FileChangeDir(self.ExeDir)

        if ieq(self.WriteLog, 'true'):
            IniWrite(self.Log, 'FileToRun', 'StringToExe', self.StringToExe)
        IniWrite(self.TempLog, 'Status', 'IsRunning', 'true')

        if ieq(self.ShowTrayTip, 'true') and not ieq(self.IsRunning, 'true'):
            self._DebugWrite('[TrayTip] : executing')
            self.TrayTipOn = self._TrayTipOn(self.Title_TT, self.TimeOut_TT)

        if ieq(self.ShowSplash, 'true') and not ieq(self.IsRunning, 'true'):
            self._DebugWrite('[SplashScreen] : executing')
            self._SplashScreen(self.Title_SS, self.Image, self.TimeOut_SS, self.Temp, self.Root)

        # RunWait false
        if not ieq(self.RunWait, 'true'):
            self._Run(self.StringToExe, self.RunWait, self.HideShellWindow)
            IniWrite(self.TempLog, 'Status', 'IsRunning', 'false')
            IniWrite(self.TempLog, 'Status', 'IsClosing', 'false')
            if ieq(self.DeleteTemp, 'true'):
                DirRemove(self.Temp, 1)
            self._DebugWrite('===== ' + self.ScriptName + ' === exit RunWait false =====')
            self._DebugWrite('================ ' + self.ScriptName + ' === application ended ================')
            self.Exit(0)

        start_session_watcher(self)

        if self.VirtualMachine:
            self._Run(self.StringToExe, self.RunWait, self.HideShellWindow)
            if not ieq(self.MultipleIstances, 'false'):
                if self._ProcessExistsOther():
                    self._DebugWrite('===== ' + self.ScriptName + ' === secondary running exit (Virtual Machine) =====')
                    self.Exit(0)
                self._DebugWrite('===== ' + self.ScriptName + ' === primary running exit (Virtual Machine) =====')
        elif not ieq(self.IsRunning, 'true'):
            self._Run(self.StringToExe, self.RunWait, self.HideShellWindow)
            self._DebugWrite('===== ' + self.ScriptName + ' === primary running waiting for multiple program closing =====')
            while ProcessExists(self.ExeName) != 0:
                Sleep(250)
            self._DebugWrite('===== ' + self.ScriptName + ' === primary running exit =====')
        else:
            self.RunWait = 'false'
            self._Run(self.StringToExe, self.RunWait, self.HideShellWindow)
            self._DebugWrite('===== ' + self.ScriptName + ' === secondary running exit =====')
            self.Exit(0)

        # RunAfter
        self._DebugWrite('===== closing application =====')
        IniWrite(self.TempLog, 'Status', 'IsClosing', 'true')
        self._XClose()
        return 0

    def _XClose(self):
        SplashOff()
        self._TrayTipOff()
        S = self.ScriptIni
        ra = self.IniReadSection(S, 'RunAfter')
        if ra is not None:
            self._DebugWrite('[RunAfter] : about to execute ')
            for key, val in ra[1:]:
                self._DebugWrite('--> ' + key + '=' + val)
                if val == '':
                    continue
                k = alower(key)
                if k == 'runfile':
                    self._RunWait(val, self.Root)
                else:
                    f = {'dircopy': self._DirCopy, 'dirmove': self._DirMove, 'dirremove': self._DirRemove,
                         'filecopy': self._FileCopy, 'filedelete': self._FileDelete,
                         'filemove': self._FileMove}.get(k)
                    if f:
                        f(val)
            self._DebugWrite('[RunAfter] : executed')
        rk = self.IniReadSection(S, 'RunBefore')
        if rk is not None:
            for idx, (key, val) in enumerate(rk[1:], 1):
                if ieq(key, 'Regedit'):
                    self._DebugWrite('executing: restore RegEdit=' + val)
                    self._RegFileRestore(val, self.Temp + '\\Regedit\\backup' + str(idx))
        rf = self.IniReadSection(S, 'Functions')
        if rf is not None:
            for key, val in rf[1:]:
                if ieq(key, 'AddFonts'):
                    self._DebugWrite('executing: remove AddFonts=' + val)
                    self._RemoveFonts(val)
        IniWrite(self.TempLog, 'Status', 'IsRunning', 'false')
        IniWrite(self.TempLog, 'Status', 'IsClosing', 'false')
        if ieq(self.DeleteTemp, 'true'):
            DirRemove(self.Temp, 1)
        self._DebugWrite('================ ' + self.ScriptName + ' === application ended ================')

    def on_exit_function(self):
        """OnAutoItExit con @exitMethod = 1 (funzione Exit)."""
        if self.TempLog and FileExists(self.TempLog):
            IniWrite(self.TempLog, 'Status', 'IsClosing', 'false')

    def on_session_end(self):
        """OnAutoItExit con @exitMethod 2..4 (logoff/arresto di Windows)."""
        while ProcessExists(self.ExeName) != 0:
            ProcessClose(self.ExeName)
        self._XClose()


# --- Arresto/logoff di Windows (OnAutoItExit con @exitMethod 2..4) ---------------

WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM)


class WNDCLASSW(ctypes.Structure):
    _fields_ = [('style', wt.UINT), ('lpfnWndProc', WNDPROC), ('cbClsExtra', ctypes.c_int),
                ('cbWndExtra', ctypes.c_int), ('hInstance', wt.HINSTANCE), ('hIcon', wt.HICON),
                ('hCursor', wt.HANDLE), ('hbrBackground', wt.HBRUSH), ('lpszMenuName', wt.LPCWSTR),
                ('lpszClassName', wt.LPCWSTR)]


u32.DefWindowProcW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]
u32.DefWindowProcW.restype = LRESULT
u32.RegisterClassW.argtypes = [ctypes.POINTER(WNDCLASSW)]
u32.GetMessageW.argtypes = [ctypes.POINTER(MSG), wt.HWND, wt.UINT, wt.UINT]

_session_refs = []


def start_session_watcher(launcher: Launcher):
    done = threading.Event()

    def proc(hwnd, msg, wparam, lparam):
        if msg == 0x0011:  # WM_QUERYENDSESSION
            return 1
        if msg == 0x0016 and wparam:  # WM_ENDSESSION
            if not done.is_set():
                done.set()
                try:
                    launcher.on_session_end()
                finally:
                    os._exit(0)
            return 0
        return u32.DefWindowProcW(hwnd, msg, wparam, lparam)

    def thread():
        cb = WNDPROC(proc)
        _session_refs.append(cb)
        wc = WNDCLASSW()
        wc.lpfnWndProc = cb
        wc.hInstance = k32.GetModuleHandleW(None)
        wc.lpszClassName = 'pyLauncherSessionWatcher'
        u32.RegisterClassW(ctypes.byref(wc))
        hwnd = u32.CreateWindowExW(0, wc.lpszClassName, 'py-Launch', 0, 0, 0, 0, 0, None, None,
                                   wc.hInstance, None)
        if not hwnd:
            return
        msg = MSG()
        while u32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            u32.TranslateMessage(ctypes.byref(msg))
            u32.DispatchMessageW(ctypes.byref(msg))

    threading.Thread(target=thread, daemon=True).start()


# ==============================================================================
#  Regex: da PCRE/AutoIt a Python
# ==============================================================================

def pcre_to_python(pattern: str) -> str:
    """Converte le poche differenze di sintassi PCRE -> re di Python."""
    p = pattern
    p = re.sub(r'\(\?<([A-Za-z_]\w*)>', r'(?P<\1>', p)       # (?<nome>...)
    p = re.sub(r'\\k<([A-Za-z_]\w*)>', r'(?P=\1)', p)         # \k<nome>
    p = p.replace('\\Q', '').replace('\\E', '') if '\\Q' in p else p
    return p


def autoit_repl_to_python(repl: str):
    """Sostituzione AutoIt: \\0..\\9, $0..$9, ${0}..${9}; \\\\ e \\$ letterali."""
    def fn(m):
        out, i, n = [], 0, len(repl)
        while i < n:
            c = repl[i]
            if c == '\\' and i + 1 < n:
                d = repl[i + 1]
                if d.isdigit():
                    out.append(m.group(int(d)) or '')
                    i += 2
                    continue
                if d in '\\$':
                    out.append(d)
                    i += 2
                    continue
            if c == '$' and i + 1 < n:
                d = repl[i + 1]
                if d.isdigit():
                    out.append(m.group(int(d)) or '')
                    i += 2
                    continue
                mm = re.match(r'\{(\d)\}', repl[i + 1:])
                if mm:
                    out.append(m.group(int(mm.group(1))) or '')
                    i += 1 + mm.end()
                    continue
            out.append(c)
            i += 1
        return ''.join(out)
    return fn


# ==============================================================================
#  Avvio
# ==============================================================================

def _clean_pyinstaller_env():
    """Le variabili interne di PyInstaller non devono arrivare ai programmi
    lanciati (che potrebbero essere a loro volta eseguibili PyInstaller)."""
    for k in list(os.environ):
        if k.startswith('_PYI_') or k in ('_MEIPASS2', '_PYI_SPLASH_IPC'):
            os.environ.pop(k, None)


def script_full_path() -> str:
    if getattr(sys, 'frozen', False):
        return sys.executable
    return os.path.abspath(sys.argv[0] if sys.argv and sys.argv[0] else __file__)


def main() -> int:
    _clean_pyinstaller_env()
    launcher = Launcher(script_full_path(), get_cmdline())
    try:
        return launcher.main() or 0
    except _Exit as e:
        launcher.on_exit_function()
        return int(e.code)
    except AutoItFatal as e:
        SplashOff()
        MsgBox(16, 'AutoIt Error', 'Line -1:\r\n\r\nError: ' + str(e))
        return 1


if __name__ == '__main__':
    sys.exit(main())
