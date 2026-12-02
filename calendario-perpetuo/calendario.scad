// Calendario perpetuo a pioli — versione italiana
// Stampa: base grigia + testo bianco in rilievo (un solo cambio colore)
//
// Esporta una parte alla volta:
//   openscad -D 'parte="base"'   -o base.stl   calendario.scad
//   openscad -D 'parte="testo"'  -o testo.stl  calendario.scad
//   openscad -D 'parte="anelli"' -o anelli.stl calendario.scad
//   openscad -D 'parte="prova"'  -o prova_gioco.stl calendario.scad

use <font/Poppins-SemiBold.ttf>
use <font/Outfit-600.ttf>
use <font/Manrope-700.ttf>
use <font/SpaceGrotesk-600.ttf>
use <font/DMSans-700.ttf>
use <font/Montserrat-600.ttf>
use <font/Lexend-600.ttf>

parte = "anteprima"; // anteprima | base | testo | anelli | prova

/* ---------- Parametri ---------- */
passo        = 24;    // distanza tra centri dei pioli
piolo_d      = 17;    // diametro piolo
piolo_h      = 6;     // altezza piolo sopra la piastra
raccordo     = 3.2;   // raggio dello smusso concavo che scende verso la piastra
bordo_sup    = 0.6;   // raggio di arrotondamento dello spigolo in alto
piastra_h    = 2.4;   // spessore piastra (12 layer da 0.2)
margine      = 9;     // bordo attorno ai pioli
stacco       = 7;     // spazio extra tra le sezioni (settimana/giorni/mesi)
raggio_ang   = 5;     // raggio angoli piastra
testo_h      = 0.6;   // rilievo scritte (3 layer da 0.2)
font         = "Lexend";     // alternative: vedi font_lista e campionario.png
font_parole  = 4.5;   // corpo per "lun", "gen"...
font_numeri  = 6.6;   // corpo per i numeri

gioco        = 0.3;   // gioco radiale anello/piolo
anello_est   = 22;    // diametro esterno anello
anello_h     = 2.4;   // altezza anello

foro_d       = 4.2;   // fori per appendere (viti/chiodi)

$fn = 64;

/* ---------- Contenuti ---------- */
giorni_sett = ["lun","mar","mer","gio","ven","sab","dom"];
mesi        = ["gen","feb","mar","apr","mag","giu","lug","ago",
               "set","ott","nov","dic"];

// Elenco pioli: [colonna, riga, etichetta, è_numero]
// riga 0 = settimana, 1-4 = giorni, 5-6 = mesi
function sezione_y(r) = r*passo + (r>=1 ? stacco : 0) + (r>=5 ? stacco : 0);

pioli = concat(
  [for (i=[0:6])  [i, 0, giorni_sett[i], false]],
  [for (n=[1:31]) [(n-1)%8, 1+floor((n-1)/8), str(n), true]],
  [for (i=[0:11]) [i%8, 5+floor(i/8), mesi[i], false]]
);

righe   = 7;
colonne = 8;
larg = (colonne-1)*passo + piolo_d + 2*margine;
alt  = sezione_y(righe-1) + piolo_d + 2*margine;

// origine: angolo in alto a sinistra della piastra; y verso il basso → la invertiamo
function pos(c,r) = [margine + piolo_d/2 + c*passo,
                     alt - (margine + piolo_d/2 + sezione_y(r))];

/* ---------- Moduli ---------- */
module piastra() {
  difference() {
    // smusso 0.4 sul fondo contro la "zampa d'elefante"
    hull() {
      for (x=[raggio_ang, larg-raggio_ang], y=[raggio_ang, alt-raggio_ang]) {
        translate([x,y,0.4]) cylinder(r=raggio_ang, h=piastra_h-0.4);
        translate([x,y,0])   cylinder(r=raggio_ang-0.4, h=0.4);
      }
    }
    // due fori negli angoli in alto per appendere
    for (x=[margine*0.6, larg-margine*0.6])
      translate([x, alt-margine*0.6, -1]) cylinder(d=foro_d, h=piastra_h+2, $fn=32);
  }
}

// Profilo del piolo: raccordo concavo alla base, fusto dritto, spigolo alto arrotondato
function arco(c, r, a0, a1, n=16) = [for (i=[0:n]) c + r*[cos(a0+(a1-a0)*i/n), sin(a0+(a1-a0)*i/n)]];

module piolo() {
  r = piolo_d/2;
  translate([0,0,piastra_h-0.01])
    rotate_extrude($fn=96)
      polygon(concat(
        [[0,0]],
        arco([r+raccordo, raccordo], raccordo, 270, 180),
        arco([r-bordo_sup, piolo_h-bordo_sup], bordo_sup, 0, 90),
        [[0,piolo_h]]
      ));
}

// quota a cui l'anello si appoggia sul raccordo
quota_anello = raccordo - sqrt(raccordo*raccordo - (raccordo-gioco)*(raccordo-gioco));

module base() {
  piastra();
  for (p=pioli) translate(pos(p[0],p[1])) piolo();
}

module etichetta(s, numero) {
  linear_extrude(testo_h)
    text(s, size = numero ? font_numeri : font_parole, font=font, $fn=16,
         halign="center", valign="center");
}

module testo() {
  for (p=pioli)
    translate([pos(p[0],p[1])[0], pos(p[0],p[1])[1], piastra_h+piolo_h])
      etichetta(p[2], p[3]);
}

// Anello: profilo arrotondato in alto (dentro e fuori), smussi sotto
// contro la zampa d'elefante. Sezione larga ~2,2 mm.
anello_raggio = 0.8;  // arrotondamento spigoli superiori
anello_smusso = 0.4;  // smusso spigoli inferiori

module anello(g=gioco) {
  ri = piolo_d/2 + g;
  ro = anello_est/2;
  rr = anello_raggio;
  sm = anello_smusso;
  rotate_extrude($fn=96)
    polygon(concat(
      [[ri+sm, 0], [ro-sm, 0], [ro, sm]],
      arco([ro-rr, anello_h-rr], rr, 0, 90, 12),
      arco([ri+rr, anello_h-rr], rr, 90, 180, 12),
      [[ri, sm]]
    ));
}

module anelli() {
  for (i=[0:2]) translate([i*(anello_est+4), 0, 0]) anello();
}

// Pezzo di prova: 1 piolo + 3 anelli con gioco 0.2 / 0.3 / 0.4 (incisi 1, 2, 3 tacche)
module prova() {
  difference() {
    translate([-14,-14,0]) cube([28,28,piastra_h]);
  }
  translate([0,0,0]) piolo();
  for (i=[0:2]) {
    g = [0.2,0.3,0.4][i];
    translate([30 + i*(anello_est+4), 0, 0]) difference() {
      anello(g);
      for (k=[0:i]) rotate(k*12) translate([anello_est/2-0.5,0,anello_h-0.4]) cube([2,0.8,1], center=true);
    }
  }
}

// Confronto font: ogni riga un font, stessi pioli
font_lista = ["Inter:style=SemiBold","Poppins:style=SemiBold","Outfit","Manrope",
              "Space Grotesk","DM Sans","Montserrat","Lexend"];
function split_nome(s, i=0) = (i>=len(s) || s[i]==":") ? "" : str(s[i], split_nome(s, i+1));
module campionario() {
  campioni = [["mer",false],["17",true],["28",true],["giu",false],["dom",false],["ago",false]];
  for (j=[0:len(font_lista)-1]) translate([0,-j*passo,0]) {
    color("black") translate([-passo*0.7,0,0]) linear_extrude(0.1)
      text(str(j+1, ". ", split_nome(font_lista[j])), size=3.2, font="Inter:style=SemiBold", halign="right", valign="center");
    for (i=[0:len(campioni)-1]) translate([i*passo,0,0]) {
      color("#8a8d91") cylinder(d=piolo_d, h=0.1);
      color("white") translate([0,0,0.1]) linear_extrude(0.1)
        text(campioni[i][0], size = campioni[i][1] ? font_numeri : font_parole,
             font=font_lista[j], halign="center", valign="center");
    }
  }
}

/* ---------- Selezione ---------- */
if (parte=="base")   base();
if (parte=="testo")  testo();
if (parte=="anelli") anelli();
if (parte=="prova")  prova();
if (parte=="campionario") campionario();
// parti di servizio per l'unione veloce esterna (unisci.py)
if (parte=="piastra") piastra();
if (parte=="piolo1")  piolo();
if (parte=="posizioni") for (p=pioli) echo(POS=pos(p[0],p[1]));
if (parte=="anteprima") {
  color("#8a8d91") base();
  color("white") testo();
  // anelli posizionati su: mercoledì, 17, giugno
  color("white") for (p=[[2,0],[0,3],[5,5]])
    translate([pos(p[0],p[1])[0], pos(p[0],p[1])[1], piastra_h+quota_anello]) anello();
}

echo(str("Ingombro piastra: ", larg, " x ", alt, " mm"));
