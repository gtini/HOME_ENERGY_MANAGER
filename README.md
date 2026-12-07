# Home Energy Manager (HEM)

Baseline sorgente consolidata v4.6 — 7 dicembre 2026.

Questo archivio contiene i file originali distribuiti nelle versioni precedenti, assemblati in un unico albero. Non è un'esportazione live di HA: confrontare con `/config` e la configurazione RAW effettiva prima del primo commit. Non installare il pacchetto come aggiornamento: la logica esecutiva non è stata modificata.

- `home-assistant/packages/`: cinque package esistenti.
- `home-assistant/www/centrale-termica/`: risorse Floorplan.
- `home-assistant/opzionali/plancia-esempio-ambienti-led.yaml`: plancia completa v4.6.
- `home-assistant/test_controller.py`: test Jinja offline originali.
- `shelly/`: area per futuri script locali, ancora da importare dai dispositivi.
- `docs/ROADMAP.md`: priorità e requisiti aperti.
- `AGENTS.md`: istruzioni per Codex e altri agenti.

Origine: ct_hardware e CSS v4.3; ct_ems e ct_daikin v4.4; ct_inim, SVG e regole Floorplan v4.4.1; controller, dashboard, test e istruzioni v4.6. Le impostazioni reali degli helper e le modifiche locali non sono incluse.

## Test offline
Python 3 con PyYAML e Jinja2:

```sh
python -m pip install PyYAML Jinja2
cd home-assistant
python test_controller.py
```

La simulazione non sostituisce il controllo YAML di Home Assistant o il collaudo fisico. Si veda `home-assistant/LEGGIMI.txt` per limiti e rollback.

## Git
Creare un repository personale privato `HOME_ENERGY_MANAGER`. Dopo avere confrontato i file locali e verificato che non contengano dati sensibili, inizializzare Git e creare il primo commit. Tag proposto `v4.6-baseline` soltanto dopo verifica della corrispondenza con l'installazione reale. Non importare integralmente `/config` o `.storage`.
