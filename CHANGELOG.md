# Changelog

## 5.0.0-rc.8 — 8 dicembre 2026

- Aggiunto Disinserito accanto a Totale e Notte nella plancia Inim amministrativa. Il servizio conferma il disinserimento dalle tre aree e rimane utilizzabile con allarme attivo.

## 5.0.0-rc.7 — 8 dicembre 2026

- Sincronizzazione dei setpoint Inim nella fascia ordinaria attiva, con protezione durante comandi e transizioni. Diagnostica dei valori di origine incerta.
- Schema 6 con Notte individuale per stagione, migrazione dai globali esistenti e impostazioni Giorno e Notte per sei ambienti. La temperatura delle cinque schede Inim apre il controllo nativo.
- Inserimenti Totale e Notte per amministratori con conferma, verifica della programmazione e riscontro delle tre aree. Disinserimento tramite InimHome o tastiera.

## 5.0.0-rc.6 — 8 dicembre 2026

- Fuori casa automatico applica i setpoint Giorno con PDC confermata e surplus reale superiore alla nuova soglia regolabile. Profilo effettivo visibile in plancia, con ritorno automatico ai setpoint ridotti.
- Migrazione allo schema 5 dei soli parametri nuovi. Fuori casa manuale, Vacanza e regole Boost conservano le precedenti impostazioni.

## 5.0.0-rc.5 — 8 dicembre 2026

- Priorità PDC fotovoltaica in Inverno con domanda, permanenze, isteresi e interblocchi. Strategia Produzione o Surplus con compensazione della sola verifica di mantenimento.
- Curva climatica FV separata con offset assoluti, riscontro Onecta, ripristino persistente e riarmo al ciclo successivo del consenso. Soglie e limiti della macchina conservati.
- Stato FV in Energia e Diagnostica Advanced. LED del consenso Inim nella scheda Daikin della Home, con layout conservato.
- Assenza con inserimento Totale confermato, ritardo regolabile e opzione Inim senza GPS. Commutazione Onecta predisposta con collaudo e conferma separati. Migrazione schema 4 dei soli nuovi parametri.

## 5.0.0-rc.4 — 7 dicembre 2026

- Domotica Casa con Home a quattro sezioni responsive con flussi animati condivisi, LED di feedback ambiente, riepilogo termico, collegamenti diretti e pulsanti luce Sala/Cucina. Manuale/Automatico è in apertura di Impostazioni.
- Bilancio di oggi e del mese corrente da Recorder, con costo del solo prelievo già contabilizzato. Energia usa selettore periodi e statistiche native. Sul server è stato corretto il contatore di esportazione nella configurazione Energia, senza cambiare prelievo, FV e tariffa.
- Migrazione schema 3 per i soli nuovi setpoint. Profili invernali ed estivi Fuori casa e Vacanza con abilitazione dopo collaudo. Ospiti, conferma presenza e permanenza dell'inserimento totale proteggono l'adozione automatica del profilo.
- Estate, Boost estivo e standby Solo ACS/OFF nel dispatcher per il collaudo supervisionato. Guardia prioritaria e riconsegna estiva guidata dal feedback dopo arresto DAB. Rimossi i controlli sulla posizione delle valvole. OFF conserva le protezioni autonome e offre una soglia di avviso antigelo.
- Notifiche opzionali con destinatario configurabile, priorità, persistenza e segnalazione del rientro. Predisposizione Proximity di sola lettura.
- Rimossa la falsa giunzione alla curva nel sinottico SVG, preservata la vera giunzione tra PDC e DAB. Schede termostati e sinottico mobile invariati.

## 5.0.0-rc.3 — 7 dicembre 2026

- Centrale termica a tutta larghezza con un solo sinottico sopra o sotto la soglia di 1024 px CSS. Il grafico temperature segue il disegno.
- Pannello di log Floorplan nascosto, messaggi di avviso ed errore disponibili nella console.
- Letture del compatto con unità anche in assenza di dati. Mandata impianto e puffer 200 L opzionali, ritorno Daikin non integrato e stima del puffer 300 L incompleta sono distinti dai dati attesi ma indisponibili.
- Vista Climatizzazione, dispatcher, EMS e Boost invariati.

## 5.0.0-rc.2 — 7 dicembre 2026

- Casa riorganizzata attorno a presenza, modalità e profilo effettivi, generatore, anomalie, temperature e flussi FV/casa/rete.
- Sei schede ambiente compatte in due colonne, con temperatura, target, modalità, richiesta, feedback fancoil e Boost nello stesso elemento. Lo Stanzino resta senza comandi.
- Sinottico HA-Floorplan originale ripristinato nella vista Centrale termica per schermi ampi. Sinottico nativo verticale con letture e indicatori dinamici disponibile anche senza HA-Floorplan. Colori neutri del disegno originale collegati al tema.
- Energia usa `power-flow-card-plus`, già presente sull'impianto, con prelievo e immissione ottenuti dal segno della misura di rete. Una cronologia per gruppo di misure.
- Accesso diretto a Manuale/Automatico. Conferma idraulica, selettore v4.6, migrazione e diagnostica in Advanced. Le modalità richieste non convalidate sono indicate in sola lettura.
- Temperatura e durata Boost passano a controlli numerici. La migrazione allo schema 2 conserva le personalizzazioni valide di rc.1 e le scadenze correnti. Il dispatcher e gli interblocchi restano quelli di rc.1.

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
