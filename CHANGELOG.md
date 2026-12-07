# Changelog

## 5.0.0-rc.1 — 7 dicembre 2026

- Strategia energetica, allineamento profili e riconsegna fancoil condivisi tra dispatcher e diagnostica. Mappature del controllo accentrate. La riconsegna rivaluta il profilo corrente.
- Diagnostica attiva distinta dallo storico. Ultima risoluzione e timeout con data e ora. Supervisione interna dei cicli del dispatcher e riconciliazione dei feedback tardivi.
- Registro compatibile con i record v4.6. I comandi incompatibili restano sospesi finché il feedback precedente viene riconciliato. Tre tentativi ordinari a distanza di almeno 30 secondi, con precedenza alle azioni di guardia e interblocco previste.
- Boost invernale indipendente per i cinque ambienti Inim. Scadenza persistente, annullamento e ripristino del profilo corrente. Il target estivo è configurabile in preparazione alla convalida della stagione.
- Nuova plancia Home Energy Manager con sei sezioni native, sinottico termico e impostazioni Basic/Advanced. I sensori opzionali restano indisponibili senza una fonte.
- Adattatori in sola lettura per lo Stanzino, contatori, sonde, osservazione della presenza, NVR e Hue. L'Inverno verificato è la modalità esecutiva. I modi impianto e i profili da convalidare sono registrabili come richiesta.
- Aggiornamento dalla v4.6 con gli stessi identificativi pubblici, senza riscrivere gli helper e i setpoint esistenti. Installazione e rollback in `home-assistant/LEGGIMI.txt`.

## 4.6 — baseline

Regolazione invernale con priorità dell'accumulo, guardia puffer e ritorno delle uscite alla regolazione Inim. Collaudo notturno iniziale riportato dall'utente, analisi sorgente in `docs/BASELINE-V4.6.md`.
