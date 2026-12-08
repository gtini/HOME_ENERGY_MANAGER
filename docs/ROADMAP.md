# Roadmap

La baseline invernale è descritta nella [verifica sorgente v4.6](BASELINE-V4.6.md). Ogni fase produce un diff circoscritto, test riproducibili e istruzioni di verifica e rollback. I punti di UI in sola lettura possono avanzare in parallelo alle verifiche del controllo fisico.

| Ordine | Intervento eseguibile nel repository | Verifica prima dell'uso operativo |
| --- | --- | --- |
| 1. Diagnostica e affidabilità | Aggiungere regressioni mirate. Separare stato operativo, anomalia attiva, ultimo evento risolto, timestamp, comunicazioni, comando pendente, tentativi e interblocchi. Conservare storico e riconoscimento non distruttivo. Poi consolidare le copie dei template e correggere la gestione dei feedback tardivi in modifiche dedicate. | Identificare lo scrittore live del messaggio storico, leggere flag e ritardi salvati, verificare mapping e `hvac_action`. Controllare concorrenza di Inim e Shelly e collaudare recupero senza uscire da Automatico. |
| 2. Failover distribuito | Documentare ownership per attuatore in ogni condizione. Progettare heartbeat e timeout persistenti, acquisizione e riconsegna verificate, comportamento con stato ignoto e test offline delle transizioni. | Acquisire script Wilo e scenari DAB/ACS, verificare capacità Shelly e SmartLeague per consensi PDC/convettori. Provare HA fermo, rete locale assente, Internet assente, dispositivo isolato, sensore guasto, feedback tardivo e riavvio. Confermare che protezioni e scenario DAB siano disponibili nelle condizioni previste. |
| 3. Inizializzazione e pulizia UI | Unificare l'accesso a manutenzione e migrazioni versionate, preservare ID e valori. Nascondere vecchie inizializzazioni, controlli di test e strumenti interni nella plancia operativa. | Verificare valori, flags e riferimenti live prima di migrare o ritirare una procedura. Provare migrazione ripetuta e interrotta. |
| 4. Stanzino e Boost | Predisporre lo stanzino come ambiente disabilitato, con contratto Shelly configurabile e scheda/sinottico «Non installato». Preparare temperature, uscita, richiesta, setpoint stagionali e profili, storico e diagnostica per l'attivazione. Integrare Boost nel Profile Manager con scadenza persistente, annullamento e ripristino del profilo corrente. | Verificare che lo stanzino assente sia escluso da medie, estremi, domanda e carico di dissipazione. Per attivarlo registrare entità reali e collaudare. Verificare limiti setpoint Inim/Shelly, profilo delle 23:00 e delle 05:00, riavvio e guardia. |
| 5. Plancia Home Energy Manager | Sei sezioni native e responsive. Casa per stato e azioni quotidiane, Climatizzazione per sei ambienti, Energia per potenze e bilanci, Centrale termica per sinottico e storico, Sicurezza per stati e zone Inim, Impostazioni con Basic predefinito e Advanced. | Confrontare plancia RAW personalizzata, autorizzazioni e utenti effettivi. Verificare layout desktop/mobile, tema chiaro/scuro, distinzione tra misura, stima e cloud e assenza di grafici duplicati. |
| 6. Floorplan mobile | Predisporre alternativa nativa leggibile. Riprodurre l'errore iOS, poi correggere la causa. Adottare variabili del tema e valutare SVG verticale con gli stessi ID e regole. | Confrontare rete e console su app iPhone, Safari e desktop. Verificare JS della card, versioni, YAML/SVG/CSS, percorsi, cache e callback prima del ridisegno. |
| 7. Stagioni e profili | Separare modalità richiesta/effettiva da Casa, Notte, Assente e Vacanza. Configurare target distinti per stagione e profilo, mantenere la stagione sottostante e definire l'antigelo. | Convalidare modalità Daikin, portata, dissipazione, ACS indipendente, protezioni e rollback prima dei nuovi comandi per Estate, Solo ACS, OFF o Vacanza. |
| 8. Presenza | Integrare scenari Inim e presenza valida opzionale con Person, zone e Proximity. Prevedere ritardo, ospiti, rientro e raggio in km. Inserimento totale e inserimento notte hanno effetti distinti. | Verificare scenari e consenso per dati di posizione. Presenza ignota sospende l'inferenza di assenza. GPS senza comandi all'antifurto. |
| 9. NVR, Hue e carichi | Definire profili di registrazione e lista esplicita dei carichi non essenziali, con ripristino verificato. Predisporre Hue e ingressi NVR solo con dati effettivi. | Verificare ingressi NVR, profili per canale, continuità della registrazione e possibilità di contatto pulito diretto Inim–NVR. Proteggere rete, NVR, HA, antifurto, protezioni e frigorifero. |
| 10. Strumentazione ed energia | Integrare sonde puffer 300 L centro/basso, 200 L, mandata/ritorno impianto e Klover, fumi, misura elettrica PDC, HomeHub se disponibile e misuratori futuri. | Verificare posizioni, disponibilità e unità delle misure, segno dello scambio e topologia. Calcolare energia utile o COP a partire da misure adeguate. Distinguere il cloud Onecta dalle misure locali. |

## Prossimo incremento

Verificare il candidato con i valori e la configurazione installati, registrare i feedback Inim e stabilire quale logica può prendere possesso del DAB e dei consensi in assenza di HA. La convalida avanza per condizioni di guasto indipendenti e termina con la restituzione verificata al dispatcher.

## Regola del Boost

Default globali 25 °C inverno, 23 °C estate e 60 minuti, configurabili. Scadenza assoluta per ambiente, con tempo residuo e annullamento manuale. Un passaggio Giorno/Notte mantiene il Boost. Cambio di stagione effettiva, OFF, Solo ACS, Assente o Vacanza lo annullano. Alla scadenza o all'annullamento si ricalcola il setpoint dal profilo corrente. Il Profile Manager propone il target al dispatcher tramite il percorso ordinario. La validazione hardware e la guardia restano applicabili.

## Stato del candidato 5.0.0-rc.4

Il [registro di collaudo della rc.4](STATO-RC4.md) riporta stato reale, verifiche di messa in servizio e dati mancanti per il failover. Inverno parte dalla baseline già provata; le nuove modalità sono eseguibili dopo abilitazione e collaudo. La soglia antigelo in HEM rileva la condizione e la protezione autonoma resta responsabile dell'intervento.

## Ottimizzazione fotovoltaica nella rc.5

Priorità invernale, curva climatica, diagnostica e presenza Inim sono integrate. Verificare sul campo attivazione e ripristino della curva con surplus reale e l'offset disponibile in Estate. La commutazione Onecta resta subordinata al collaudo. [Stato e procedura rc.5](STATO-RC5.md)
