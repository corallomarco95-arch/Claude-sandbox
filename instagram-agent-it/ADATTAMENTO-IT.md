# Adattamento italiano (fork non ufficiale)

Base: Jakeschincariol/instagram-agent-skill (MIT). Modifiche:
- Regex delle parole: ora Unicode (`\w`), le lettere accentate non spezzano più le parole.
- `hookscore.py`: numeri parlati, parole di posta in gioco, aperture deboli, imperativi, saluti e preamboli in italiano; unità (ore, giorni, euro).
- `detect.py`: elisioni (l', un', dell'...) e pronomi italiani.
- `slop.json`: ~25 frasi, ~25 parole e 6 strutture tipiche dell'italiano da AI.
- `caption.py`: CTA italiane.

Limiti noti (non verificati su testi reali): soglie dei punteggi tarate sull'inglese; sostituzioni lessicali senza accordo di genere/numero (rileggi sempre); parole con apostrofo ("l'ho") restano un token unico negli score degli hook; i SKILL.md restano in inglese.
