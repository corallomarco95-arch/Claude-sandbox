# Calendario perpetuo a pioli

![anteprima](vista_alto.png)

Piastra 203 × 193 mm, 50 pioli Ø17 × 6 mm con raccordo concavo (R 3,2) verso la piastra e spigolo alto arrotondato (R 0,6), 3 anelli mobili che si appoggiano sul raccordo. Giorni e mesi in italiano, settimana da lunedì. Font: Lexend SemiBold (sans, pensato per la leggibilità).

![dettaglio](dettaglio.png)

## File
| File | Cosa | Filamento |
|---|---|---|
| `base.stl` | piastra + pioli | grigio |
| `testo.stl` | scritte in rilievo 0,6 mm | bianco |
| `anelli.stl` | 3 anelli indicatori | bianco (stampa a parte) |
| `prova.stl` | 1 piolo + anelli con gioco 0,2/0,3/0,4 (1/2/3 tacche) | uno qualsiasi |
| `calendario.scad` | sorgente parametrico | — |
| `unisci.py` | genera `base.stl` (unione veloce con manifold3d) | — |
| `campionario.png` | confronto di 8 font alternativi | — |
| `font/` | font Google (licenza OFL: uso commerciale consentito) | — |

## Bambu Studio
1. Importa `base.stl` + `testo.stl` **insieme** e rispondi "Sì" a "caricare come un singolo oggetto con più parti".
2. Assegna grigio alla base e bianco al testo. Il bianco esiste solo negli ultimi 3 layer, quindi c'è **un solo cambio colore** e lo spurgo è minimo.
3. Impostazioni: layer 0,2 mm, 2 pareti, 3 layer sopra e 3 sotto, riempimento 10% gyroid, generatore pareti Arachne (serve per i tratti sottili delle lettere), senza supporti, con brim solo se hai problemi di warping.
4. Stampa `prova.stl` prima di tutto e scegli il gioco degli anelli. Poi rigenera `anelli.stl` con `gioco` aggiornato se serve.

Rigenerare:
- `python3 unisci.py` → `base.stl` (serve `pip install manifold3d trimesh`; con OpenSCAD ≥ 2024 e backend Manifold basta anche `-D 'parte="base"'`)
- `openscad -D 'parte="testo"' -o testo.stl calendario.scad` (idem per `anelli`, `prova`)
- per cambiare font: modifica `font` in `calendario.scad` (nomi in `font_lista`).
