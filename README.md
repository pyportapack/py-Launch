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
Il launcher di py-PortaPack, nato come clone Python di X-Launcher 1.5.4 (*The Universal
Launcher!*). · [English version](README.en.md)

> **Nuovo nome**: fino alla 1.2.2 il progetto si chiamava py-Launcher. Dalla
> 1.3 l'exe è `py-Launch.exe`; i file `py-Launcher.cfg` e le opzioni
> `--py-launcher-config=` delle installazioni esistenti vengono ancora letti.

> **Progetto "bytecoded"**: l'eseguibile distribuito contiene **solo bytecode
> Python** (`.pyc`), non il sorgente. `build.bat` compila `pylaunch.py` con
> PyInstaller in un unico `.exe` monolitico, che include l'interprete Python e
> il bytecode del programma.

**Download:** py-Launch dalle
[release di GitHub](https://github.com/pyportapack/py-Launch/releases).

## Cos'è

py-Launch è il launcher di py-PortaPack. Rende portatile un programma
Windows: prima dell'avvio prepara cartelle, file, variabili d'ambiente e
chiavi di registro, poi lancia il programma e alla chiusura ripulisce tutto.

È una riscrittura in Python di X-Launcher, il launcher del progetto
originale winPenPack. Deve **rispondere come
l'originale**:

- gli stessi file scritti (log, INI, `.reg`, file temporanei, `.dbg`);
- le stesse operazioni su file, cartelle e registro;
- le stesse variabili d'ambiente e la stessa riga di comando passata al
  programma;
- gli stessi codici di uscita e gli stessi testi dei messaggi.

Anche i difetti dell'originale che cambiano il comportamento osservabile sono
stati **mantenuti di proposito**. Nel sorgente sono marcati `FEDELTA'`.

## Utilizzo

1. Rinomina l'eseguibile con il nome del programma, per esempio
   `py-Firefox.exe` (va bene anche `X-Firefox.exe`).
2. Mettilo accanto al suo file INI.
3. Avvialo.

### Quale INI viene letto

| Ordine | Origine |
|---|---|
| 1 | variabile d'ambiente `PYCONFIG` |
| 2 | variabile d'ambiente `XCONFIG` (come l'originale) |
| 3 | `py-Nome.ini` accanto all'exe |
| 4 | `X-Nome.ini` accanto all'exe (compatibile con gli INI di X-Launcher esistenti) |
| 5 | se non esiste nessuno dei due, viene creato `<nome dell'exe>.ini` con le opzioni predefinite |

I punti 3 e 4 valgono quando l'exe si chiama `py-Nome.exe` oppure
`X-Nome.exe`. I prefissi non distinguono maiuscole e minuscole: `py-`, `Py-`
e `PY-` sono equivalenti.

Il primo argomento può indicare un INI diverso: `--py-launch-config=percorso.ini`
(oppure `--py-launcher-config=` o `--x-launcher-config=`). Senza `=`, crea l'INI predefinito
ed esce con codice 1, come l'originale.

La configurazione comune viene letta da `py-Launch.cfg`, e se manca da
`py-Launcher.cfg` (1.2.x) o da `X-Launcher.cfg`, nella cartella dell'exe.

### Sintassi dell'INI

È **identica** a X-Launcher 1.5.4. Le sezioni sono: `[Setup]`,
`[FileSystem]`, `[FileToRun]`, `[Options]`, `[SplashScreen]`, `[TrayTip]`,
`[Environment]`, `[Functions]`, `[FirstRunOperations]`, `[StringReplace=…]`,
`[StringRegExpReplace=…]`, `[WriteToFile=…]`, `[WriteToIni=…]`,
`[WriteToPref=…]`, `[WriteToReg=…]`, `[RunBefore]` e `[RunAfter]`.

Valgono le stesse variabili `$Bin$`, `$Home$`, `@ScriptDir@`, `%ENV%` e le
stesse opzioni di trasformazione `= ~ %20 \\ / "`. Per i dettagli vedi il
manuale originale *X-Launcher 1.4.2* (cartella `_tutorials` del pacchetto
originale) e il modello che si ottiene con `--py-Launch-config`.

### Codici di uscita

| Codice | Significato |
|---|---|
| 0 | esecuzione normale |
| 1 | INI mancante (creato) / `--…-config` senza `=` / errore fatale "AutoIt Error" |
| 2 | `PathToExe` non trovato |
| 3 | istanza precedente ancora in chiusura, o errore nelle `[FirstRunOperations]` |
| 4 | programma già in esecuzione con `MultipleIstances=false` |
| 10 | percorso `..\` che risale oltre la radice |

## Compatibilità

py-Launch funziona su **Windows 10 e Windows 11 a 64 bit**. L'exe è a 64 bit.

Non sono supportati:

- Windows 7, 8 e 8.1: Python 3.14 non funziona su queste versioni;
- Windows a 32 bit.

## E Java?

Java **non serve al launcher**, che è in Python. Serve ai **programmi Java
portatili** che py-Launch avvia (`PathToExe=$Java$\bin\javaw.exe`).
`_JavaCheck` sceglie il JRE più recente fra quello installato nel PC e quello
del pacchetto (`$Lib$\Java`) e lo rende disponibile come `$Java$`.

Il **download automatico di Java (JavaGet) è disattivato**. L'originale
scaricava il setup da un indirizzo del sito del progetto originale che non è più attivo, e
quel formato di setup (con `unpack200`) non esiste più. Quando Java manca
compare un avviso: il JRE va copiato a mano in `$Lib$\Java`. L'installazione
da un setup già presente in `$Lib$\Java\setup` è rimasta. I dettagli sono nel
commento di `_JavaGet()` in `pylaunch.py`.

## Compilazione

Requisiti: Windows 10 o 11 a 64 bit e Python 3.14 a 64 bit con il launcher
`py`, entrambi da python.org.

```bat
build.bat                      :: icona predefinita  icon\default.ico
build.bat pen                  :: icona alternativa  alternative-icons\pen.ico
build.bat pen py-Firefox       :: crea py-Firefox.exe con l'icona pen
build.bat "" py-Firefox        :: icona predefinita, exe py-Firefox.exe
```

Cosa fa il BAT:

1. controlla che Python 3.14 sia a 64 bit, altrimenti si ferma;
2. crea un ambiente virtuale `.venv-build`;
3. installa PyInstaller;
4. esegue i test e si ferma se falliscono;
5. crea `<nome>.exe` in `py-Launch\` della cartella del progetto.

Le build stanno fuori dal repository, nella cartella del progetto
`N:\py-PortaPack Project` (o in quella della variabile d'ambiente
`PYPORTAPACK_PROJECT`), divisa come su SourceForge: `py-Launch\` per gli exe e
lo zip di release, `py-Software\py-<Nome>\` per i pacchetti di
`build_custom.bat`. Se la cartella non c'è si usa `dist\` del repository.

### Icone

- `icon\default.ico` è l'icona predefinita, il colore assegnato a py-Launch:
  una copia di `alternative-icons\verde_O` (16, 24, 32, 48, 64, 128 e 256 px).
- `alternative-icons\` contiene **tutte** le icone, selezionabili da riga di
  comando con `build.bat NomeIcona`: la chiavetta azzurra originale con "py"
  inciso, ispirata a quella di X-Launcher/winPenPack (`azzurro_py-PortaPack`,
  l'icona di py-PortaPack), le icone winPenPack `pen` e `xdrive` e le sue
  varianti colore (`<colore>_<lettera>`, per esempio `build.bat verde_B`),
  ognuna con il suo `.svg` e il `.ico` da 16 a 256 px.
- Colori dei progetti: py-PortaPack `azzurro_py-PortaPack`, py-Launch
  `verde_O`, py-Software `arancio_B`, py-MultiPack `rosso_D`, download
  `blu_S`.
  Le varianti `<colore>_<lettera>_pieno` hanno invece lo sfondo pieno del
  colore, con angoli arrotondati, e la chiavetta in grigio sbiadito.
- Colori HTML (dalla 1.4): `giallo` `#FFFF00`, `magenta` `#FF00FF`, `ciano`
  `#00FFFF`, `oro` `#FFD700`, `argento` `#C0C0C0` e `bronzo` `#CD7F32`, ognuno
  con la variante `_pieno`.
- `tools\make_icons.py nome "#RRGGBB"` crea una nuova variante colore (normale e
  `_pieno`, `.svg` e `.ico`) da `verde_O` con la stessa regola delle altre
  (serve Inkscape); `tools\make_icons.py --check` controlla le esistenti.

### Test

```bat
py -3 -m unittest discover -s tests -v
```

## py-IconExtract: estrattore di icone

`py-IconExtract.exe` estrae tutte le icone di un eseguibile Windows (`.exe`,
`.dll`…) in file `.ico` completi, con tutte le dimensioni. È anch'esso un
unico exe "bytecoded", incluso nello zip di release.

```bat
py-IconExtract.exe C:\Programmi\Zen\zen.exe
py-IconExtract.exe C:\Programmi\Zen\zen.exe -o D:\icone
```

Le icone vanno in `alternative-icons\<nome dell'eseguibile>\`, numerate
`1.ico`, `2.ico`… **`1.ico` è l'icona che Windows mostra per l'eseguibile.**
Senza `-o`, la cartella `alternative-icons` viene cercata accanto al
programma e nella cartella superiore (così funziona anche da `dist\`); se non
c'è viene creata accanto al programma. Rilanciando l'estrazione sullo stesso
eseguibile, i file numerati vengono sovrascritti e quelli in più rimossi.

Le icone estratte restano solo sul PC: `.gitignore` le esclude, mentre `pen.ico`
e `xdrive.ico` restano nel repository.

Codici di uscita: 0 icone estratte, 1 uso errato o file non trovato, 2 nessuna
icona nel file, 3 errore di lettura o scrittura.

Compilazione:

```bat
build_iconextract.bat          :: crea py-IconExtract.exe (in py-Launch\ del progetto)
```

## Launcher personalizzato per un programma

`build_custom.bat` crea il launcher di un singolo programma, come i launcher
winPenPack: icona, splash e INI del programma, proprietà dell'exe prese
dall'INI, zip con o senza il programma.

```bat
build_custom.bat C:\py-PortaPack-test\Bin\Zen\zen.exe
```

Come procurarsi i file del programma (zip o installer), completare il progetto
e quando si può includere il programma: vedi [CUSTOM_BUILD.md](CUSTOM_BUILD.md).
I pacchetti pronti si scaricano da
[SourceForge](https://sourceforge.net/projects/py-portapack/files/).

## Differenze volute rispetto all'originale

- Nomi INI, parametro, variabile d'ambiente e file `.cfg` esistono in doppio
  (`py-` / `X-`), con priorità a `py-`.
- JavaGet: il download è disattivato (vedi sopra).
- I messaggi citano **py-PortaPack** al posto di winPenPack: il fumetto
  dell'area di notifica ("Software made portable with py-PortaPack
  Technology", con il link a https://pyportapack.github.io/) e il
  titolo "py-PortaPack Java Installer".
- La finestra di splash usa GDI+, quindi accetta anche PNG oltre a
  JPG/BMP/GIF. Le dimensioni vengono calcolate con lo stesso algoritmo
  dell'originale.
- **64 bit invece di 32.** X-Launcher era un programma a 32 bit; py-Launch
  è a 64 bit, quindi in tre casi vede il sistema in modo diverso:
  - **Java**: la ricerca nel registro trova i Java a 64 bit installati nel PC.
    L'originale trovava solo quelli a 32 bit.
  - **`[WriteToReg]` su `HKLM\Software`**: le chiavi vanno in
    `HKLM\Software`, non in `HKLM\Software\Wow6432Node`. Le chiavi in
    `HKCU`, le più usate, non cambiano.
  - **Cartelle di sistema**: `%ProgramFiles%` è `C:\Program Files`, non
    `C:\Program Files (x86)`, anche nell'ambiente passato al programma
    (`ProgramFiles`, `CommonProgramFiles`, `PROCESSOR_ARCHITECTURE`;
    verificato con Zen Browser). I programmi di `System32`, come `reg.exe`,
    sono quelli a 64 bit, non le copie a 32 bit di `SysWOW64`.
- Gestione di PyInstaller `--onefile`: ogni istanza è composta da due
  processi con lo stesso nome, e il controllo "istanze multiple" ne tiene conto.

## Comportamenti dell'originale mantenuti (`FEDELTA'`)

- I primi due messaggi "INI mancante" sono sempre in inglese:
  `_SystemLanguage($Lang)` scarta il proprio risultato.
- `TimeOut` di `[SplashScreen]` e `[TrayTip]` viene letto con la chiave
  `'TimeOut '` (con lo spazio finale).
- In `FileCopy=Path\file1;file2|Dest` il primo file della lista non viene
  copiato.
- In `[StringRegExpReplace]` il contatore di sostituzioni viene sempre
  ignorato.
- Le righe dei file riscritti da `StringReplace`, `WriteToPref`,
  `WriteToFile` e `FixDriveLetter` vengono "valutate" con l'espansione delle
  variabili attiva, come in AutoIt con `ExpandVarStrings=1`.
- Con `HideShellWindow=true` il programma viene lanciato con `cmd /c`, che
  rovina le righe di comando con più di due coppie di virgolette.
- Gli errori di indice negli array mostrano il messaggio "AutoIt Error" ed
  escono con codice 1.

## Sviluppi futuri

- Set di icone definitivo per py-Launch.

## Crediti e licenza

py-Launch è distribuito con la **GNU General Public License v2** (vedi
[LICENSE](LICENSE)), la stessa licenza di X-Launcher.

Tutto il merito del progetto originale va ai suoi autori: vedi
[CREDITS.md](CREDITS.md).

- **X-Launcher**: Gabriele Tittonel (tittoproject) e il winPenPack
  Development Team, http://x-launcher.sourceforge.net/
- **winPenPack**: Danilo Leggieri e il winPenPack Development Team,
  http://www.winpenpack.com

"winPenPack" e "X-Launcher" sono marchi dei rispettivi titolari. py-Launch
nasce come clone indipendente e non è affiliato al progetto winPenPack.
