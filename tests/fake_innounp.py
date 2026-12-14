# -*- coding: utf-8 -*-
"""innounp finto per test_build_app: con -d<cartella> crea {app} con le copie
numerate (,1 ,2) come innounp -a e lo script ricostruito install_script.iss."""
import os
import sys

SCRIPT = r'''[Components]
Name: "appARM64"; Types: "full compact"; Check: "CheckArch('arm64')"
Name: "appX64"; Types: "full compact"; Check: "CheckArch('x64')"
Name: "loc"; Types: "full"
Name: "loc\it"; Types: "full"
Name: "loc\de"; Types: "full"

[Files]
Source: "{tmp}\splash.bmp"; DestDir: "{tmp}"; Flags: dontcopy
Source: "{app}\bin\app,1.exe"; DestDir: "{app}\bin"; DestName: "app.exe"; Components: appARM64
Source: "{app}\bin\app,2.exe"; DestDir: "{app}\bin"; DestName: "app.exe"; Components: appX64
Source: "{app}\arm.dll"; DestDir: "{app}"; Components: appARM64
; Source: "{app}\commentato"; DestDir: "{app}"
Source: "{app}\share\it.mo"; DestDir: "{app}\share"; Components: loc\it
Source: "{app}\share\de.mo"; DestDir: "{app}\share"; Components: loc\de
'''

FILES = {
    r'{app}\bin\app,1.exe': 'arm',
    r'{app}\bin\app,2.exe': 'x64',
    r'{app}\arm.dll': 'a',
    r'{app}\share\it.mo': 'it',
    r'{app}\share\de.mo': 'de',
}

if __name__ == '__main__':
    out = [a[2:] for a in sys.argv[1:] if a.startswith('-d')][0]
    for name, data in FILES.items():
        path = os.path.join(out, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            f.write(data)
    with open(os.path.join(out, 'install_script.iss'), 'w', encoding='utf-8') as f:
        f.write(SCRIPT)
