# Launcher personalizzato per un programma

[English version](CUSTOM_BUILD.en.md)

`build_custom.bat` crea il launcher di un singolo programma, come facevano i
launcher winPenPack (per esempio `X-VideoLAN.exe`): lo stesso py-Launch,
compilato con **l'icona del programma**, il suo **splash** e il suo **INI**, e
con le proprietà dell'exe prese dall'INI (`ProductVersion` = `Ini Rev N`).

Il risultato è un pacchetto portatile con questa struttura:

```
py-VideoLAN.exe        launcher con l'icona del programma
py-VideoLAN.ini        INI del programma
Bin\VideoLAN\          il programma (solo se --with-bin, vedi sotto)
User\VideoLAN\         impostazioni dell'utente (vuota)
ReadMe\                release.txt, licenza del launcher, note del progetto
```

Requisiti: gli stessi di `build.bat` (Windows 10/11 a 64 bit, Python 3.14 a
64 bit). Si lancia da `Documents\GitHub\py-Launch`; i percorsi relativi
valgono rispetto alla cartella da cui lo lanci.

## 1. Preparare il programma in `Bin\<Nome>\`

Il launcher cerca il programma in `Bin\<AppName>\` accanto a sé. Prima di tutto
servono i file del programma in una cartella `…\Bin\<Nome>\`, per esempio
`C:\py-PortaPack-test\Bin\Zen\`. Il `<Nome>` diventa l'`AppName` e il nome del
launcher (`py-Zen.exe`).

### Caso A: il produttore distribuisce uno zip (esempio: Zen Browser)

1. Scarica la versione zip (o "portable") dal sito del produttore.
2. Estraila in `…\Bin\Zen\`. Controlla che `zen.exe` sia **direttamente** in
   `Bin\Zen\` e non in una sottocartella creata dallo zip (`Bin\Zen\zen\zen.exe`):
   in quel caso sposta il contenuto un livello più su.
3. Vai al punto 2.

### Caso B: c'è solo l'installer (esempio: Google Chrome)

Serve ricavare i file senza installare. In ordine di comodità:

1. **Aprire l'installer con [7-Zip](https://www.7-zip.org/)** (tasto destro →
   7-Zip → Apri archivio). Molti installer sono archivi autoestraenti (7z, NSIS,
   CAB). A volte dentro c'è un altro archivio da aprire a sua volta.
   - **Chrome**: usa l'installer *offline* (Chrome "standalone" o "per
     tutti gli utenti" dalla pagina enterprise di Google), non quello piccolo che
     scarica da internet. Aperto con 7-Zip contiene di solito un archivio
     `chrome.7z` con la cartella `Chrome-bin`: il contenuto di `Chrome-bin`
     (`chrome.exe` e la cartella con il numero di versione) va in
     `Bin\Chrome\Application\`, come la cartella `Application` di Chrome
     installato (il progetto `py-Chrome` di py-Software si aspetta
     `Bin\Chrome\Application\chrome.exe`).
2. **Installer Inno Setup**: [innoextract](https://constexpr.org/innoextract/)
   o innounp.
3. **Pacchetti MSI**: installazione amministrativa, che estrae soltanto i file:
   `msiexec /a programma.msi /qb TARGETDIR=C:\temp\programma`
   (oppure [lessmsi](https://lessmsi.activescott.com/)).
4. **Ultima risorsa** (come indicava wPP): installare il programma, copiare la
   sua cartella (di solito in `C:\Program Files`) in `Bin\<Nome>\` e poi
   disinstallarlo.

Poi vai al punto 2.

### Caso C: pacchetto di aggiornamento Mozilla `.mar` (esempio: Zen Browser)

I browser derivati da Firefox (Zen, Firefox, LibreWolf, …) pubblicano anche il
pacchetto di aggiornamento completo, per esempio `windows.mar` tra i file della
release di Zen su GitHub. Contiene tutti i file del programma, senza i residui
di installazione e aggiornamento che ci sono di solito in una cartella già
installata. 7-Zip non lo apre: usa `tools\extract_mar.py`, che lo estrae e
decomprime i file:

```bat
python tools\extract_mar.py windows.mar C:\py-PortaPack-test\Bin\Zen
```

`--list` elenca i file senza estrarli. Lo script non verifica la firma del
pacchetto: scaricalo solo dalla pagina ufficiale. Poi vai al punto 2.

### Caso D: programma scaricato al primo avvio (esempi: Firefox, Thunderbird, Lazarus)

Si può fare come i pacchetti Mozilla di winPenPack: il pacchetto non contiene
il programma ma `Lib\<Nome>\build_app.exe` con la sua ricetta
`Lib\<Nome>\build_app.ini`. Al primo avvio del launcher `build_app` scarica il
programma dal sito ufficiale, ne verifica la firma digitale o l'hash SHA-256,
ne estrae i file senza installare nulla e li mette in `Bin\<Nome>\`.

La ricetta è la sezione `[Download]` del `build.ini` del progetto (con
`Download=true` in `[Build]` e di solito `WithBin=false`); `build_custom.bat`
la copia nel pacchetto come `build_app.ini`. Esempio per Firefox:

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

e per Lazarus (con Free Pascal):

```ini
[Download]
Version=4.8
Fpc=3.2.2
Url=https://downloads.sourceforge.net/project/lazarus/Lazarus%20Windows%2064%20bits/Lazarus%20{Version}/lazarus-{Version}-fpc-{Fpc}-win64.exe
Signer=Stichting Programming Free Pascal & Lazarus Foundation
Extract=inno
Exe=lazarus.exe
```

Chiavi:

| Chiave | Significato |
|---|---|
| `Version` | versione da scaricare (obbligatoria); diventa anche `Soft.Version` dell'INI e compare nel nome dello zip |
| `Url` | indirizzo (obbligatorio); `{Chiave}` è sostituito con il valore di una chiave qualsiasi della sezione, anche inventata (`Lang`, `Fpc`, …) |
| `Signer` | firmatario Authenticode atteso dell'installer |
| `Sha256` | hash SHA-256 atteso del file scaricato (serve almeno uno tra `Signer` e `Sha256`) |
| `Extract` | `mozilla` (installer Mozilla, `/ExtractDir`, cartella `core`), `inno` (installer Inno Setup, con [innoextract](https://constexpr.org/innoextract/), cartella `app`), `zip` (se tutto sta in una cartella si prende quella), `7z` (archivio 7z, come `zip`, con 7-Zip), `innounp` (installer Inno Setup anche 7.x, con [innounp](https://github.com/jrathlev/InnoUnpacker-Windows-GUI): solo i file dei componenti scelti, con i nomi finali), `exe` (file singolo, copiato come `Exe`) |
| `Arch` | con `innounp`: `x64` (predefinita), `x86` o `arm64`; scarta i componenti del setup con `CheckArch` di un'altra architettura |
| `Components` | con `innounp`: componenti del setup da prendere, separati da spazi (per esempio `gimpx64 depsx64 pyx64 loc\it`); predefiniti quelli del tipo `full` per `Arch` |
| `SubDir` | cartella da prendere dentro i file estratti, al posto di quella predefinita |
| `Exe` | eseguibile del programma, relativo a `Bin\<Nome>\` (obbligatorio) |
| `DisableUpdates` | `true`: disattiva gli aggiornamenti automatici (Mozilla: `distribution\policies.json`) |

Per `Extract=inno`, `build_app` usa `innoextract.exe` se lo trova accanto a sé,
altrimenti scarica la release 1.9 da GitHub e ne controlla l'hash SHA-256: il
pacchetto non lo contiene. Per `Extract=7z` vale lo stesso con `7zr.exe` di
7-Zip 26.06 (oppure `--sevenzip <7zr.exe o 7z.exe>`) e per `Extract=innounp`
con `innounp.exe` 2.71.4, che legge gli installer fino a Inno Setup 7.1.1
(oppure `--innounp <innounp.exe>`). innounp estrae tutte le copie dei file, che
per x86, x64 e ARM64 hanno lo stesso nome, e ricostruisce lo script del setup:
`build_app` prende solo le copie dei componenti scelti e le rinomina come le
installerebbe il setup (per esempio GIMP 3.2, fatto con Inno Setup 7.1.1, che
innoextract 1.9 non legge).

Nell'INI del programma:

```ini
[FirstRunOperations]
RunFile=$Lib$\$AppName$\build_app.exe|--dest "$Bin$\$AppName$"

[Options]
FirstRun=true
```

Quello che è stato estratto è scritto in `Bin\<Nome>\py-PortaPack_build_app.txt`:
se coincide con la ricetta `build_app` non fa nulla, quindi più copie del
launcher (profili diversi) possono condividere `Bin\<Nome>\`. Per aggiornare
basta cambiare `Version` in `build_app.ini` e rimettere `FirstRun=true`.
`build_app.exe` viene compilato da `build_app.py` (sorgente in py-Launch).
Per preparare il progetto si può usare lo stesso strumento:

```bat
python build_app.py --recipe ..\py-Software\py-Firefox\build.ini --dest C:\py-PortaPack-test\Bin\Firefox
build_custom.bat C:\py-PortaPack-test\Bin\Firefox\firefox.exe
```

Fino alla 1.1.1 c'erano `build_mozilla` e `build_lazarus`, con le opzioni
`BuildMozilla`/`BuildLazarus` di `build.ini`: non sono più supportate e vanno
sostituite con `Download=true` e la ricetta. I pacchetti già pubblicati
continuano a funzionare con i loro exe, e `build_app` riconosce le cartelle
`Bin` già preparate da quegli strumenti.
Nota: un programma installato può scrivere impostazioni nel registro o in
`%AppData%`. Per renderlo davvero portatile l'INI dovrà spostarle (sezioni
`[Environment]`, `[Functions]`, `[WriteToReg]`, `[RunAfter]`): conviene
partire dall'INI winPenPack del programma, se esiste.

## 2. Creare il progetto e il launcher

```bat
build_custom.bat C:\py-PortaPack-test\Bin\Zen\zen.exe
```

Il BAT:

1. crea la cartella progetto `..\py-Software\py-Zen\` (se `py-Software` è
   accanto a `py-Launch`, altrimenti `launchers\py-Zen\`):
   ```
   py-Zen.ini              bozza: AppName, PathToExe, [Version] dai dati dell'exe
   graphics\x-icon.ico     icona principale dell'exe (estratta con py-IconExtract)
   build.ini               impostazioni di build (vedi punto 4), non distribuito
   ```
   La bozza parte dall'INI predefinito di X-Launcher, con le opzioni degli INI
   winPenPack dei programmi: `Java=false`, `Debug=false`,
   `HideShellWindow=false`, `MultipleIstances=false`, `ShowSplash=false`.
2. compila `py-Zen.exe` in `py-Software\py-Zen\` della cartella del progetto
   (`N:\py-PortaPack Project` o la variabile `PYPORTAPACK_PROJECT`; senza
   progetto `dist\custom`) e copia accanto `py-Zen.ini`;
3. crea nella stessa cartella i due zip, come wPP:
   - la distribuzione `py-Zen_<versione>_win64_rev1_launcher.zip`
     (`…_rev1.zip` se include il programma);
   - i sorgenti `py-Zen_launcher_<versione py-Launch>_rev1.source.zip`
     (vedi punto 5);
4. pulisce: nella cartella restano solo i due zip. Exe e INI del launcher e
   gli zip di versioni o revisioni precedenti di py-Zen vanno nel Cestino (se
   non c'è un nuovo zip dei sorgenti l'ultimo resta); la cartella di lavoro
   di PyInstaller viene cancellata. Per provare l'exe direttamente usa
   `--keep`.

Se il progetto esiste già non viene toccato: il BAT ricompila soltanto.

## 3. Completare il progetto e ricompilare

La bozza dell'INI funziona già, ma per rendere il programma portatile va
completata come un INI winPenPack: profilo e cache in `$Home$`, variabili
d'ambiente, file da sistemare, ecc. Poi:

- compila `[Version]` e `[Group]` (`Soft.Author`, `Web`, **`License`**);
- aumenta `Ini Revision` a ogni modifica pubblicata;
- facoltativi, nella cartella progetto:
  - `graphics\x-splash.jpg`: splash del programma (altrimenti quello standard);
  - `files\x-default`: file copiato nella cartella temporanea all'avvio;
  - `ReadMe\…`: note da aggiungere allo zip (per esempio `software_info_it.txt`).
  - `BinReadMe\…`: txt con le istruzioni proprie del programma (come
    scaricarlo e completare l'installazione), messi in `Bin\<Nome>\` dello
    zip senza programma al posto di `py-PortaPack_Bin_readme.txt`.

Per ricompilare basta indicare la cartella progetto:

```bat
build_custom.bat ..\py-Software\py-Zen\
```

## 4. Includere o no il programma (`Bin`)

Lo zip contiene **solo il launcher** per impostazione predefinita (nome che
finisce con `_launcher.zip`). In `Bin\<Nome>\` c'è solo il file fisso
`py-PortaPack_Bin_readme.txt`, che spiega di copiare lì il programma; il percorso
esatto dell'exe è in `ReadMe\release.txt`. Se il progetto ha una cartella `BinReadMe\`,
al suo posto ci sono i txt di quella cartella.

Con `--with-bin` lo zip include anche il programma, come i pacchetti
winPenPack:

```bat
build_custom.bat C:\py-PortaPack-test\Bin\VideoLAN\vlc.exe --with-bin
build_custom.bat ..\py-Software\py-VideoLAN\ --bin C:\py-PortaPack-test\Bin\VideoLAN
```

La scelta resta nel progetto, in `build.ini`:

```ini
[Build]
; lo zip include il programma
WithBin=true
; icona e splash liberi: inclusi anche nei sorgenti
FreeGraphics=true
```

Alla creazione del progetto `WithBin` vale `true` se hai usato `--with-bin`;
`FreeGraphics` parte da `false`. Partendo dall'exe la cartella del programma è
nota; partendo dal progetto va indicata con `--bin`. `--no-bin` crea uno zip
senza programma anche se `WithBin=true`.

`Platform` (`win64`, predefinito, o `win32`) è l'architettura del programma e
finisce nel nome dello zip, come nei pacchetti wPP: per un programma a 32 bit
scrivi `Platform=win32` e ottieni `py-<Nome>_<versione>_win32_rev<N>.zip`.

**Usa `--with-bin` solo se la licenza permette di ridistribuire il programma.**

| Programma | Licenza | `--with-bin` |
|---|---|---|
| VLC (VideoLAN) | GPL | sì (indica dove trovare il sorgente: `Web` nell'INI) |
| Zen Browser | MPL 2.0 | sì |
| Google Chrome | termini di servizio Google | **no**: solo launcher |
| software commerciale | licenza del produttore | **no**, salvo permesso scritto |

Se `[Group] License` è vuota, il BAT avvisa prima di includere il programma.
Anche per l'open source vanno rispettati gli obblighi della licenza (testo della
licenza, indicazione del sorgente).

## 5. Zip dei sorgenti

Accanto alla distribuzione il BAT crea
`py-<Nome>_launcher_<versione py-Launch>_rev<N>.source.zip`, come i
`*.source.zip` di wPP. Con quello e Python si ricompila il launcher:

```
py-<Nome>\      il progetto (INI, build.ini, files\, ReadMe\, graphics\)
py-Launch\    i sorgenti di py-Launch che servono (build_custom.bat, …)
ReadMe\         release.txt con le istruzioni
```

I sorgenti si ripubblicano solo quando cambiano la versione di py-Launch o
l'INI (e quindi `Ini Revision`): sono le due cose che compaiono nel nome. Se
cambia solo il programma incluso, usa `--no-source` e resta valido lo zip dei
sorgenti già pubblicato.

Il programma non c'è mai. Icona e splash ci sono solo con `FreeGraphics=true`:
il logo di un programma non libero (per esempio Chrome) di solito è un marchio
registrato e non va ridistribuito. Senza icona, `release.txt` spiega come
estrarla dal programma.

I due zip sono pronti da pubblicare così come sono: i pacchetti di py-PortaPack
vanno su [SourceForge](https://sourceforge.net/projects/py-portapack/files/), in
una cartella per programma (vedi sotto).

## Opzioni

| Opzione | Effetto |
|---|---|
| `--name NOME` | `AppName` diverso dalla cartella sotto `Bin` |
| `--icon N` | usa l'icona N dell'exe invece della 1 (vedi `py-IconExtract.exe`) |
| `--projects DIR` | dove creare i progetti |
| `--bin DIR` | cartella del programma da includere con `--with-bin` |
| `--with-bin` | include il programma nello zip (e alla creazione lo ricorda in `build.ini`) |
| `--no-bin` | non include il programma anche se `build.ini` dice `WithBin=true` |
| `--no-zip` | crea solo exe e INI |
| `--keep` | dopo gli zip lascia exe, INI, cartella di lavoro e zip precedenti |
| `--no-source` | non crea lo zip dei sorgenti |
| `--out DIR` | cartella di uscita (predefinita `py-Software\py-<Nome>` della cartella del progetto; senza progetto `dist\custom`) |

## Dove tenere i progetti

I progetti vanno nel repository
[py-Software](https://github.com/pyportapack/py-Software), clonato accanto a
py-Launch (`Documents\GitHub\py-Software`). Si versionano solo i file del
progetto (INI, `graphics\`, `files\`, `ReadMe\`), **mai** il programma: `Bin\`
resta fuori dal repository.

## Dove pubblicare i pacchetti

| Cosa | Dove |
|---|---|
| sorgenti di py-Launch | GitHub, [py-Launch](https://github.com/pyportapack/py-Launch) |
| progetti dei programmi | GitHub, [py-Software](https://github.com/pyportapack/py-Software) |
| py-Launch compilato | GitHub, [release di py-Launch](https://github.com/pyportapack/py-Launch/releases) |
| zip di distribuzione e dei sorgenti dei launcher | [SourceForge](https://sourceforge.net/projects/py-portapack/files/) |

Su SourceForge una cartella per programma (per esempio `py-VideoLAN/`), con i
due zip di ogni revisione. Il file
[sourceforge/README.md](sourceforge/README.md) è il README da caricare nella
radice dei file del progetto SourceForge.
