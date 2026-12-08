# Architettura e integrazioni

## Confini del controllo

| Componente | Dati e responsabilità |
| --- | --- |
| Adattatori `ct_*` | Normalizzazione delle integrazioni Shelly, Inim e Daikin. I nomi pubblici `ct_` e `ems_` restano stabili. |
| `hem_energia.jinja` | Decisione e proposta comando dei generatori con isteresi, tempi, validità dei dati e priorità della guardia. |
| `hem_stagione.jinja` | Stagione del dispatcher, abilitazione funzionale dei nuovi modi e diagnostica della richiesta. Le valvole manuali sono gestite dall'utente. |
| `hem_profili.jinja`, `hem_comfort.jinja` e `hem_sincronizzazione.jinja` | Orari, target per stagione e ambiente, Boost e adozione prudente del setpoint esterno nel ciclo seriale. |
| `hem_dissipazione.jinja` | Forzatura dei cinque fancoil, confronto con richiesta corrente e condizioni di riconsegna. |
| `ct_controller.yaml` | Dispatcher seriale. Ricontrollo degli interblocchi, registro persistente prima della scrittura fisica e attesa del riscontro. |
| `hem_diagnostica.yaml` e `hem_avvisi.yaml` | Stato attuale, feedback, ultimo rientro, supervisione del dispatcher e notifiche facoltative dei guasti persistenti. |
| `hem_bilancio.yaml` | Lettura del Recorder per consumo, importazione e costo importato per oggi e mese corrente. Tariffa e statistiche sono quelle di Energia nativa. |
| `hem_integrazioni.yaml` e `hem_hardware.jinja` | Adattatori di lettura opzionali e riscontro prudente della presenza. |

Il registro usa `entità|campo|valore;epoch;tentativo`. I record v4.6 di due campi sono ancora leggibili. Un riscontro coerente libera il registro anche dopo un timeout o un riavvio. Dopo tre tentativi ordinari, il registro resta bloccato fino a un riscontro o alla procedura manuale di manutenzione. L'intervallo minimo è 30 secondi. I rami di protezione termica e interblocco generatori conservano la possibilità di ripetizione mentre la condizione è presente. Un nuovo comando incompatibile sullo stesso attuatore resta sospeso. L'intervento in Manuale richiede verifica fisica e dei comandi tardivi.

## Presentazione

`hem_interfaccia.yaml` e la macro omonima espongono valori di sola lettura per Domotica Casa, le schede ambiente e il bilancio di rete. Il LED fancoil usa il feedback dell'uscita e distingue ON, OFF e stato ignoto. La scheda ambiente invoca `script.hem_boost` per attivazione e annullamento. Lo schema 2 rende autoritativi i parametri numerici del Boost, lo schema 3 aggiunge solo quattro target ridotti e la soglia d'avviso antigelo. Le scadenze restano negli helper rc.1. Dallo schema 6 l’allineamento usa Giorno e Notte individuali. Il dispatcher può adottare un setpoint Inim dopo un allineamento osservato nella stessa fascia. Il registro pendente e la stabilità del feedback bloccano l’adozione nelle transizioni.

La vista Centrale termica usa un pannello a tutta larghezza con due condizioni `screen` complementari. Da 1024 px CSS collega il Floorplan originale, sotto la soglia collega lo schema verticale tramite Picture Elements. In consultazione la card condizionale lascia scollegato il contenuto nascosto. Il modulo registrato nelle risorse Lovelace può essere precaricato dal frontend. Le frecce indicano il percorso idraulico e i LED mostrano il feedback logico.

Nel compatto i valori provengono dagli attributi di `sensor.hem_sinottico_termico`, in sola lettura. Il trattino con unità indica hardware non integrato o una stima priva delle sonde necessarie. N/D indica un dato atteso ma indisponibile. La mandata dei convettori non si ricava dalla sonda DAB. Il ritorno Daikin richiede una misura dedicata e il valore energetico del puffer da 300 L richiede tutte e tre le sonde. Casa include il segno e la direzione dello scambio, Energia usa l'istanza Power Flow Card Plus già installata. Si vedano [Picture Elements](https://www.home-assistant.io/dashboards/picture-elements/) e [Power Flow Card Plus](https://github.com/flixlix/power-flow-card-plus).

I pulsanti della plancia amministrativa passano per `hem_inim.inserisci`. Il servizio valida utente, programmazione e disponibilità. Accetta anche Disinserito dalla rc.8. Verifica poi scenario attivo e modi delle tre aree. La diagnosi del rifiuto resta nell’integrazione Inim. I permessi delle azioni native Inim vanno verificati separatamente.

## Proprietà delle uscite e failover

| Uscita | Inverno verificato con HA | HA fermo o comunicazione persa |
| --- | --- | --- |
| Wilo e gestione ACS | Logiche locali esistenti. HA osserva. | Conservano la regolazione locale nelle condizioni in cui sensori e logica locale sono disponibili. |
| Relè DAB | Dispatcher ordinario, scenario di protezione esistente da mantenere e verificare. | Possibile permanenza nell'ultimo stato. Verificare se lo scenario dipende da rete o cloud. |
| Consenso PDC e generale fan | Scritti dal dispatcher, feedback Inim. | Possibile permanenza nell'ultimo stato. Verificare l'autonomia realizzabile in SmartLeague. |
| Uscite individuali fan | Tastiere Inim in ordinario. Dispatcher in override persistente. | Le tastiere possono continuare gli eventi locali. Verificare gli effetti se HA si ferma durante l'override. |

Il watchdog interno misura l'avanzamento del ciclo quando la configurazione è esecutiva. La scadenza è indicativa e la UI si aggiorna con il ciclo e la rivalutazione temporale dei template HA. La supervisione non è disponibile a HA spento. Per il failover distribuito servono un ricevitore locale, una concessione di controllo con scadenza, un interblocco condiviso e una riconsegna dopo conferma delle uscite. Fino alla validazione nessuno script locale aggiunto dal progetto prende il controllo.

Il collaudo di failover deve distinguere arresto HA, rete locale persa, Internet/Onecta persi, sensore guasto e feedback tardivo. Per ogni prova registrare proprietario delle uscite, percorsi idraulici, riscontri disponibili, fallback effettivo e riconsegna. La perdita del cloud non va assimilata al guasto delle protezioni locali. Provare restart e ritorno rete anche durante un comando pendente in un ambiente di test, prima della prova supervisionata in impianto.

## Integrazioni opzionali

- `hem_hardware.jinja` accetta entità esistenti installate e verificate. Lasciare campi vuoti per hardware assente. Gli alias storici dei sensori puffer 300 L centro/basso e potenza PDC restano compatibili. Le nuove misure richiedono le unità previste. I contatori casa giorno/mese/anno attendono fonti in kWh già periodizzate. L'autoconsumo istantaneo è una stima valida per la topologia senza accumulo elettrico, con immissione ricavata dallo scambio.
- Stanzino usa entità separate per termostato Shelly e feedback uscita. Una volta mappato espone stato, temperatura, setpoint, modalità e richiesta in sola lettura. Resta escluso dalle decisioni, dagli aggregati e dalla verifica della dissipazione finché integrazione dei comandi, percorsi idraulici e comportamento del termostato non sono collaudati.
- Presenza usa Inim e il riscontro Person facoltativo e consensuale. Il profilo automatico Fuori casa richiede inserimento totale, assenza corroborata stabile per dieci minuti e nessun override Ospiti. Proximity può indicare il pre-rientro in sola lettura.
- Stato profilo NVR e gruppo Hue sono letture opzionali. Per l'NVR verificare profili, canali e ingresso allarme. Preferire il contatto diretto Inim–NVR se supportato, preservando la registrazione essenziale. Per i futuri carichi predisporre un elenco esplicito, prova di ripristino e verifica dell'effetto di guasto. Rete, HA, NVR, antifurto, protezioni e frigorifero sono esclusi.
- La regolazione estiva prende in carico i termostati Inim e usa il consenso locale solo dopo riscontro Onecta in cooling. Il dispatcher non ripete chiamate cloud. A fine guardia estiva spegne DAB prima di restituire i fancoil alle richieste correnti. Solo ACS e OFF mantengono le protezioni e sospendono il controllo ordinario. La soglia antigelo in HEM rileva la condizione con misura ambiente valida. Si vedano [collaudo e limiti della rc.4](STATO-RC4.md).

Per macro, azioni Lovelace e layout nativo si vedano [macro di Home Assistant](https://www.home-assistant.io/docs/templating/custom-templates/), [azioni delle plance](https://www.home-assistant.io/dashboards/actions/) e [viste a sezioni](https://www.home-assistant.io/dashboards/sections/).
