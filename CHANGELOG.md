# Changelog

## Prossima versione

- Icone alternative: nuovo colore `petrolio`, con `petrolio_pieno`, per py-LAMP.
- `tools\make_icons.py`: la variabile d'ambiente `PY_INKSCAPE` indica un
  Inkscape diverso da quello installato, per esempio portatile.
- build_app, `Extract=mozilla` (py-Firefox, py-Thunderbird): l'installer non
  viene più avviato. Con `/ExtractDir` l'installer di Firefox 162.0.1 non
  estraeva ma installava Firefox in `C:\Program Files`; ora i file di `core`
  li estrae 7-Zip (lo stesso `7zr.exe` verificato di `Extract=7z`).
- build_custom: creati gli zip, nella cartella di uscita restano solo i
  pacchetti finali. Exe e INI del launcher e gli zip di versioni o revisioni
  precedenti dello stesso programma vanno nel Cestino; la cartella di lavoro
  di PyInstaller (`build\custom\py-<Nome>`) viene cancellata. Senza un nuovo
  zip dei sorgenti (`--no-source`) l'ultimo resta. `--keep` lascia tutto;
  con `--no-zip` restano exe e INI.
- build_custom: un progetto può avere la cartella `BinReadMe\` con i txt di
  istruzioni propri del programma (come scaricarlo e completare
  l'installazione); nello zip senza programma vanno in `Bin\<Nome>\` al posto
  di `py-PortaPack_Bin_readme.txt`.
- `py-PortaPack_Bin_readme.txt`: corretto il percorso `ReadMe\release.txt`,
  che mostrava un carattere di controllo al posto di `\r`.

## 1.4.1 (2026-12-18)

- Build fuori dal repository: build.bat, build_iconextract.bat,
  build_custom.bat e tools\package_release.py usano come predefinita la
  cartella del progetto, `N:\py-PortaPack Project` o quella della variabile
  d'ambiente `PYPORTAPACK_PROJECT`, divisa come su SourceForge: `py-Launch\`
  per gli exe e lo zip di release, `py-Launch\tools\` per build_app.exe,
  `py-Software\py-<Nome>\` per i pacchetti. Senza la cartella valgono le
  `dist\` di prima (anche nella GitHub Action).
- Documentazione, codice colori dei progetti: py-MultiPack ora ha l'icona
  `rosso_D` e Download `blu_S` (prima il contrario).

## 1.4 (2026-12-14)

- Etichetta dell'exe (FileDescription): `py-Launch - The Universal Python
  Launcher!`. Crediti: Daniele Lolli (UncleDan) feat. Claude Code.
- build_custom: chiave `Platform` in `[Build]` di `build.ini` (`win64` o
  `win32`), scritta nel nome dello zip come nei pacchetti wPP: i programmi a 32
  bit danno `py-<Nome>_<versione>_win32_rev<N>.zip`.
- build_custom: `Platform` indica i bit del **programma**, non del launcher
  (sempre a 64 bit). Un nuovo progetto la ricava dall'exe; un exe .NET AnyCPU
  conta come win64. Se `build.ini` non corrisponde all'exe in `Bin` la build si
  ferma con un errore.
- build_custom: cartella `Lib\<Nome>` come in wPP. Se accanto a `Bin\<Nome>`
  c'è `Lib\<Nome>` (oppure con `--lib DIR`), con il programma incluso finisce
  nello zip in `Lib\<Nome>\`, da dove l'INI la sposta al primo avvio
  (`[FirstRunOperations]`, per esempio le DLL di MagicMailMonitor e CamStudio).
- build_custom: con i programmi che hanno una loro cartella `bin` (per
  esempio OBS Studio, `Bin\OBS\bin\64bit\obs64.exe`) il progetto prendeva il
  nome della cartella sbagliata (`py-64bit`) e un `PathToExe` errato: ora vale
  prima la cartella che si chiama esattamente `Bin`, come nella suite.
- build_app: `Extract=7z` per gli archivi 7z (per esempio Audacity 4.x), con
  7zr.exe di 7-Zip 26.06 scaricato dalle release ufficiali e verificato con
  l'hash, oppure indicato con `--sevenzip`.
- build_app: `Extract=innounp` per gli installer Inno Setup fino alla 7.1.1
  (per esempio GIMP 3.2), con innounp 2.71.4 scaricato dalle release ufficiali e
  verificato con l'hash, oppure indicato con `--innounp`. Lo script ricostruito
  dice quale copia dei file omonimi (x86, x64, ARM64) va presa: nuove chiavi
  `Arch` (predefinita x64) e `Components`.
- Icone: nuovi colori HTML `giallo`, `magenta`, `ciano`, `oro`, `argento` e
  `bronzo`, normali e `_pieno`, creati con il nuovo `tools\make_icons.py`.

## 1.3.1 (2026-12-11)

- build_custom: opzione `--no-source`, che non crea lo zip dei sorgenti. I
  sorgenti si ripubblicano solo se cambiano la versione di py-Launch o l'INI
  (quindi `Ini Revision`); se cambia solo il programma incluso vale lo zip dei
  sorgenti già pubblicato, come faceva winPenPack.
- Icone, codice colori dei progetti: l'icona predefinita `icon\default.svg/.ico`
  diventa una copia di `verde_O`, il colore di py-Launch. La chiavetta azzurra
  originale resta in `alternative-icons\` come `azzurro_py-PortaPack` (l'icona
  di py-PortaPack), insieme a tutte le altre. Cambia anche l'icona di
  py-IconExtract.exe e quella usata da build_custom per i launcher senza
  `graphics\x-icon.ico`.
- SourceForge: il progetto si chiama ora **py-portapack**
  (https://sourceforge.net/projects/py-portapack/files/). Aggiornati i link nella
  documentazione e quello scritto da build_custom nel file di release dei
  pacchetti.

## 1.3 (2026-12-11)

- Nuovo nome: py-Launcher diventa **py-Launch**, launcher di **py-PortaPack**
  (prima py-PenPack). Sito: https://pyportapack.github.io/
- Il modulo è `pylaunch.py` (prima `py_launcher.py`), la costante della
  versione `PY_LAUNCH_VERSION`; l'exe e l'INI predefinito sono `py-Launch.exe` e
  `py-Launch.ini`, lo zip di release `py-Launch_<versione>.zip`.
- Configurazione globale: `py-Launch.cfg`, poi `py-Launcher.cfg` (1.2.x), poi
  `X-Launcher.cfg`. Nuovo parametro `--py-launch-config=`; `--py-launcher-config=`
  e `--x-launcher-config=` restano validi.
- build_app: il segno nella cartella del programma è
  `py-PortaPack_build_app.txt`; quello vecchio (`py-PenPack_build_app.txt`) è
  ancora riconosciuto, quindi i programmi già scaricati non vengono riscaricati.
- Fumetto dell'area di notifica, intestazione degli INI generati, risorse
  degli exe e Leggimi della cartella Bin citano py-PortaPack e il sito.
  Negli zip dei sorgenti dei launcher la cartella è `py-Launch\` e la licenza
  `py-Launch_license.txt`.

## 1.2.2 (2026-12-10)

- Icone alternative con sfondo pieno in `alternative-icons\`
  (`<colore>_<lettera>_pieno.svg` e `.ico`, da 16 a 256 px): quadrato del
  colore con angoli arrotondati e la chiavetta di `icon\default.svg` in grigio
  sbiadito. Si scelgono con `build.bat <nome>`.
- README: dopo il titolo, una parte comune a py-PenPack, py-Launcher,
  py-Software e SourceForge (icone, link, descrizione e crediti in italiano e
  inglese). Il README per SourceForge ha la stessa parte comune.
- Nessuna modifica al funzionamento del launcher.

## 1.2.1 (2026-12-10)

- build_app 1.0.1: la cartella del programma (`Bin\<Nome>`) eredita di nuovo i
  permessi di `Bin`. Con Python 3.13 e successivi la cartella di lavoro creata
  da `tempfile.mkdtemp` aveva permessi riservati (SYSTEM, Administrators e
  proprietario, senza ereditarietà) che finivano in `Bin\<Nome>`: se il
  launcher girava come amministratore, i file restavano illeggibili per
  l'utente normale, il programma non partiva e build_app lo riscaricava a ogni
  avvio (lasciando anche `Bin\<Nome>.old`). Le cartelle già scaricate si
  sistemano con `icacls "Bin\<Nome>" /reset /T /C` (da amministratore se i
  file sono di Administrators).
- Varianti colore dell'icona predefinita in `alternative-icons\`
  (`<colore>_<lettera>.svg` e `.ico`, da 16 a 256 px): stesso disegno di
  `icon\default.svg` con il corpo della chiavetta in un altro colore. Si
  scelgono con `build.bat <nome>`.

## 1.2 (2026-12-10)

- Nuovo **build_app** (`build_app.py`, `build_app.exe`), che sostituisce
  `build_mozilla` e `build_lazarus`: scarica il programma al primo avvio del
  launcher seguendo una **ricetta** (sezione `[Download]` di `build.ini`,
  copiata nel pacchetto come `Lib\<Nome>\build_app.ini`). La ricetta indica
  indirizzo (con segnaposto `{Chiave}`), versione, firmatario e/o hash SHA-256,
  modo di estrazione (`mozilla`, `inno`, `zip`, `exe`, con `SubDir`
  facoltativo), eseguibile e `DisableUpdates`. Per un nuovo programma basta la
  ricetta, senza scrivere codice.
- Build personalizzato: `Download=true` in `build.ini` al posto di
  `BuildMozilla`/`BuildLazarus` (non più accettati). `Soft.Version` dell'INI e
  il nome dello zip prendono la versione dalla ricetta. La riga dell'INI è
  sempre `RunFile=$Lib$\$AppName$\build_app.exe|--dest "$Bin$\$AppName$"`.
- `build_app` riconosce le cartelle `Bin` già preparate da `build_mozilla` e
  `build_lazarus`, quindi non riscarica la stessa versione. I pacchetti già
  pubblicati restano validi con i loro exe.
- Messaggio "Errore durante la prima esecuzione" più preciso: indica il file
  di `RunFile` non trovato (per esempio `Lib\<Nome>\build_app.exe` non copiato
  insieme al launcher) oppure il codice di uscita del programma, con la
  spiegazione per i codici di `build_app` (download, firma, estrazione,
  programma aperto). Il dettaglio va anche nel file di debug.
## 1.1.1 (2026-12-09)

- Nuova icona predefinita `icon\default.ico`, generata da `icon\default.svg`:
  chiavetta USB in stile Windows 11 con "py" inciso, da 16 a 256 px. La usano
  `py-Launcher.exe`, `py-IconExtract.exe`, `build_mozilla.exe`,
  `build_lazarus.exe` e i launcher personalizzati di programmi senza icona.
- Nessuna modifica al funzionamento: i launcher personalizzati già compilati
  con la 1.1 restano validi e non vengono ricompilati; passano alla 1.1.1 solo
  quando si aggiorna il loro programma o il loro INI.

## 1.1 (2026-12-08)

- Nuovo **py-IconExtract** (`py_iconextract.py`, `build_iconextract.bat`):
  estrae tutte le icone di un eseguibile in
  `alternative-icons\<nome>\1.ico, 2.ico…` (`1.ico` = icona dell'exe).
  Incluso nello zip di release.
- Nuovo **build personalizzato** (`build_custom.bat`, `tools\custom_build.py`,
  guida in `CUSTOM_BUILD.md`): da un eseguibile crea la cartella progetto
  `py-<Nome>` (INI e icona) e compila `py-<Nome>.exe` con icona, splash,
  `x-default` e proprietà dell'exe del programma, come i launcher wPP. Zip
  con il solo launcher o, con `--with-bin`, anche con il programma. Senza
  programma, `Bin\<Nome>\` contiene un txt fisso di istruzioni. Crea anche lo
  zip dei sorgenti (`*.source.zip`: progetto e sorgenti di py-Launcher; icona e
  splash solo se liberi). Le scelte del progetto stanno in `build.ini`
  (`WithBin`, `FreeGraphics`).
- Nuovo `tools\extract_mar.py`: estrae i pacchetti di aggiornamento completi
  Mozilla (`.mar`, per esempio `windows.mar` di Zen) per preparare `Bin\<Nome>`.
- Nuovo `build_mozilla.py` (`build_mozilla.exe`, come nei pacchetti Mozilla
  di wPP): al primo avvio del launcher scarica l'installer ufficiale di
  Thunderbird o Firefox, ne verifica la firma, lo estrae in `Bin\<Nome>` senza
  installare e disattiva gli aggiornamenti. Con `BuildMozilla=true` in
  `build.ini` il build personalizzato lo mette in `Lib\Mozilla\<Nome>\`.
- Nuovo `build_lazarus.py` (`build_lazarus.exe`): al primo avvio scarica da
  SourceForge l'installer ufficiale di Lazarus per Windows 64 bit, ne verifica
  la firma e lo estrae in `Bin\Lazarus` con innoextract (scaricato da GitHub e
  verificato con SHA-256), senza installare. Con `BuildLazarus=true` in
  `build.ini` il build personalizzato lo mette in `Lib\Lazarus\`.
- Il launcher usa lo splash e `x-default` inclusi da un build personalizzato,
  se presenti (come `FileInstall` nei launcher wPP).
- `.gitignore`: le icone estratte in `alternative-icons\` non vengono
  versionate (restano `pen.ico` e `xdrive.ico`).

## 1.0 (2026-12-08)

Prima release di py-Launcher, il launcher di py-PenPack.

- Porting completo di X-Launcher 1.5.4 (`x-launcher.au3`, `x-udf.au3`,
  `x-registry.au3`, `image_get_size.au3`) in un unico file Python,
  `py_launcher.py`.
- Nomi INI, parametro, variabile d'ambiente e `.cfg` doppi (`py-` / `X-`).
- Messaggi con il nome py-PenPack al posto di winPenPack (fumetto dell'area
  di notifica, titolo del Java Installer).
- JavaGet: il download automatico è disattivato (server dell'originale
  dismesso).
- Solo Windows 10 e 11 a 64 bit: niente 32 bit (l'originale era a 32 bit).
- `build.bat`: compilazione bytecoded in un solo exe con PyInstaller, icona
  predefinita in `icon\` o alternativa da `alternative-icons\`.
- Verificato con un confronto diretto con l'originale su Zen Browser: stessa
  riga di comando, stessi file scritti, stesso ambiente (a parte le variabili
  che dipendono dai 64 bit).
