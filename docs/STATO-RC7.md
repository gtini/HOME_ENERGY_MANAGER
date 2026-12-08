# Termostati e scenari Inim in HEM 5.0.0-rc.7

## Climatizzazione

- In Automatico, Casa e Notte salvano una modifica esterna nel solo helper Giorno o Notte dell’ambiente e della stagione effettiva. La tastiera e il controllo nativo `climate` usano lo stesso riscontro Inim. Le modifiche in Impostazioni interessano direttamente il parametro selezionato. Fuori casa e Vacanza conservano i setpoint globali.
- La sincronizzazione inizia dopo l’allineamento della stanza al target e 30 secondi di osservazione stabile. Dopo la chiusura del registro di un comando HEM attende almeno 70 secondi, a fronte dei 60 secondi del polling Inim installato. Con feedback pendente il registro continua a distinguere comando e riscontro anche dopo il timeout. Il Profile Manager e le scritture climatiche passano per il dispatcher seriale.
- Alle 23:00 e alle 05:00, o agli orari impostati, la nuova fascia richiede un nuovo allineamento osservato. Boost, Fuori casa, Vacanza, Solo ACS, OFF, stagione incoerente e dissipazione impediscono l’adozione. Anche la riconnessione, il ripristino dopo riavvio e un cambio di modalità o preset richiedono un nuovo allineamento. In caso di ambiguità HEM conserva l’helper e annota l’ultimo episodio in Impostazioni → Diagnostica → Advanced.
- La temperatura e il setpoint delle cinque schede Inim aprono il pannello nativo HA. Il pannello nativo espone anche modo e preset. In Automatico HEM li riallinea alla stagione e al preset manuale quando gli interblocchi consentono di intervenire. Durante Manuale restano sotto controllo locale. Boost e LED fancoil mantengono le azioni e i riscontri precedenti.
- I parametri HEM mantengono i limiti di comfort esistenti e il passo di 0,5 °C. Un valore fuori dai limiti del relativo helper, o incompatibile con il passo, resta da riallineare. Ripostiglio usa gli helper `stanzino` e resta privo di comandi e di contributi alle richieste finché manca il dispositivo collaudato.
- Una variazione osservata è inferita dal riscontro del termostato. L’integrazione non espone l’origine della variazione fisica. Un’eco senza identificativo che arrivi dopo una lunga interruzione senza perdita di disponibilità visibile può quindi risultare indistinguibile da una nuova azione. Più variazioni tra due letture vengono viste come l’ultimo valore pervenuto.

## Programmazione Inim verificata in lettura

L’integrazione installata è Inim SmartLiving Alarm `0.5.0a2` su HA Core `2026.12.1`. I tre pulsanti, il sensore scenario e i selettori delle aree 1 e 2 risultano registrati e abilitati. La configurazione importata da SmartLeague ha questi effetti.

| Pulsante | Scenario | Tapparelle | Sens. Casa | Perimetrale |
| --- | --- | --- | --- | --- |
| `button.inim_smartliving_scenario_0` | Ins. Totale | Totale | Totale | Totale |
| `button.inim_smartliving_scenario_1` | Ins. Notte | Totale | Disinserita | Totale |
| `button.inim_smartliving_scenario_2` | Disinserito | Disinserita | Disinserita | Disinserita |

Totale e Notte hanno zero uscite associate. Il componente HEM verifica nomi, modi e uscita dalla configurazione importata, e controlla che Inim rifiuti le zone non pronte. In caso di riprogrammazione rileggere la centrale dall’integrazione e verificare la corrispondenza prima del collaudo. Il coordinatore Inim fornisce il feedback di Perimetrale anche senza il selettore dell’area 3. Se manca un riscontro valido il servizio rifiuta l’azione. Dopo il comando la conferma richiede l’indice scenario e i tre modi attesi. I rifiuti Inim compaiono nel risultato dell’azione e, quando emessa dall’integrazione, nella notifica con il motivo. Dopo 30 secondi senza conferma HEM segnala la mancata verifica, senza ripetere il comando.

Il servizio HEM accetta Totale e Notte da amministratori HA autenticati. Il percorso `alarm_control_panel.alarm_disarm` dell’integrazione ignora l’argomento `code` e usa il codice già configurato. Anche il pulsante Disinserito, spegnimento degli switch area, opzione Disinserita dei selettori e azioni native `inim_smartliving_alarm.activate_scenario` e `inim_smartliving_alarm.arm_area` sono percorsi di comando da verificare a livello di accesso HA. Un utente con accesso a queste azioni può aggirare la plancia HEM. Prima di permettere l’accesso ad account non fidati occorre verificare e circoscrivere i percorsi nativi lato backend. Le plance HEM prevedono InimHome o tastiera per il disinserimento. Nessun PIN è richiesto o raccolto da HEM.

## Diagnosi del primo tentativo di installazione

Il pulsante **Controlla la configurazione** degli strumenti YAML interroga `/api/config/core/check_config` nel Core già avviato. La risposta mostrava l’avviso `Integration error: hem_inim - Integration 'hem_inim' not found.` e indicava che la configurazione non impediva l’avvio. Il registro grezzo Core consultabile dopo il rollback non conteneva una traccia aggiuntiva relativa a `hem_inim`. Il precedente controllo non è stato eseguito da Supervisor.

In Core 2026.12.1 la scansione delle integrazioni personalizzate è memorizzata in `DATA_CUSTOM_COMPONENTS`. In laboratorio, aggiungendo i medesimi tre file dopo la prima scansione, il controllo nella stessa istanza ha riprodotto esattamente l’avviso. In un processo nuovo, Core 2026.12.1 ha riconosciuto il manifest `hem_inim` 0.1.0, importato il componente con la dipendenza Inim reale e registrato `hem_inim.inserisci`. Il comando `python -m homeassistant --script check_config --fail-on-warnings` è riuscito sia sulla configurazione minima sia su package, macro e dichiarazione della plancia amministrativa RC7. Il laboratorio non aveva config entry Inim o collegamenti con la centrale. La logica RC7 e il loader restano quelli verificati.

`ha core check` usa il Supervisor per eseguire lo stesso script in un container temporaneo, con la configurazione montata in `/config`. La condivisione SMB `//homeassistant.local/config` è montata sul Mac in `/Volumes/config`. Usare un controllo a processo nuovo prima di riavviare se il Core corrente non vede un componente appena copiato.

Riferimenti [loader di Core 2026.12.1](https://github.com/home-assistant/core/blob/2026.12.1/homeassistant/loader.py), [controllo dalla UI](https://github.com/home-assistant/core/blob/2026.12.1/homeassistant/components/config/core.py), [controllo del Supervisor](https://github.com/home-assistant/supervisor/blob/main/supervisor/homeassistant/core.py) e [montaggio della configurazione nel container di controllo](https://github.com/home-assistant/supervisor/blob/main/supervisor/docker/homeassistant.py).

## Trasferimento e migrazione dalla rc.6

1. Salvare backup HA, file sotto elencati e RAW della plancia. Passare in Manuale in una finestra supervisionata, senza guardia attiva o riconsegna in corso. Prendere nota dei due valori effettivi di `input_number.ct_setpoint_notte` e `input_number.ct_estate_notte`, dello schema e della stagione.
2. Nella prima fase trasferire esclusivamente `custom_components/hem_inim/` in `/config/custom_components/`. Conservare per intero la configurazione, i package e la plancia RC6. Eseguire `ha core check` dal terminale HA e riavviare Core solo con controllo riuscito. Al ritorno verificare nei registri del nuovo avvio che il loader abbia trovato `hem_inim` e che la RC6 sia operativa. In questa fase il servizio HEM non è ancora attivo.
3. Nella seconda fase trasferire manualmente i quattro package `ct_controller.yaml`, `hem_comfort.yaml`, `hem_fotovoltaico.yaml` e `hem_manutenzione.yaml` in `/config/packages/`. Trasferire `hem_comfort.jinja`, `hem_curva_fv.jinja`, `hem_mappa.jinja`, `hem_onecta.jinja`, `hem_profili.jinja`, `hem_sincronizzazione.jinja` e `hem_stagione.jinja` in `/config/custom_templates/`.
4. Per gli inserimenti, copiare `opzionali/plancia-inim-admin.yaml` in `/config/opzionali/`. Aggiungere `hem_inim:` e integrare la nuova plancia nella sezione Lovelace esistente, conservando dichiarazioni e risorse già presenti.

   ```yaml
   hem_inim:

   lovelace:
     dashboards:
       hem-inim:
         mode: yaml
         title: Inserimenti Inim
         icon: mdi:shield-key-outline
         require_admin: true
         show_in_sidebar: false
         filename: opzionali/plancia-inim-admin.yaml
   ```

5. Ripetere `ha core check` e riavviare Core con controllo riuscito. In Strumenti → Azioni, verificare che esista `hem_inim.inserisci` senza eseguirla. In Advanced, eseguire **Migra impostazioni** una volta. I 12 helper Notte vengono valorizzati dai due globali, senza toccare i valori Giorno preesistenti. I due nuovi Giorno del Ripostiglio partono dai riferimenti globali Notte, con minimo Giorno di 15 °C in Inverno. Verificare che `input_text.hem_schema` sia `6` e confrontare tutte le copie con i valori annotati. Se la copia si interrompe prima dello schema 6, rilanciarla prima di personalizzare i nuovi helper.
6. Nel RAW Domotica Casa integrare le azioni `more-info` nelle due etichette temperatura e setpoint delle cinque schede Inim, i due gruppi stagionali in Impostazioni, la rimozione dei globali Notte da Profili, e la riga dell’ultimo setpoint dubbio in Diagnostica. In Sicurezza puntare **Inserimenti Inim** a `/hem-inim/scenari` se la plancia amministrativa è stata registrata, quindi rimuovere la vecchia sottovista `scenari-inim`. Salvare il RAW e ricaricare il frontend. Per plancia YAML usare le stesse sezioni da `plancia-hem.yaml`. Home, Energia, sinottico e il resto della struttura personalizzata si conservano nel RAW dell’impianto.

## Prove supervisionate

- Controllare RAW desktop e mobile, temi chiaro e scuro, gauge nativo, Boost indipendente e LED sul solo riscontro relè. Confermare che Ripostiglio resti disabilitato e assente dalle richieste. Selezionare Domotica Casa come plancia predefinita dalle preferenze native HA.
- In Inverno stabile, adottare un cambio dalla tastiera e uno da `climate.set_temperature`. Ripetere durante Giorno e Notte e dopo riavvio o perdita e recupero Inim. Controllare i soli helper attesi e l’assenza di riscrittura al ciclo seguente. Provare cambio fascia, helper inattivo, Boost e riconsegna dissipazione. Verificare che una modifica di modo o preset si riallinei senza cambiare il target memorizzato. Ripetere in Estate dopo il collaudo stagionale, con valvole posizionate dall’utente e verifiche Daikin previste. Conservare un percorso di rollback pronto.
- Come amministratore e utente ordinario verificare accesso alla plancia e rifiuto lato servizio con ambiente isolato o centrale simulata. Autorizzare separatamente le prove fisiche. Per Totale e Notte registrare l’indice attivo e le tre aree, comprese Perimetrale e l’esclusione di Sens. Casa in Notte. Provare una zona non pronta, il rifiuto e le notifiche, poi ripetere con zona ripristinata. Verificare i percorsi nativi di disinserimento in ambiente isolato.
- I test del repository eseguono template e simulazioni del servizio. Il controllo Core, il frontend renderizzato e i comandi alla centrale richiedono collaudo sull’impianto.

## Rollback

In Manuale, con guardia e override spenti, ripristinare i file e il RAW rc.6. Rimuovere la dichiarazione `hem_inim` e la registrazione della plancia aggiunta se si ripristinano i percorsi precedenti. Conservare una copia dei 24 setpoint personalizzati prima di rimuovere le nuove definizioni. Una volta verificata la presenza dei globali originali e degli helper rc.6, riportare `input_text.hem_schema` a `5`, controllare lo schema HA, riavviare Core e verificare i riscontri prima di tornare in Automatico. Per reinstallare la rc.7 dopo un rollback, ripristinare dal backup i valori individuali già personalizzati prima di riattivare lo schema 6.

Riferimenti HA per i controlli [Picture Elements](https://www.home-assistant.io/dashboards/picture-elements/), le [azioni Lovelace](https://www.home-assistant.io/dashboards/actions/) e i [permessi delle azioni](https://contributors.home-assistant.io/core/internals/permissions/).

## File modificati o aggiunti

- Radice: `VERSION`, `CHANGELOG.md`, `README.md`.
- `docs/`: `ARCHITETTURA.md`, `STATO-RC7.md`.
- `home-assistant/`: `LEGGIMI.txt`, `plancia-hem.yaml`, `test_controller.py`, `test-controller.txt`, `test_inim.py`.
- `home-assistant/packages/`: `ct_controller.yaml`, `hem_comfort.yaml`, `hem_fotovoltaico.yaml`, `hem_manutenzione.yaml`.
- `home-assistant/custom_templates/`: `hem_comfort.jinja`, `hem_curva_fv.jinja`, `hem_mappa.jinja`, `hem_onecta.jinja`, `hem_profili.jinja`, `hem_sincronizzazione.jinja`, `hem_stagione.jinja`.
- `home-assistant/custom_components/hem_inim/`: `__init__.py`, `manifest.json`, `services.yaml`.
- `home-assistant/opzionali/`: `plancia-inim-admin.yaml`.
