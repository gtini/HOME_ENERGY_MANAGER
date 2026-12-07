import yaml, pathlib, datetime as dt, jinja2, re, copy
root=pathlib.Path(__file__).resolve().parent;p=yaml.safe_load((root/'packages/ct_controller.yaml').read_text()); a=p['automation'][0]; sensors={x['default_entity_id']:x['state'] for l in p['template'] for k,v in l.items() for x in v}
D='switch.ripostiglio_controllo_puffer_300l_circolatore_puffer';P='switch.inim_smartliving_pompa_di_calore';F='switch.inim_smartliving_abil_convettori'; fans=['switch.inim_smartliving_conv_'+x for x in ['sala','camera','cucina','cameretta','studio']];ts=['climate.inim_smartliving_thermostat_'+str(i) for i in range(1,6)]; O='input_boolean.ct_controller_override_fan';G='binary_sensor.ct_controller_guardia_termica';B='sensor.ct_puffer300_alto';N='binary_sensor.ct_controller_nessuna_richiesta';S='sensor.ct_controller_stato_profilo'; GP='input_number.ct_guardia_puffer_on';GM='input_number.ct_guardia_puffer_off';NOW=dt.datetime(2026,12,6,23,16,30,tzinfo=dt.timezone(dt.timedelta(hours=1)))
class St:
 def __init__(self,state='unknown',attrs=None,age=600):self.state=str(state);self.attributes=attrs or {};self.last_changed=NOW-dt.timedelta(seconds=age)
class States:
 def __init__(self):self.d={}
 def __call__(self,k):return self[k].state
 def __getitem__(self,k):return self.d.get(k,St())
 def set(self,k,v,attrs=None,age=600):self.d[k]=St(v,attrs,age)
 def change(self,k,v):self.set(k,v,self[k].attributes)
 def attr(self,k,a,v):self[k].attributes[a]=v
 def expand(self,es):return [self[e] for e in es if e in self.d]
st=States();env=jinja2.Environment(undefined=jinja2.StrictUndefined, loader=jinja2.FileSystemLoader(root/'custom_templates'))
def ffloat(v,default=0):
 try:return float(v)
 except (ValueError,TypeError):return default
def isn(v):return ffloat(v,None) is not None
for k,v in {'float':ffloat}.items():env.filters[k]=v
env.globals.update(states=st,is_state=lambda e,v:st(e)==v,state_attr=lambda e,k:st[e].attributes.get(k),has_value=lambda e:st(e) not in ['unknown','unavailable'],is_number=isn,expand=st.expand,now=lambda:NOW,as_timestamp=lambda x,default=None:x.timestamp() if isinstance(x,dt.datetime) else ffloat(x,default))
compiled=0
def walk(obj):
 global compiled
 if isinstance(obj,dict):
  for v in obj.values():walk(v)
 elif isinstance(obj,list):
  for v in obj:walk(v)
 elif isinstance(obj,str) and ('{{' in obj or '{%' in obj):env.from_string(obj);compiled+=1
walk(p)
for path in root.rglob('*.yaml'):
 if path.name!='ct_controller.yaml':walk(yaml.safe_load(path.read_text()))
def render(s,**kw):return env.from_string(s).render(**kw).strip()
def sense(e,**kw):return render(sensors[e],**kw)
def reset():
 st.d.clear()
 for k,v in {'input_select.modalita_climatica':'Inverno','input_select.ct_controller_modo':'Automatico','input_boolean.ct_controller_profili_pronti':'on','input_boolean.ct_parametri_inizializzati':'on','input_boolean.ct_controller_v46_pronto':'on','input_boolean.ct_controller_inverno_verificato':'on',O:'off',G:'off',N:'off',B:73.62,'sensor.ct_temperatura_vasca':79.81,'sensor.ct_mandata_dab':36,'binary_sensor.ct_wilo_rele':'on','climate.balcone_pdc_altherma_acqua_in_uscita':'heat','input_datetime.ct_ora_notte':'23:00:00','input_datetime.ct_ora_mattina':'05:00:00',GP:85,GM:80,'input_number.ct_setpoint_notte':18.5,'input_number.ct_soglia_dab_on':32,'input_number.ct_soglia_dab_off':30,'input_number.ct_fan_mandata_on':30,'input_number.ct_fan_mandata_off':28,'input_number.ct_pdc_min_on':300,'input_number.ct_pdc_min_off':300,'input_number.ct_pdc_dab_attesa':30,'input_number.ct_dab_pdc_attesa':10,'input_number.ct_dab_stop_delay':120,'input_number.ct_pdc_stop_delay':300,D:'on',P:'off',F:'on',S:'Allineato'}.items():st.set(k,v)
 for i,(t,e) in enumerate(zip(ts,fans)):
  st.set(t,'heat',{'current_temperature':19.5,'temperature':18.5,'preset_mode':'manual','hvac_action':'heating' if i==0 else 'idle'});st.set(e,'on' if i==0 else 'off')
 for k in p['input_text']:st.set('input_text.'+k,'')
results=[]
def check(name,actual,expected):
 assert actual==expected,(name,actual,expected);results.append('PASS '+name)
cmds=a['actions'][4]['variables'];select=a['actions'][5]['variables']['cmd'];release=a['actions'][3]['if']; acquire=a['actions'][2]['if'];live=a['actions'][-1]['choose'][0]['sequence'][3]['value_template'];op=a['conditions'][0]['value_template']
def decision():return sense('sensor.ct_controller_decisione')
def gen():return render(cmds['output_cmd'])
def fc():return render(cmds['fan_cmd'])
def prof():return render(cmds['profile_cmd'])
def g(previous):return sense(G,this=St(previous))
def allow(cmd):e,field,v=cmd.split('|');return render(live,e=e,field=field,v=v)
def pick():return render(select,output_cmd=gen(),fan_cmd=fc(),profile_cmd=prof())
reset();check('Caso reale 23:16: guardia OFF',g('off'),'False');check('Caso reale: accumulo',decision(),'Accumulo');st.attr(ts[0],'temperature',21);check('Profilo notte cambia con vasca calda',prof(),ts[0]+'|temperature|18.5');st.change('sensor.ct_temperatura_vasca',90);check('Vasca 90 non attiva guardia secondaria',g('off'),'False');check('Profilo indipendente dal primario',prof(),ts[0]+'|temperature|18.5')
reset();st.change(B,85);check('Guardia a 85',g('off'),'True');check('Memorizzazione ownership prima di forzare',render(acquire),'True');check('Non forza senza ownership',fc(),'ATTESA');st.change(O,'on');st.change(G,'on');st.change(D,'off');st.change(P,'on');check('Dissipazione: prima toglie consenso PDC',gen(),P+'|state|off');check('Interblocco live impedisce DAB con PDC ON',allow(D+'|state|on'),'False');st.change(P,'off');check('Dissipazione: avvia DAB',gen(),D+'|state|on');st.change(D,'on');st.change(F,'off');check('Dissipazione: abilita consenso',gen(),F+'|state|on');st.change(F,'on');check('Forzatura di una uscita mancante',fc().split('|')[-1],'on');check('Forzatura autorizzata',allow(fans[1]+'|state|on'),'True');check('Non spegne fan in guardia',allow(fans[1]+'|state|off'),'False');st.attr(ts[0],'temperature',21);check('Profilo in attesa finché carico non pronto',prof(),'ATTESA');
for e in fans:st.change(e,'on')
check('Profilo notte prosegue con 5 feedback ON',prof(),ts[0]+'|temperature|18.5');check('Profilo consentito con carico confermato',allow(ts[0]+'|temperature|18.5'),'True');st.change(fans[2],'off');check('Riaccensione se evento Inim spegne fan',fc(),fans[2]+'|state|on');st.change(fans[2],'on');st.change(B,82);check('Isteresi 82 mantiene guardia',g('on'),'True');st.change(B,80);check('Guardia rilascia a 80',g('on'),'False');st.change(G,'off');st.attr(ts[0],'temperature',18.5);check('Stato ripristino prima di arresto DAB',decision(),'Ripristino termostati');check('Ripristino spegne un fan non richiesto',fc().split('|')[-1],'off');check('Non spegne fan che richiede calore',allow(fans[0]+'|state|off'),'False');check('Spegne fan che non richiede calore',allow(fans[1]+'|state|off'),'True');check('Non rilascia con uscite non allineate',render(release),'False');
for e in fans[1:]:st.change(e,'off')
check('Rilascia con 5 uscite allineate',render(release),'True');st.attr(ts[1],'temperature',22);check('Il profilo va verificato di nuovo prima della riconsegna',render(release),'False');st.attr(ts[1],'temperature',18.5);st.change('input_text.ct_controller_retry_camera',fans[1]+'|state|on;'+str(int(NOW.timestamp())));check('Non rilascia con comando pendente',render(release),'False');st.change('input_text.ct_controller_retry_camera','');st.change(ts[1],'unavailable');check('Non rilascia con termostato N/D',render(release),'False');check('Non forza OFF con termostato N/D',allow(fans[1]+'|state|off'),'False');st.change(B,'unavailable');check('Guardia conserva latch con misura assente',g('off'),'True');check('Non rilascia con puffer N/D',render(release),'False');check('Non arresta DAB con puffer N/D',allow(D+'|state|off'),'False')
reset();st.change(GP,83);st.change(GM,77);st.change(B,83);check('Soglia guardia configurabile ON',g('off'),'True');st.change(B,77);check('Soglia guardia configurabile OFF',g('on'),'False');st.change(GM,83);check('Configurazione soglie non valida',sense('sensor.ct_controller_guardia_config'),'ERRORE: soglie non valide');check('Soglie invalide: non arresta DAB',allow(D+'|state|off'),'False');
reset();st.attr(ts[0],'hvac_action','idle');check('Assenza richiesta valida in esercizio normale',sense(N),'True');st.change(O,'on');check('Timer arresto sospeso durante ripristino',sense(N),'False');st.change(O,'off');st.change(G,'on');check('Timer arresto sospeso in dissipazione',sense(N),'False');st.change(G,'off');st.set(N,'on',age=119);check('DAB ritardo 119s',gen(),'ATTESA');st.set(N,'on',age=120);check('DAB arresto dopo 120s',gen(),D+'|state|off');st.attr(ts[1],'hvac_action','heating');check('Nuova richiesta annulla arresto',gen(),'ATTESA');st.change(D,'off');st.change(P,'on');st.attr(ts[1],'hvac_action','idle');st.set(N,'on',age=299);check('PDC ritardo 299s',gen(),'ATTESA');st.set(N,'on',age=300);check('PDC arresto dopo 300s',gen(),P+'|state|off');st.change('input_select.modalita_climatica','Estate');check('Estate non esecutiva',render(op),'False');st.change('input_select.modalita_climatica','Inverno');st.change('input_select.ct_controller_modo','Manuale');check('Manuale non esecutivo',render(op),'False');
reset();st.change(B,85);st.change(O,'on');st.change(G,'on');st.change(D,'off');st.change(P,'off');st.change('input_text.ct_controller_retry_pdc',P+'|state|on;'+str(int(NOW.timestamp())));check('Pendenti PDC bloccano avvio DAB',pick(),'ATTESA');st.change('input_text.ct_controller_retry_pdc','');check('Ripresa senza cambio modalità',pick(),D+'|state|on');st.change('input_text.ct_controller_retry_dab',D+'|state|on;'+str(int(NOW.timestamp()-10)));check('Cooldown retry 10s',pick(),'ATTESA');st.change('input_text.ct_controller_retry_dab',D+'|state|on;'+str(int(NOW.timestamp()-31)));check('Retry dopo 30s',pick(),D+'|state|on');
# Regressioni del consolidamento, sui template effettivamente caricati da HA.
reset()
retry_pdc = 'input_text.ct_controller_retry_pdc'
st.change(P, 'on')
st.change(D, 'off')
st.change(B, 85)
st.change(G, 'on')
st.change(O, 'on')
st.change(retry_pdc, f'{P}|state|on;{int(NOW.timestamp()-31)};1')
check('Un comando contrario non sostituisce un feedback pendente', pick(), 'ATTESA')
st.change(retry_pdc, f'{P}|state|off;{int(NOW.timestamp()-31)};3')
check('Priorità termica oltre il limite retry ordinario', pick(), P+'|state|off')
st.change(B, 31)
st.change(F, 'off')
st.change(G, 'off')
st.change(O, 'off')
st.change(P, 'off')
st.change(retry_pdc, f'{P}|state|on;{int(NOW.timestamp()-31)};3')
check('Retry ordinario limitato a tre tentativi', pick(), 'ATTESA')
confirmed = a['actions'][0]['variables']['confirmed']
st.change(P, 'on')
check('Feedback tardivo riconciliato anche dopo tre tentativi', retry_pdc in render(confirmed), True)

reset()
boost = 'input_text.hem_boost_ingresso'
st.set('input_select.hem_modalita_richiesta', 'Inverno')
st.set('input_select.hem_profilo_richiesto', 'Casa')
saved_now = NOW
NOW = NOW.replace(hour=22, minute=59, second=59)
st.set('input_number.ct_inverno_ingresso', 21.5)
check('Prima delle 23:00 profilo giorno', sense('sensor.ct_controller_profilo'), 'Giorno')
st.set(boost, f'Inverno|{int(NOW.timestamp())+61}')
check('Boost individuale sopra il setpoint giorno', prof(), ts[0]+'|temperature|25.0')
NOW = NOW.replace(hour=23, minute=0, second=0)
check('Alle 23:00 profilo notte', sense('sensor.ct_controller_profilo'), 'Notte')
check('Boost resta valido durante il cambio giorno-notte', prof(), ts[0]+'|temperature|25.0')
st.set('input_select.hem_profilo_richiesto', 'Vacanza')
check('Vacanza sospende il Boost', prof(), 'ATTESA')
st.set('input_select.hem_profilo_richiesto', 'Casa')
NOW = NOW.replace(minute=1, second=0)
check('Alla scadenza torna il profilo notturno corrente', prof(), 'ATTESA')
NOW = NOW.replace(hour=4, minute=59, second=59)
check('Prima delle 05:00 profilo notte', sense('sensor.ct_controller_profilo'), 'Notte')
NOW = NOW.replace(hour=5, minute=0, second=0)
check('Alle 05:00 profilo giorno', sense('sensor.ct_controller_profilo'), 'Giorno')
NOW = saved_now
reset()
st.set('input_select.hem_modalita_richiesta', 'Inverno')
st.set('input_select.hem_profilo_richiesto', 'Casa')
scadenza = f'Inverno|{int(NOW.timestamp())+1200}'
st.set(boost, scadenza)
macro_setpoint = "{% from 'hem_comfort.jinja' import setpoint %}{{ setpoint(stanza, stagione, notte) }}"
check('Boost non modifica il target di un altro ambiente',
      render(macro_setpoint, stanza='cucina', stagione='Inverno', notte=True), '18.5')
reset()
st.set(boost, scadenza)
st.set('input_select.hem_modalita_richiesta', 'Inverno')
st.set('input_select.hem_profilo_richiesto', 'Casa')
check('Dopo il riavvio simulato la scadenza salvata resta valida',
      render(macro_setpoint, stanza='ingresso', stagione='Inverno', notte=True), '25.0')
st.set('input_select.hem_modalita_richiesta', 'Estate')
st.set('input_select.modalita_climatica', 'Estate')
st.set(boost, f'Estate|{int(NOW.timestamp())+1200}')
check('Setpoint Boost estivo predisposto', render(macro_setpoint, stanza='ingresso', stagione='Estate', notte=True), '23.0')
for modo in ('Estate', 'Solo ACS', 'OFF'):
    st.change('input_select.modalita_climatica', modo)
    check(f'{modo} escluso dai comandi fisici', render(op), 'False')

reset()
diag = yaml.safe_load((root/'packages/hem_diagnostica.yaml').read_text())
fault, heartbeat = [entry['state'] for entry in diag['template'][0]['sensor']]
st.set('sensor.ct_controller_decisione', 'Accumulo')
st.set('sensor.ct_controller_stato_feedback', 'Nessun comando in attesa')
st.set('input_text.ct_controller_ultimo_errore', 'Interblocco/dati non validi: Allineamento profilo')
check('Un evento storico non appare come anomalia attiva', render(fault), 'Nessuna')
st.change(retry_pdc, f'{P}|state|on;{int(NOW.timestamp()-9)};1')
check('Timeout attivo dal registro pendente', render(fault), 'Timeout feedback (1)')
st.change(retry_pdc, '')
check('Rientro dell’anomalia con feedback riconciliato', render(fault), 'Nessuna')
st.set('sensor.hem_modalita_effettiva', 'Inverno')
st.set('input_text.hem_ultimo_ciclo', int(NOW.timestamp()) - 31)
check('Heartbeat scaduto', render(heartbeat), 'Ciclo dispatcher non recente')
st.change('input_text.hem_ultimo_ciclo', int(NOW.timestamp()) - 1)
check('Heartbeat ripristinato', render(heartbeat), 'Ciclo dispatcher recente')

dashboard = yaml.safe_load((root/'plancia-hem.yaml').read_text())
check('Sei sezioni native', [view['path'] for view in dashboard['views']],
      ['casa', 'climatizzazione', 'energia', 'centrale-termica', 'sicurezza', 'impostazioni'])
thermal = next(view for view in dashboard['views'] if view['path'] == 'centrale-termica')
check('Sinottico a tutta larghezza', thermal['type'], 'panel')
thermal_cards = thermal['cards'][0]['cards']
desktop, mobile, graph = thermal_cards[:3]
check('Floorplan originale presente', desktop['card']['type'], 'custom:floorplan-card')
check('Alternativa grafica termica nativa', mobile['card']['type'], 'picture-elements')
check('Alternativa termica usa lo schema mobile',
      'hem-idraulica-mobile.svg' in mobile['card']['image'], True)
check('Visibilità complementare a 1024 px', [card['conditions'][0] for card in (desktop, mobile)],
      [{'condition': 'screen', 'media_query': '(min-width: 1024px)'},
       {'condition': 'screen', 'media_query': 'not all and (min-width: 1024px)'}])
check('Grafico temperature sotto il sinottico', graph['type'], 'history-graph')
floorplan = yaml.safe_load((root/'www/centrale-termica/thermal-plant.yaml').read_text())
check('Pannello di log Floorplan nascosto', 'log_level' in floorplan, False)
room_cards = dashboard['views'][1]['sections'][0]['cards'][0]['cards']
check('Sei schede ambiente grafiche', [card['type'] for card in room_cards], ['picture-elements'] * 6)
check('Boost integrato nelle cinque schede installate',
      [next((item['data']['stanza'] for item in card['elements'] if item['type'] == 'action-button'), None)
       for card in room_cards], ['ingresso', 'camera', 'cucina', 'cameretta', 'studio', None])

reset()
parametro = "{% from 'hem_comfort.jinja' import parametro_boost %}{{ parametro_boost(nome) }}"
st.set('input_text.hem_schema', '1')
st.set('input_text.hem_boost_inverno', '24.5')
st.set('input_number.hem_boost_inverno', '15')
check('Prima della migrazione resta il valore Boost rc.1', render(parametro, nome='inverno'), '24.5')
st.set('input_text.hem_boost_durata', '95')
check('Migrazione legge durata personalizzata', render(parametro, nome='durata'), '95.0')
st.change('input_number.hem_boost_inverno','24.5')
st.change('input_text.hem_schema','2')
st.change('input_text.hem_boost_inverno','22')
check('Schema 2 usa il valore numerico migrato', render(parametro, nome='inverno'), '24.5')
check('Parametro legacy non valido usa il default', render(parametro, nome='estate'), '23')
st.set('sensor.ct_richiesta_ingresso','heating')
st.set('binary_sensor.ct_inim_conv_sala','off')
led = ("{% from 'hem_interfaccia.jinja' import stanza_dati %}{% set dati=namespace() %}"
       "{% set _=stanza_dati(dati, 'ingresso', 'sala') %}{{ dati.uscita }}")
check('Richiesta calore con feedback OFF mantiene indicazione OFF', render(led), 'OFF')
st.change('binary_sensor.ct_inim_conv_sala','unavailable')
check('Feedback indisponibile resta distinto da OFF', render(led), '—')



interfaccia = yaml.safe_load((root/'packages/hem_interfaccia.yaml').read_text())
sinottico = next(item['attributes'] for item in interfaccia['template'][0]['sensor']
                 if item['default_entity_id'] == 'sensor.hem_sinottico_termico')
for attributo in ('mandata_impianto', 'ritorno_daikin', 'puffer200'):
    check(f'{attributo} non disponibile con unità', render(sinottico[attributo]), '— °C')
check('Stima non calcolabile con unità', render(sinottico['energia_puffer']), '— kWh')
st.set('sensor.ct_hw_puffer300_centro', 'unavailable')
st.set('sensor.ct_hw_puffer300_basso', 'unavailable')
check('Stima indisponibile con entrambe le sonde presenti', render(sinottico['energia_puffer']), 'N/D kWh')
st.set('sensor.ct_daikin_mandata', 'unavailable')
check('Telemetria Daikin attesa e indisponibile', render(sinottico['mandata_daikin']), 'N/D °C')
st.set('sensor.ct_daikin_mandata', '0')
check('Zero misurato conservato', render(sinottico['mandata_daikin']), '0.0 °C')
st.set('sensor.ct_puffer300_alto', '53.24')
check('Misura superiore puffer visualizzata', render(sinottico['puffer300_alto']), '53.2 °C')
direzione = next(item['state'] for item in interfaccia['template'][0]['sensor']
                 if item['default_entity_id'] == 'sensor.hem_direzione_rete')
for potenza, atteso in [(-480, 'Immissione'), (225, 'Prelievo'), (0, 'Fermo'), ('unavailable', 'Indisponibile')]:
    st.set('sensor.ems_potenza_rete', potenza)
    check(f'Direzione rete con {potenza}', render(direzione), atteso)

integrazioni = yaml.safe_load((root/'packages/hem_integrazioni.yaml').read_text())
sensors_extra = {v['default_entity_id']: v for v in integrazioni['template'][0]['sensor']}
stanzino = sensors_extra['sensor.hem_stanzino']
check('Stanzino assente senza letture sintetiche', render(stanzino['state']).strip(), 'Non installato')
for field, template in stanzino['attributes'].items():
    check('Stanzino senza valore per ' + field, render(template).strip(), 'None')
check('Sensore futuro senza mappatura non è disponibile',
      render(sensors_extra['sensor.hem_puffer200']['availability']), 'False')
presenza = sensors_extra['sensor.hem_presenza']['state']
st.set('alarm_control_panel.inim_smartliving', 'armed_away')
check('Inserimento totale senza riscontri resta da confermare', render(presenza), 'Possibile assenza da confermare')
st.change('alarm_control_panel.inim_smartliving', 'armed_night')
check('Inserimento notte senza assenza automatica', render(presenza), 'Inserimento notte')
st.set('input_boolean.hem_ospiti', 'on')
check('Ospiti prevalgono sulla lettura dell’antifurto', render(presenza), 'Ospiti')

text=f'{len(results)} casi Jinja simulati PASS; {compiled} template compilati (inclusi dashboard).\n'+'\n'.join(results)+'\nLimiti: ambiente Jinja simulato; nessun avvio HA Core o comando su hardware.\n';print(text, end="")
