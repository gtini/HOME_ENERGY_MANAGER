# Stato e collaudo di HEM 5.0.0-rc.4

| Funzione | Stato | Riscontro |
| --- | --- | --- |
| Inverno | Implementata, baseline collaudata nella notte 6–7 dicembre | Soglie, tempi e strategia invernali conservati. Ripetere il collaudo con i nuovi package. |
| Sinottico compatto e Termostati | Implementati e approvati su HA nella rc.3 | Vista Climatizzazione identica. Nel desktop rimossa solo la falsa giunzione alla curva. |
| Domotica Casa, Sicurezza ed Energia | Implementate, da collaudare su HA | Quattro sezioni adattive in Home, LED dai feedback, flussi condivisi, selezione del periodo su Energia. La voce Domotica Casa è già attiva nel menu HA. |
| Bilancio e costo | Implementati, da collaudare in plancia | Su HA 2026.12.0 verificati metadati e risposta dal Recorder. Il contatore di esportazione Energia è stato corretto e verificato dopo il salvataggio. |
| Diagnostica e ripristino comunicazioni | Implementati, da collaudare in impianto | Riscontri pendenti persistenti, riconciliazione tardiva, storico e supervisione interna. |
| Notifiche smartphone | Implementate, da collaudare con destinatario reale | Abilitazione volontaria ed entità notifica esistente. Avvisi prioritari dopo 60 s, operativi e rientro dopo 180 s. Un avviso invariato non riparte. |
| Fuori casa e Vacanza | Implementate, da collaudare | Target stagionali, ritorno agli orari Casa, precedenza di Ospiti e Vacanza esplicita, annullamento Boost. Verificare anche la perdita del segnale di presenza. |
| Estate e Boost estivo | Implementati, da collaudare | Richieste cooling, DAB riservato alla guardia, interblocchi e riconsegna. Sblocco dedicato al collaudo feedback Inim e raffrescamento. |
| Solo ACS e OFF | Standby implementato, da collaudare | Consensi climatici ordinari OFF, guardia puffer prioritaria, autonomia Wilo e ACS e protezioni locali. Abilitazione previa convalida dell'antigelo autonomo con consensi climatici OFF. |
| Antigelo configurabile | Avviso implementato, intervento HEM non implementato | La soglia ambiente abilita il rilevamento e l'avviso. Il preset antigelo Inim ha un valore fisso. Un intervento ambientale HEM richiede una fonte calda con consenso locale e riscontro indipendente verificati. |
| Scenari Inim manuali | Inserimenti disponibili in plancia opzionale; disinserimento alla tastiera | Scenari verificati sull'istanza. L'integrazione disinserisce con il codice memorizzato. La tastiera mantiene il proprio controllo di accesso. |
| Pre-rientro | Predisposto | Proximity opzionale, raggio e valori validi, uso in sola lettura. |
| Stanzino e sonde o misuratori futuri | In attesa di hardware e mappatura | Esclusi da domanda, aggregati e anomalie. La plancia distingue hardware assente e dato atteso indisponibile. |
| NVR, Hue e gestione carichi | Predisposti | Adattatori in lettura. Servono entità e modalità di integrazione verificate. |
| Failover distribuito | Predisposto, presa di controllo non implementata | L'heartbeat interno è operativo in HA. Il passaggio al controllo locale richiede dispositivi e interblocchi autonomi. |

Verifiche del candidato. Suite offline riportata in [test-controller.txt](../home-assistant/test-controller.txt). Anteprima della Home in Chromium a 400, 900 e 1680 px, nei temi chiaro e scuro, con stati simulati e la versione installata di Power Flow Card Plus. In HA verificati sorgenti di Energia, statistiche del Recorder, compatibilità esposta dalle integrazioni e nome della voce nel menu. Configurazione completa, frontend iOS e attuatori della rc.4 sono da verificare in messa in servizio.

## Stagioni e passaggio controllato

In Impostazioni la richiesta utente è separata dalla stagione del dispatcher, che seleziona la regolazione software. La posizione delle valvole del puffer 200 L è gestita dall'utente. HEM non richiede conferme della posizione. L'helper `input_boolean.ct_controller_inverno_verificato` conserva identificativo e valore e riguarda la mappatura e i feedback Inim invernali.

L'utente ha confermato l'idraulica invernale ed estiva, il percorso dal puffer 300 L ai fancoil tramite DAB e ritorno con valvole in Estate e Daikin senza consenso, oltre a condensa e antigelo. Restano da verificare la mandata durante il raffrescamento, l'effetto del consenso OFF sulle protezioni, la corrispondenza fisica Ingresso–Sala, la portata durante dissipazione e la stabilità di `hvac_action` quando il singolo relè è forzato o il consenso generale è OFF.

1. Prima di cambiare la stagione software, mettere EMS in Manuale. Verificare assenza di dissipazione, override concluso, comandi pendenti riconciliati, DAB e consenso PDC confermati OFF. Il Manuale interrompe nuovi comandi dell'EMS e lascia applicate le logiche locali.
2. Durante il collaudo di Estate, in Strumenti per sviluppatori → Azioni, l'operatore può invocare una sola volta `daikin_onecta.set_operation_mode` su `climate.balcone_pdc_altherma_acqua_in_uscita` con `operation_mode: cooling`. Per rientrare alla modalità invernale il valore è `heating`. Controllare il riscontro `cool` o `heat` sull'entità clima. Il consenso ordinario resta sul relè Inim.
3. Per la prova supervisionata in Estate impostare richiesta e stagione dispatcher su Estate e abilitare la convalida Estate per la prova. Tornare in Automatico con un operatore presente. Controllare i cinque termostati, il riscontro Daikin, la temperatura di mandata e il DAB OFF durante la normale richiesta di raffrescamento. Provare una richiesta e la sua ripresa durante il timer di arresto. Usare simulazione fuori produzione o procedura supervisionata per la guardia, senza scaldare il puffer per provocare l'intervento.
4. Per la prova Solo ACS o OFF scegliere la stagione dispatcher Solo ACS e la richiesta corrispondente. Convalidare il comportamento con consensi climatici OFF prima di lasciare abilitata la convalida Solo ACS/OFF. Verificare continuità dell'ACS, Wilo, guardia puffer e protezione antigelo locale. La soglia `hem_antigelo` produce un avviso in OFF e non modifica il preset Inim.
5. Se una prova fallisce, tornare in Manuale, verificare gli stati fisici e rimuovere l'abilitazione del modo in prova. Per rientrare in Inverno scegliere stagione e richiesta Inverno, verificare Daikin, consensi, registro e protezioni, quindi ripristinare Automatico. Per il rollback di codice seguire [LEGGIMI](../home-assistant/LEGGIMI.txt).

## Energia, luci e notifiche

La Home usa variazioni del Recorder da mezzanotte locale e dal primo del mese. La selezione storica resta confinata alla vista Energia. Il consumo casa è `prelievo + produzione FV - immissione` solo con tutti i dati e un bilancio coerente per l'impianto senza accumulo. La vista Energia mostra prelievo, immissione, produzione e bilancio, quota di FV autoconsumata e copertura FV del consumo. Lo storico del costo d'acquisto è quello registrato da Home Assistant, inclusa la tariffa applicata all'epoca. Quote fisse e compensazioni restano distinte. La Home mostra un trattino in assenza del dato. Controllare il primo intervallo dopo la migrazione e i passaggi a mezzanotte e inizio mese. [Schede Energia di Home Assistant](https://www.home-assistant.io/dashboards/energy/)

Verificare sotto supervisione Sala e Cucina, inclusa un'eventuale riaccensione da simulazione presenza Inim. I pulsanti comandano i due switch esistenti e la centrale continua a gestire gli eventi locali. Per le notifiche selezionare un'entità `notify.*` esistente in Strumenti per sviluppatori → Stati, configurarla in Diagnostica e abilitare Notifiche HEM. Provare consegna e rientro in ambiente di test, con destinatario autorizzato.

## Plancia amministratori Inim

Copiare facoltativamente `home-assistant/opzionali/plancia-inim-admin.yaml` in `/config/plancia-inim-admin.yaml`. Integrare questa voce nell'eventuale blocco `lovelace` esistente di `configuration.yaml`. [Configurazione plance YAML](https://www.home-assistant.io/dashboards/dashboards/)

```yaml
lovelace:
  dashboards:
    hem-scenari-admin:
      mode: yaml
      filename: plancia-inim-admin.yaml
      title: Scenari Inim
      icon: mdi:shield-key-outline
      require_admin: true
```

Dopo controllo e riavvio verificare accesso e azioni con un amministratore e un profilo familiare. La dashboard offre `Ins. Totale` e `Ins. Notte` con conferma; il disinserimento resta alla tastiera. Il blocco GAS resta escluso. `require_admin` protegge la dashboard. Oltre a questa impostazione vanno verificati i permessi alle singole entità di HA.

## Dati necessari per il failover distribuito

- **Shelly Wilo e DAB** — modello, generazione e firmware, associazione delle uscite senza indirizzi o segreti, impostazione del relè dopo riavvio, export dello script Wilo e definizione dello scenario DAB oltre soglia. Individuare la sonda e l'evento che azionano realmente lo scenario, la sua esecuzione locale o cloud, e la disponibilità di callback di stato e timer locali.
- **Inim e SmartLeague** — associazione effettiva di consenso PDC, consenso generale e uscite fancoil, eventi che li pilotano, comportamento al riavvio, disponibilità di ingressi e uscite di riscontro per l'interblocco locale e comportamento delle tastiere durante forzatura. Verificare con configurazioni prive di PIN e credenziali.
- **Proprietà e prove** — individuare quale dispositivo può osservare DAB e PDC, rilevare perdita dell'heartbeat e revocare localmente il consenso opposto. Con rientro HA, acquisire stati reali e comandi pendenti prima di cedere il controllo. Provare HA fermo, rete locale assente, Internet assente, dispositivo isolato, sensore guasto, riavvio e feedback tardivo, inclusa una transizione durante override. Conservare lo scenario DAB esistente finché il suo sostituto e gli interblocchi non siano provati.
