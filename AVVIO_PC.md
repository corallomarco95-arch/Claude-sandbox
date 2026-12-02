Sono Marco. Questa chat gira sul mio PC fisso (Windows), collegato in rete locale alla mia stampante Bambu Lab P2S con AMS. Rispondimi sempre in italiano, in modo breve e diretto. Fai tutto tu: chiedimi qualcosa solo quando è indispensabile.

## 1. Prendi il progetto
Clona in questa cartella il mio repository: https://github.com/corallomarco95-arch/Claude-sandbox (branch `main`). Se git non è installato, installalo o scarica lo ZIP del branch `main`. Poi leggi `CLAUDE.md` nella radice del repository: contiene tutto il contesto e le regole. Seguilo.

In sintesi, se non riesci ad aprirlo: sto stampando un calendario perpetuo a pioli (cartella `calendario-perpetuo/`) con base grigia e scritte bianche. Gli STL sono già pronti: `prova.stl`, `base.stl`, `testo.stl`, `anelli.stl`. Il sorgente è `calendario.scad`.

## 2. Configura l'invio delle stampe
- Installa Python se manca, poi `pip install paho-mqtt`.
- Crea `stampante/config.json` copiando `stampante/config.esempio.json`. Chiedimi **una sola volta** IP, numero di serie e codice di accesso LAN della stampante: li leggo sullo schermo della P2S. Non scrivere mai il codice in chat, nei commit o su GitHub.
- Verifica il collegamento con `python stampante/bambu.py stato`. Lo script non è mai stato provato su una stampante vera: se qualcosa non va, correggilo tu.

## 3. Stampa la prova
- Prepara `calendario-perpetuo/prova.stl` per la P2S con Bambu Studio installato sul PC (riga di comando). Usa il profilo ufficiale P2S, PLA, layer 0,20 mm, 2 pareti, riempimento 10%, senza supporti. Salva il risultato come `.gcode.3mf` in `da_stampare/`.
- Inviala con `python stampante/bambu.py invia da_stampare/prova.gcode.3mf`. **Il piatto è libero.**
- Dimmi lo stato della stampante. Io la seguo da Bambu Handy.

## 4. Da ora in poi
Hai il mio permesso permanente di preparare e inviare le stampe quando te lo chiedo. L'unica cosa da chiedermi è "Piatto libero?", se non l'ho già scritto io.

Dopo la prova ti dirò quale anello entra giusto (1, 2 o 3 tacche, cioè gioco 0,2 / 0,3 / 0,4 mm). A quel punto aggiorna `gioco` in `calendario.scad`, rigenera `anelli.stl` e prepara la stampa completa del calendario seguendo `CLAUDE.md`.
