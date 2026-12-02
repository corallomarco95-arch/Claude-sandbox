# Contesto per Claude

Marco usa questo repository per i progetti di stampa 3D. Stampante: **Bambu Lab P2S con AMS**, collegata anche all'app Bambu Handy. Rispondi sempre in italiano.

## Progetto in corso: calendario perpetuo a pioli (`calendario-perpetuo/`)
Ispirato alla Formosa di Enzo Mari. **Uso personale.** Se si parla di venderlo su Etsy, ricorda che una replica del design originale è un rischio legale e servirebbe una reinterpretazione.

Decisioni già prese (non rimetterle in discussione senza fatti nuovi):
- Giorni (lun…dom, settimana da lunedì) e mesi (gen…dic) in italiano.
- Base **grigia**, scritte **bianche** in rilievo di 0,6 mm sugli ultimi 3 layer: un solo cambio colore, spurgo minimo.
- Obiettivi: risparmiare materiale, stampa veloce ma di qualità.
- Piastra 203 × 193 × 2,4 mm, 50 pioli Ø17 × 6 mm, passo 24 mm, fori per appendere negli angoli in alto.
- Pioli con **raccordo concavo R 3,2 verso la piastra** (no cilindri secchi) e spigolo alto arrotondato R 0,6.
- Font **Lexend SemiBold** (sans moderno). Marco ha scartato i font con grazie. Il corpo delle parole è 4,5 mm, quello dei numeri 6,6 mm; le scritte stanno dentro la parte piana del piolo con circa 0,9 mm di margine.
- Anelli Ø22 con spigoli arrotondati sopra (R 0,8) e smussi sotto (0,4). Si appoggiano sul raccordo del piolo.
- Gioco anello/piolo: provvisorio **0,3 mm**. È in corso la prova `prova.stl` con anelli da 0,2/0,3/0,4 mm (1/2/3 tacche). Quando Marco dice quale va bene, aggiorna `gioco` in `calendario.scad` e rigenera `anelli.stl`.

File: `calendario.scad` (sorgente parametrico), `unisci.py` (genera `base.stl` velocemente con manifold3d), STL pronti, `README.md` con le impostazioni di Bambu Studio.

## Prossimo passo
Stampare `calendario-perpetuo/prova.stl` (un solo colore, PLA, profilo 0,20 mm standard, 2 pareti, riempimento 10%, senza supporti). Poi Marco dice quale anello entra giusto (1, 2 o 3 tacche) e si passa alla stampa completa: `base.stl` + `testo.stl` come un solo oggetto con due parti (grigio + bianco), più `anelli.stl` in bianco.

## Stampa automatica (`stampante/`)
**Autorizzazione permanente di Marco:** quando chiede di stampare qualcosa, prepara e invia la stampa alla P2S senza chiedere altro, con **un'unica eccezione**: se nel messaggio non ha detto che il piatto è libero, chiedi solo "Piatto libero?" e invia appena risponde sì. Una stampa su un piatto occupato rovina la stampante.

Procedura:
1. Questo funziona solo se la sessione gira **sul PC di Marco** (app desktop o Remote Control), non nel cloud. Se non raggiungi la stampante, dillo subito.
2. Prima volta sul PC: `pip install paho-mqtt`, poi crea `stampante/config.json` da `config.esempio.json` chiedendo a Marco IP, numero di serie e codice di accesso LAN (sono sullo schermo della stampante). Il file non va mai su git e il codice non va mai scritto in chat o nei commit.
3. Controlla lo stato: `python stampante/bambu.py stato`.
4. Serve un file **già preparato** `.gcode.3mf`:
   - se esiste già in `da_stampare/`, usalo;
   - altrimenti preparalo con Bambu Studio installato sul PC (riga di comando, profili ufficiali P2S + filamento in uso). Per i pezzi a più colori (base + testo del calendario) l'assegnazione dei filamenti per parte da riga di comando è fragile: se non riesci in modo affidabile, chiedi a Marco di esportare una volta da Bambu Studio "File del piatto preparato" in `da_stampare/`. Da lì in poi le ristampe partono da sole.
5. Invia: `python stampante/bambu.py invia da_stampare/NOME.gcode.3mf` (`--ams 0,1` per scegliere gli slot AMS di ogni filamento).
6. Conferma a Marco lo stato restituito (es. `PREPARE`/`RUNNING`) e ricordagli che può seguire la stampa da Handy.

Lo script rifiuta l'invio se la stampante sta già stampando. Non è mai stato provato su una stampante reale: al primo uso verifica il funzionamento passo per passo e correggi lo script se serve.
