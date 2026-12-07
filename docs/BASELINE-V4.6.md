# Verifica della baseline sorgente v4.6

Analisi del commit `2a81822`, 7 dicembre 2026. Il collaudo notturno riportato dall'utente riguarda la conservazione del calore e la ripresa mattutina. I sorgenti sono un assemblaggio di versioni precedenti e la corrispondenza con HA installato resta da verificare. L'analisi copre package, plance, risorse Floorplan, test e istruzioni presenti nell'albero Git.

## Inventario e contratti

| Sorgente | Ruolo effettivo |
| --- | --- |
| `ct_controller.yaml` | Profili, domanda valida, guardia puffer, ownership, selezione DAB/PDC, dispatcher e diagnostica. Unica automazione HEM di comando fisico nei cinque package. |
| `ct_hardware.yaml` | Adattatore Shelly per relè e potenze. Consumo casa e surplus dipendono dai segni dello scambio, dalla misura FV e dalla topologia dei contatori. |
| `ct_ems.yaml` | Helper e inizializzazione precedente, misure termiche normalizzate e stime di accumulo. Il timeout heartbeat è un parametro senza watchdog operativo. |
| `ct_inim.yaml` | Cinque termostati, aggregati ambiente, consensi, uscite e diagnostica. I conteggi per dashboard e la validazione usata dal dispatcher hanno semantiche distinte. |
| `ct_daikin.yaml` | Dati Onecta e consenso Inim. I periodi energetici Onecta si sovrappongono. Consenso, compressore, circolatore e portata sono segnali distinti. |
| Plance RAW e Floorplan | Esempio integrato e viste estraibili con porzioni ripetute. Le risorse SVG/CSS rappresentano dati e scenari, con colori neutri fissi. |
| `shelly/` | Istruzioni di importazione. Script Wilo e configurazioni effettive degli scenari DAB e ACS da acquisire separatamente. |

Il dispatcher invia al massimo un comando fisico per ciclo, è in modalità `single` e rivaluta ogni 10 s. Scrive DAB, consenso PDC, consenso generale convettori, modalità/preset/setpoint dei cinque termostati e singole uscite durante override o ripristino. Wilo e ACS restano autonomi secondo il contesto impiantistico fornito. Circolatore PDC Inim, caldaia Inim e blocco GAS figurano come letture dell'adattatore, senza scritture del dispatcher. Inim controlla ordinariamente i fancoil tramite tastiere. Va verificata la concorrenza del DAB con regole Shelly, mantenendo lo scenario a 85 °C e le protezioni indipendenti.

## Parametri e comportamento

| Voce | Sorgente del valore | Note |
| --- | --- | --- |
| 32/30 °C DAB | Inizializzatori EMS e profili | Da fermo avvia da 32 °C, in marcia usa il puffer sopra 30 °C. |
| 120/300 s arresto DAB/PDC | Migrazione v4.6, in Manuale e con flag v4.6 non ON, scritti se il flag precedente v4.5 non è ON | Minimo helper 0 s, nessun `initial`. Un valore salvato a zero è valido e può essere mantenuto dalla migrazione. L'origine degli zeri riportati richiede lettura di helper, flag e storico installati. |
| 300/300 s PDC ON/OFF | Inizializzatore profili | Tempi sul consenso. La guardia e l'interblocco possono anticipare la rimozione del consenso. |
| 30/10 s commutazione | Inizializzatore profili | Da PDC OFF a DAB ON e da DAB OFF a PDC ON, a partire dal feedback del consenso o del relè. |
| 85/80 °C guardia | Migrazione v4.6 | Solo sonda alta puffer. Intervento 75–85 °C e rilascio 65–82 °C, con rilascio sotto intervento. |
| 23:00/05:00 | Inizializzatore EMS | Notte dalle 23:00 incluse alle 05:00 escluse. Gli orari sono modificabili. |

L'arresto ordinario parte dopo un periodo continuo di assenza di domanda valida. Il DAB richiede anche il tempo minimo dalla propria accensione pari al ritardo configurato. La PDC rispetta il minimo ON. Una nuova richiesta azzera la condizione usata dal timer. Se mancano dati e nessuna richiesta positiva è nota, il codice evita di inferire assenza di domanda. Una richiesta valida può ancora far scegliere la fonte con altri ambienti indisponibili. Il consenso generale viene riallineato quando entrambe le fonti risultano ferme.

In guardia, l'ownership persistente precede la forzatura. Dopo la rimozione del consenso PDC, il DAB attende il tempo configurato, poi seguono consenso convettori e uscite individuali. L'allineamento profilo è ammesso quando il carico richiesto è confermato logicamente. La vasca Klover alimenta la diagnostica primaria. A rilascio della guardia il controller confronta ogni uscita con la richiesta termostatica corrente, mantiene l'ownership con dati non validi o feedback fan/profilo pendenti e attende il profilo allineato. Ingresso–Sala e indipendenza di `hvac_action` richiedono riscontro fisico con uscite forzate e consenso generale OFF. Lo stato ON dell'uscita indica un feedback logico.

## Difetti e verifiche da riprodurre

1. **Storico esposto come stato corrente.** Le plance mostrano direttamente `input_text.ct_controller_ultimo_errore`. La v4.6 sorgente lo scrive sui timeout e mantiene il valore dopo il recupero. Il testo «Interblocco/dati non validi: Allineamento profilo» è assente dai sorgenti eseguibili. Verificare valore storico ripristinato, eventuali scrittori precedenti e RAW effettiva. I nuovi eventi v4.6 mostrano solo l'ora. Il sensore di profilo distingue attesa del carico, dati invalidi e allineamento e costituisce un ingresso per la futura diagnostica attiva.
2. **Registro dei comandi e concorrenza.** L'attesa è 8 s, il cooldown di 30 s è per lo stesso comando, senza limite totale dei tentativi. I feedback tardivi coerenti vengono riconciliati nei cicli successivi. L'avvio di un generatore è bloccato se quello opposto ha un comando pendente. Sullo stesso attuatore un comando diverso può invece sostituire la registrazione precedente. Riprodurre il caso di inversione con feedback tardivo, oltre a errore servizio, retry, riavvio e recupero selettivo.
3. **Regole ripetute.** Decisione energetica in due sensori e nel dispatcher, profili e abbinamenti fancoil in più template, mappa retry ripetuta. La lettura dello stato profilo per rilasciare l'override avviene tramite un sensore derivato. Rendere esplicita la coerenza temporale fra profilo, richiesta e conferme prima di consolidare le copie. I controlli finali del dispatcher vanno preservati e collaudati sui cambi di stato tra decisione e invio.
4. **Inizializzazioni sovrapposte.** EMS, profili e migrazione v4.6 sono tre procedure distinte. EMS e profili scrivono entrambi 32/30 °C e il setpoint notte. L'inizializzatore EMS è nuovamente invocabile e riscrive anche gli orari. La migrazione v4.6 toglie la conferma invernale. Prevedere una procedura visibile con schema, passi ripetibili e tutela dei valori già salvati. Verificare i consumatori live prima di ritirare helper o script.
5. **UI e residui.** L'ID automazione `ct_controller_test_v44` identifica il dispatcher operativo e va preservato per compatibilità. Floorplan contiene etichette residue per Simulazione e Automatico test. Le plance mostrano manutenzione e conferma idraulica nelle normali viste EMS. La risorsa della card, la versione HA/Floorplan, le richieste effettive e gli errori WebKit restano da acquisire. La configurazione usa percorsi assoluti `/local` con query di versione; questo dato da solo non identifica la causa su iPhone.

## Esito delle verifiche offline

- Suite originaria su copia temporanea dei sorgenti, con PyYAML 6.0.3 e Jinja2 3.1.6. Passati 51 casi e compilati 234 template. La suite rende template isolati con stati simulati e non esegue automazioni Home Assistant.
- Parsing dei 10 YAML con PyYAML. SVG leggibile come XML, nessun ID duplicato e ogni target singolo `element` delle regole Floorplan presente nell'SVG.
- Da aggiungere regressioni ai confini esatti delle 23:00/05:00, ai due timer con richiesta rientrante, al ripristino dopo riavvio, a feedback tardivi e inversioni, al rilascio del profilo e ai modi non convalidati.
- Schema HA, registri e tempi effettivi, rete, hardware e frontend desktop/iOS restano da verificare. Il sorgente e la suite esistente documentano il comportamento atteso per l'Inverno.

Sequenza e criteri per gli interventi successivi in [ROADMAP.md](ROADMAP.md).
