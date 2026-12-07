# Roadmap

## P0 — consolidamento e affidabilità
- Importare sorgenti effettivi e script Shelly; inventario attuatori/sensori, scenari e protezioni.
- Separare ultimo errore storico da anomalia attiva; mantenere timestamp e storico.
- Unificare migrazione/inizializzazione con versione schema e flag interni, nascondere helper tecnici. Verificare perché ritardi DAB/PDC risultano 0 nelle schermate del 7 dicembre; non sovrascrivere valori intenzionali.
- Validare failover locale DAB, Wilo, Inim/PDC/fan e ACS. Verificare feedback indipendenti e priorità della protezione puffer. Confermare mappatura Ingresso–Sala e richiesta termostatica indipendente dal relè.
- Controllo regressioni prima di estendere i modi operativi.

## P1 — UI definitiva
- Plancia Casa: comfort, stato presenza, energia istantanea e segnalazioni, accessi alle viste dedicate.
- Clima: cinque schede Inim con LED, profilo, setpoint ed orari; tecnico/Advanced separato.
- Energia: FV, rete, casa, PDC; storico elettrico e bilanci. Non sommare periodi Onecta sovrapposti.
- Centrale termica: sinottico, grafico termico unico, generatori, accumulo, diagnostica fisica.
- Sicurezza: stato Inim, aree, zone nominate, registrazione NVR e presenza; accesso appropriato.
- Impostazioni: Basic/Advanced, soglie, tempi, configurazione, manutenzione, diagnostica EMS.
- Fix Floorplan iOS (errore di configurazione; acquisire console/rete, controllare risorse e percorsi); SVG responsive/verticale, colori CSS variabili HA con fallback, riduzione animazioni.

## P2 — profili, presenza e sicurezza
- Separare modo termico richiesto/effettivo (Inverno, Estate, Solo ACS, OFF) da profilo (Casa, Notte, Assente, Vacanza). UI può presentare Vacanza come scorciatoia; non perdere stagione corrente.
- Assente: inserimento totale verificato, nessun residente noto in casa, ritardo e ospiti. Vacanza manuale o assenza prolungata; setpoint proposti distinti inverno/estate, configurabili. Rientro ripristina profilo senza cambiare stagione. GPS opzionale, distanza e direzione, geofence; nessun automatismo di disinserimento.
- OFF: antigelo e protezioni, ACS ordinaria sospesa solo se verificata; riavvio sicuro. Estate/Solo ACS: validare valvole e modalità PDC.
- Carichi gestibili tramite whitelist e ritorno stato precedente, senza togliere servizi essenziali. NVR: valutare uscita Inim diretta verso ingresso allarme NVR, oppure contatto pulito Shelly; conservare registrazione eventi/perimetrale e sicurezza in caso di guasto.

## P3 — hardware e ottimizzazione
- Sonde puffer 300 L alta/centro/basso; mandata/ritorno, puffer 200 L, Klover, ACS, ripostiglio. Verificare sensori e posizione, non derivare energia reale dalla sola sonda superiore.
- PDC: misura elettrica locale e in futuro HomeHub Modbus; grafici termici/elettrici, energia utile e COP misurabili solo con dati appropriati.
- Hue e altre funzioni casa. Ottimizzazione FV, inerzia e ripresa adattiva dopo raccolta dati.
