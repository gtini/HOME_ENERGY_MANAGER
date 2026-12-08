# Home Energy Manager

Candidato al rilascio **5.0.0-rc.8**, sviluppato sulla baseline invernale v4.6. Home Assistant coordina climatizzazione ed energia, con stato dell'abitazione e delle integrazioni. I dispositivi locali conservano la regolazione autonoma del primario Wilo, l'ACS e le protezioni indipendenti.

- [Installazione, migrazione e rollback](home-assistant/LEGGIMI.txt)
- [Plancia Domotica Casa](home-assistant/plancia-hem.yaml)
- [Architettura e integrazioni](docs/ARCHITETTURA.md)
- [Analisi della baseline](docs/BASELINE-V4.6.md) e [roadmap residua](docs/ROADMAP.md)
- [Disinserimento Inim e aggiornamento rc.8](docs/STATO-RC8.md)
- [Termostati, scenari Inim e collaudo rc.7](docs/STATO-RC7.md)
- [Fuori casa e surplus FV nella rc.6](docs/STATO-RC6.md)
- [Ottimizzazione fotovoltaica e collaudo rc.5](docs/STATO-RC5.md)
- [Stato, prove e prerequisiti della rc.4](docs/STATO-RC4.md)
- [Changelog](CHANGELOG.md)

I package esistenti espongono i contratti `ct_` ed `ems_`. I nuovi package `hem_` coprono comfort, diagnostica, integrazioni opzionali e manutenzione. Le macro in `home-assistant/custom_templates/` sono necessarie insieme ai package modificati.

## Test offline

Con Python 3, PyYAML e Jinja2:

```sh
python3 -m pip install PyYAML Jinja2
cd home-assistant
python3 test_controller.py
python3 test_inim.py
```

La suite rende template reali con stati simulati. La Centrale termica usa il sinottico originale a tutta larghezza da 1024 px CSS e quello nativo compatto sotto la soglia. La sezione Energia usa Power Flow Card Plus già presente nell'installazione. Il controllo dello schema sulla versione HA installata, il frontend e il collaudo fisico sono verifiche distinte. I dati e i backup della produzione restano fuori dal repository.
