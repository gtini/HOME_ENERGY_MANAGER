# Home Energy Manager (HEM) — regole di sviluppo

## Obiettivo
Gestione integrata di abitazione, climatizzazione, energia e sicurezza. Home Assistant coordina; i dispositivi locali conservano le proprie protezioni e regolazioni. Baseline sorgente v4.6, gestione invernale collaudata dall'utente nella notte 6–7 dicembre 2026. Non confondere una baseline funzionante con una certificazione di sicurezza o il collaudo di tutti i modi.

## Stile e metodo
- Commenti, documentazione, changelog e messaggi diagnostici in italiano chiaro. Identificatori tecnici stabili, leggibili e coerenti con il codice esistente; non tradurre nomi di API.
- Codice semplice e modulare, senza duplicazioni di regole, valori magici o livelli di astrazione inutili. Commentare soprattutto motivazioni, vincoli e interblocchi. Distinguere refactoring da variazioni funzionali.
- Leggere prima README, docs e codice reale. Non inventare entity_id, registri, cablaggi o servizi. Verificare l'installazione effettiva quando differisce dagli archivi.
- Conservare entity_id, unique_id, storico e valori degli helper. Migrazioni incrementali, idempotenti, versionate e non distruttive; una sola procedura di inizializzazione/manutenzione visibile. Non reimpostare profili personalizzati.
- Una modifica per commit logico; descrizione italiana, test e motivazione. Lavorare su branch, non alterare main senza verifica. Aggiornare documentazione e changelog insieme al codice.

## Architettura e responsabilità
- Hardware/adapter: Shelly, Inim, Daikin, futuro Modbus/ESPHome. I sensori normalizzati ct_ ed ems_ sono contratti; segnalare eventuali breaking change.
- Profile Manager: stagione e profilo comfort, setpoint e orari. Energy Manager: richiesta termostatica, scelta della sorgente, isteresi e tempi. Dissipation Manager: override puffer e restituzione alle tastiere. Dispatcher: unico scrittore ordinario degli attuatori, comandi serializzati, feedback, retry limitati e interblocchi. Fault Manager separa diagnosi attiva, eventi risolti e feedback pendenti. Presence Manager e Load Manager separati.
- Wilo Klover e ACS restano autonomi; nessun controllo HA sostituisce le protezioni indipendenti. Non rimuovere lo scenario DAB oltre 85 °C senza alternativa locale verificata; verificare assenza di conflitti e funzionamento senza Internet. Non cambiare soglie di sicurezza senza dati del costruttore e verifica dell'impianto.
- Puffer 300 L: sorgente secondaria DAB; la temperatura Klover serve per il primario e la diagnostica, non attiva da sola la dissipazione secondaria ordinaria. Protezione del puffer 85/80 °C come default operativo, configurabile entro limiti validati.
- Non autorizzare PDC e DAB contemporaneamente nella regolazione ordinaria; distinguere consenso da attività reale, stato relè da portata/rotazione. Non bloccare una protezione locale per rispettare un timer ordinario.
- Forzatura fancoil: ownership persistente, verificare gli stati, ripristinare per ogni termostato la richiesta corrente (non uno snapshot iniziale). Valore sconosciuto non equivale a OFF. Mappatura Ingresso–Sala e indipendenza hvac_action durante override e consenso OFF da confermare esplicitamente; non assumere confermata dal LED.
- Manuale interrompe nuovi comandi, non è uno stop fisico. Automatico recupera anomalie transitorie senza disarmarsi globalmente; nessuna decisione incompatibile con feedback sconosciuti o pendenti. Distinguere guasto attivo e ultima anomalia storica con timestamp e riconoscimento non distruttivo.
- Ritardi arresto assenza richiesta proposti: DAB 120 s, PDC 300 s; configurabili, annullati da nuova richiesta. Rispettare interblocchi e protezioni. I valori installati possono essere differenti.
- Estate, Solo ACS, OFF e Vacanza richiedono collaudo funzionale di modalità PDC, feedback Inim, protezioni, dissipazione e rollback prima di attivare nuovi comandi. OFF conserva alimentazione e protezioni dei generatori. L'utente gestisce le valvole e ha confermato i percorsi invernali ed estivi. Il controller distingue richiesta e modalità effettiva senza controlli sulla posizione delle valvole.
- Failover è una funzionalità da sviluppare e collaudare: verificare HA fermo, rete/Internet persi, reboot, perdita di sensori e feedback tardivi. Non promettere fallback locale finché non è realmente implementato, anche per Inim. Watchdog/heartbeat e ripristino con ownership esplicita, evitare due scrittori concorrenti.

- Boost per ambiente gestito dal Profile Manager con scadenza persistente e ripristino del profilo corrente. Le richieste restano termostatiche e il dispatcher conserva la responsabilità delle scritture.
- Stanzino e altri dispositivi opzionali hanno disponibilità esplicita. Escludere l’hardware non installato da calcoli, domanda e verifica del carico. I configuratori usano solo entità reali verificate.

- I package usano macro native in `home-assistant/custom_templates/`. L'adattatore opzionale deve produrre disponibilità esplicita, mantenere gli alias pubblici e preservare la sola lettura finché non è documentato il collaudo.
- Il registro dei comandi conserva valore atteso, istante e numero di tentativi. I feedback tardivi validi riconciliano la scrittura. La supervisione interna del dispatcher è distinta dal failover locale con proprietà delle uscite.

## UI e privacy
- Plancia Domotica Casa responsive nell'URL esistente /centrale-termica, informazioni essenziali, stile nativo, tema chiaro/scuro del sistema. Sinottico tecnico dedicato, con Floorplan su desktop e alternativa nativa su smartphone. Evitare grafici duplicati.
- Riutilizzare contatori e costo importato da Energia HA. La Home usa periodi locali fissi. Le preferenze di periodo dello storico sono indipendenti.
- Basic/Advanced separa complessità, non autorizzazioni. Impostazioni avanzate e manutenzione nascoste per default; non esporre comandi sensibili agli utenti non autorizzati. Niente controlli di test in plancia operativa, ma mantenere test nel repo.
- Presenza: Inim inserimento totale come segnale forte, confermato da presenza valida/consensuale, con ritardo e override ospiti. Inserimento notte non equivale ad assenza. GPS opzionale con consenso, non dedurre assenza da telefono offline; niente coordinate o storico persone nel repo. Mai disinserire l'antifurto sulla sola base del GPS.
- NVR: separare profili registrazione, non interrompere alimentazione o registrazione essenziale; verificare ingressi allarme e politica privacy. Carichi esclusi da spegnimenti automatici: rete, HA, NVR, antifurto, protezioni, frigorifero e altri servizi essenziali.
- Repository privato. Non committare segreti, token, PIN, coordinate, backup HA, .storage, DB, log, esportazioni personali o file locali di produzione; usare secrets.yaml ignorato e configurazioni di esempio. Non pubblicare né collegarsi a servizi reali senza autorizzazione.

## Verifiche e rilascio
- Sviluppo nel repository locale. Trasferimento manuale tramite SMB dei soli file approvati. Conservare il RAW personalizzato delle plance e riportare per ogni incremento file da trasferire, modifiche RAW e ricarica o riavvio richiesti.
- Aggiornare VERSION e CHANGELOG.md a ogni rilascio. Per verifiche documentali senza rilascio usare la versione della baseline come riferimento.
- Test offline riproducibili: `cd home-assistant && python test_controller.py` (PyYAML, Jinja2). Non dichiarare test HA/hardware superati se si tratta di simulazione.
- Aggiungere regressioni per 23:00, 05:00, puffer caldo vs Klover calda, override e riavvio, richieste sconosciute, feedback tardivi, ritardi annullati, commutazione stagionale e failover. Test UI desktop/mobile e light/dark.
- Prima del deploy: diff, controllo YAML/schema HA sulla versione installata, backup e rollback, verifica di mapping, stati e protezioni. Mai distribuire automaticamente su HA o cambiare uscite di produzione senza autorizzazione e collaudo supervisionato in condizioni termiche stabili.
- Report di fine lavoro: file toccati, comportamento cambiato, test realmente eseguiti, limiti, migrazione e rollback. Nessuna dichiarazione di sicurezza certificata.
