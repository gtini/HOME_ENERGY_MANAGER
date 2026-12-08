# Disinserimento Inim in HEM 5.0.0-rc.8

La plancia amministrativa permette di attivare Totale, Notte o Disinserito. Per ogni azione è richiesta una conferma e il backend verifica che il chiamante sia un amministratore autenticato. Per Disinserito si usa lo scenario Inim con indice 2 e si verificano l’indice attivo e lo stato disinserito di Tapparelle, Sens. Casa e Perimetrale. Un allarme attivo o una zona aperta non blocca il disinserimento richiesto da HEM. Il rifiuto della centrale o la mancata conferma vengono segnalati senza ripetere il comando.

Inim usa il codice già configurato nell’integrazione. La conferma è una protezione contro un tocco involontario. Il PIN si può digitare sulla tastiera fisica. Il controllo amministrativo HEM si applica al nuovo pulsante e al suo servizio. Gli eventuali accessi ai comandi nativi dell’integrazione si gestiscono separatamente.

## Aggiornamento dalla rc.7

1. Salvare i quattro file indicati sotto. In una finestra supervisionata e con impianto stabile, passare EMS in Manuale.
2. Sostituire `__init__.py`, `manifest.json` e `services.yaml` in `/config/custom_components/hem_inim/`. Sostituire `/config/opzionali/plancia-inim-admin.yaml`. La plancia Domotica Casa usa il collegamento già attivo, con la stessa URL.
3. Eseguire `ha core check` via Supervisor e riavviare Core. Aprire la plancia Inim e controllare la presenza delle tre azioni. La rc.8 usa lo schema 6 e non richiede una migrazione. Verificare i riscontri EMS prima di tornare in Automatico.
4. Per il collaudo supervisionato, dopo Totale o Notte selezionare Disinserito e verificare lo scenario attivo e tutte e tre le aree. Tenere disponibile la tastiera fisica.

Per tornare alla rc.7 ripristinare i quattro file salvati, eseguire il controllo via Supervisor e riavviare Core. I parametri HEM e il RAW operativo non richiedono modifiche.
