# Home Energy Manager 5.0.0-rc.5

## Priorità fotovoltaica

In Inverno, quando c'è domanda termostatica valida, la priorità FV preferisce la PDC e conserva l'accumulo per dopo. L'ordine resta guardia puffer e interblocchi, priorità FV, puffer utile, PDC ordinaria. A misura FV indisponibile la scelta torna ordinaria. Dopo un riavvio ripartono le permanenze non completate. Una preferenza già acquisita si mantiene solo con dati validi e parametri coerenti.

| Parametro in Advanced | Valore iniziale |
| --- | ---: |
| Strategia | Produzione FV |
| Soglia e permanenza di attivazione | 1000 W, 120 s |
| Soglia e permanenza di rilascio | 400 W, 600 s |
| Assorbimento PDC stimato | 1000 W |

Con Surplus FV l'ingresso usa la sola immissione in rete effettiva. Dopo l'acquisizione, con consenso locale PDC confermato, la verifica di mantenimento somma la misura PDC o la stima configurata allo scambio firmato. Il valore è limitato alla produzione rilevata. Il consenso è una condizione per applicare la stima. Il consumo reale della PDC richiede un misuratore. In Estate il DAB resta riservato alla dissipazione.

## Curva climatica fotovoltaica

| Parametro in Advanced | Valore iniziale |
| --- | ---: |
| Surplus per attivazione e permanenza | 1000 W, 300 s |
| Surplus per rilascio e permanenza | 400 W, 600 s |
| Intervallo minimo fra scritture | 600 s |
| Offset ordinario / FV Inverno | −9 / 0 °C |
| Offset ordinario / FV Estate | 0 / −5 °C |

La curva usa il surplus reale e il numero Onecta dedicato. L'installazione in Inverno espone −10…+10 °C con passo di 1 °C e confermava −9 °C prima del rilascio. Il controllo verifica stagione, domanda, consenso locale, protezioni, offset corrente, modalità climatica, range e passo prima della scrittura. In raffrescamento a mandata fissa, o quando Onecta non espone l'offset della modalità, la curva FV rimane sospesa. I limiti mandata 45 °C/7 °C restano in Daikin.

Il registro conserva offset ordinario, stagione originaria, tentativi e comando. Una perdita FV o la fine del controllo richiede il ripristino quando disponibile. Con Onecta assente il registro attende un riscontro o la riconnessione. Il dispatcher Onecta è seriale e separato dal ciclo dei relè. Dopo un ripristino la curva si riarma al prossimo ciclo di consenso PDC, così il surplus che ritorna per effetto della riduzione di carico non provoca un nuovo aumento. In Manuale le scritture sono sospese. La messa in servizio parte dall'offset ordinario corrispondente al valore già configurato.

## Presenza, sicurezza e modalità

- In Profili di occupazione, configurare le temperature Fuori casa e Vacanza, poi abilitare i profili ridotti e Fuori casa automatico dopo verifica dei feedback termostatici. Per usare il solo Inim abilitare anche l'opzione senza GPS. Richiede stato inserito Totale e scenario Totale confermato per il ritardo impostato, inizialmente 600 s. Con la modalità GPS si richiede anche il riscontro Person configurato. Notte, Ospiti, segnali sconosciuti e una Vacanza esplicita impediscono il cambio automatico. Il pre-rientro resta una lettura opzionale con raggio configurabile.
- L'istanza espone i pulsanti Inim per Totale, Notte e Disinserito. Per inserire con conferma da HA resta disponibile la [plancia amministrativa opzionale](STATO-RC4.md). Il componente installato disinserisce usando il codice memorizzato. Per disinserire usare InimHome o la tastiera fisica.
- La commutazione Onecta automatica ha un'abilitazione separata e resta disattivata fino al collaudo funzionale di Estate. Opera sulla stagione confermata con generatori OFF e registro offset libero. Invia una richiesta e attende il riscontro riportato; in caso di esito inconclusivo mantiene la transizione in diagnostica per verifica operatore. Il consenso ordinario resta Inim. Boost estivo e allineamento termostati restano disponibili nel percorso Estate. Solo ACS e OFF conservano le protezioni autonome, previa convalida. La funzione antigelo HEM è un avviso ambientale.
- Le notifiche usano il destinatario HA già configurabile e possono segnalare anche un ripristino offset bloccato. Stanzino, nuovi sensori, Hue e failover distribuito restano rinviati.

## Installazione diretta da rc.4 e rollback

1. Salvare i file sostituiti e il RAW, usare una finestra termicamente stabile con guardia e override spenti e nessun riscontro pendente. Mettere l'EMS in Manuale.
2. In `packages` sostituire `ct_controller.yaml`, `hem_interfaccia.yaml`, `hem_manutenzione.yaml`, `hem_occupazione.yaml`. Aggiungere `hem_fotovoltaico.yaml` e `hem_diagnostica_fv.yaml`.
3. In `custom_templates` sostituire `hem_avvisi.jinja`, `hem_comfort.jinja`, `hem_energia.jinja`, `hem_stagione.jinja`. Aggiungere `hem_fotovoltaico.jinja`, `hem_curva_fv.jinja` e `hem_onecta.jinja`. Le risorse grafiche già installate restano utilizzabili.
4. Verificare la configurazione sul server e riavviare. In Manuale eseguire `script.hem_configura` e controllare schema 4. Importare `plancia-hem.yaml` nel RAW di Domotica Casa. Verificare parametri, profilo precedente, letture FV, offset, guardia e interblocchi. Abilitare in Advanced priorità FV in Produzione e curva FV, quindi ripristinare Automatico. Verificare le decisioni in esercizio, senza simulare misure o forzare relè in produzione.
5. Con sole, controllare domanda, permanenze, scelta con puffer utile e ritorno ordinario. La curva va verificata in una finestra di vero surplus per il tempo richiesto. Provare cambio stagione, perdita telemetria, rilascio, riavvio e indisponibilità Onecta in simulazione o in condizioni supervisionate. Una lettura del consenso non prova il funzionamento del compressore.
6. Per tornare alla rc.4 disabilitare entrambe le funzioni FV e attendere in Automatico il ripristino dell'offset ordinario confermato, se la curva aveva preso in carico l'offset. Passare in Manuale, ripristinare file e RAW, rimuovere i nuovi package e le macro aggiunte e riportare lo schema a 3. Verificare e riavviare. I file e i registri restano nel backup, senza cancellazione dello storico.

Per le installazioni da v4.6 o precedenti a rc.4, seguire prima la [migrazione precedente](../home-assistant/LEGGIMI.txt).
