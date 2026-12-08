# Home Energy Manager 5.0.0-rc.6

## Fuori casa con surplus fotovoltaico

Il profilo rilevato automaticamente da Inim usa i setpoint **Giorno** già configurati per ciascuna stanza quando l'EMS è in Automatico, la stagione è confermata, il consenso PDC è ON, la Daikin riporta la modalità coerente e il DAB è OFF. L'eccezione richiede assenza di guardia puffer e di override fancoil e un surplus reale superiore alla soglia regolabile. La soglia è in **Domotica Casa → Impostazioni → Profili e orari**, si esprime in watt ed è inizialmente **1.000 W**.

Il profilo appare come **Fuori casa · Giorno FV**. L'occupazione continua a risultare Fuori casa e il Boost resta sospeso. Alla soglia o sotto, se il surplus è indisponibile o se viene meno il consenso PDC, tornano i setpoint ridotti. L'eccezione vale sia in Inverno sia in Estate convalidata. La selezione manuale Assente e il profilo Vacanza mantengono le proprie temperature. Il consenso cablato e la modalità riportata identificano il circuito PDC in servizio. Il riscontro diretto del compressore è indisponibile.

## Installazione e rollback da rc.5

1. Salvare i file e il RAW correnti. Scegliere una finestra supervisionata con impianto termicamente stabile, guardia e override spenti e nessun riscontro pendente. Mettere l'EMS in Manuale.
2. Sostituire in `/config/packages` i file `ct_controller.yaml`, `hem_fotovoltaico.yaml`, `hem_manutenzione.yaml`, `hem_occupazione.yaml`.
3. Sostituire in `/config/custom_templates` i file `hem_comfort.jinja`, `hem_curva_fv.jinja`, `hem_onecta.jinja`, `hem_stagione.jinja`.
4. Verificare la configurazione sul server e riavviare. In Manuale eseguire `script.hem_configura` per passare allo schema 5. La migrazione da schema 4 imposta soltanto la nuova soglia. Restano i valori configurati di comfort, FV e curva Daikin. Importare `plancia-hem.yaml` nel RAW di Domotica Casa e ripristinare Automatico dopo la verifica.
5. Con Fuori casa automatico attivo confrontare il profilo, il consenso e il surplus. Sopra soglia con PDC confermata attendere il normale allineamento dei termostati. Verificare il ritorno al ridotto quando la lettura torna alla soglia o sotto. Provare le condizioni di guasto o dissipazione con i test offline, senza forzare misure in produzione.
6. Per tornare alla rc.5, in Manuale ripristinare gli otto file, il RAW e lo schema 4, quindi verificare e riavviare. Conservare il valore della nuova soglia nel backup se personalizzato.
