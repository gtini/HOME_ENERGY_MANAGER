import yaml, pathlib, datetime as dt, jinja2, re, copy, json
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
for k,v in {'float':ffloat,'to_json':json.dumps,'from_json':json.loads}.items():env.filters[k]=v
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
cmds=next(x['variables'] for x in a['actions'] if 'profile_cmd' in x.get('variables', {}));select=next(x['variables']['cmd'] for x in a['actions'] if 'cmd' in x.get('variables', {}));release=a['actions'][3]['if']; acquire=a['actions'][2]['if'];live=a['actions'][-1]['choose'][0]['sequence'][3]['value_template'];op=a['conditions'][0]['value_template']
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
check('Sei sezioni native', [view['path'] for view in dashboard['views'] if not view.get('subview')],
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

# Bilancio a periodi fissi e costi già contabilizzati dal Recorder.
totale = "{% from 'hem_bilancio.jinja' import totale %}{{ totale(risposta, id_stat) }}"
bilancio_casa = ("{% from 'hem_bilancio.jinja' import consumo %}"
                 "{{ consumo(importata, prodotta, immessa) }}")
check('Bilancio abitazione separa importazione ed esportazione',
      render(bilancio_casa, importata=12, prodotta=8, immessa=3), '17')
check('Misura necessaria assente rende indisponibile il consumo',
      render(bilancio_casa, importata=12, prodotta=None, immessa=3), 'None')
check('Esportazione incoerente con produzione non genera una stima',
      render(bilancio_casa, importata=12, prodotta=3, immessa=8), 'None')
check('Serie priva di dati resta indisponibile', render(totale, risposta={}, id_stat='costo'), 'None')
check('Zero misurato resta zero',
      render(totale, risposta={'statistics': {'import': [{'change': 0}]}}, id_stat='import'), '0')
dati = {'statistics': {
    'import': [{'change': 4}, {'change': 5}],
    'costo': [{'change': 0.8}, {'change': 2.0}],
    'compensazione': [{'change': 1.1}],
}}
check('Tariffe diverse rimangono nel costo contabilizzato',
      render(totale, risposta=dati, id_stat='costo'), '2.8')

# Profili ridotti invernali, precedenza manuale e annullamento Boost.
reset()
occ = "{% from 'hem_comfort.jinja' import occupazione %}{{ occupazione('Inverno', false) }}"
st.set('input_select.hem_profilo_richiesto', 'Vacanza')
check('Vacanza sospesa finché il profilo ridotto non è convalidato', render(occ), 'Giorno')
st.set('input_text.hem_schema', '3')
st.set('input_boolean.hem_profili_ridotti_verificati', 'on')
st.set('input_number.hem_vacanza_inverno', 15)
st.set('input_number.hem_fuori_casa_inverno', 17.5)
st.set('input_select.hem_modalita_richiesta', 'Inverno')
st.set('binary_sensor.hem_fuori_casa_automatico', 'on')
st.set('input_boolean.hem_ospiti', 'off')
st.set(boost, f'Inverno|{int(NOW.timestamp())+1200}')
check('Vacanza esplicita prevale sul riscontro automatico', render(occ), 'Vacanza')
check('Vacanza riduce il setpoint e disattiva il Boost',
      render(macro_setpoint, stanza='ingresso', stagione='Inverno', notte=True), '15')
st.change('input_select.hem_profilo_richiesto', 'Casa')
check('Fuori casa automatico con riscontro valido', render(occ), 'Fuori casa')
check('Fuori casa esclude il Boost',
      render(macro_setpoint, stanza='ingresso', stagione='Inverno', notte=True), '17.5')
st.change('input_boolean.hem_ospiti', 'on')
check('Ospiti sospendono il profilo automatico', render(occ), 'Giorno')
st.change('input_select.hem_profilo_richiesto', 'Assente')
check('Fuori casa manuale resta esplicito', render(occ), 'Fuori casa')

# Le nuove modalità usano il dispatcher effettivo, con consensi stabili e riscontri.
reset()
requested = 'input_select.hem_modalita_richiesta'
selected = 'input_select.modalita_climatica'
daikin = 'climate.balcone_pdc_altherma_acqua_in_uscita'
effective = 'sensor.hem_modalita_effettiva'
st.set('input_text.hem_schema', '3')
st.set('input_select.hem_profilo_richiesto', 'Casa')
st.set(requested, 'Estate')
st.set('input_number.ct_estate_notte', 26)
check('La richiesta Estate mantiene la regolazione attuale', decision(), 'Accumulo')
st.change(selected, 'Estate')
check('Il dispatcher rifiuta Estate prima del collaudo Inim', render(op), 'False')
st.set('input_boolean.hem_estate_verificata', 'on')
check('Estate abilitata senza conferme delle valvole', render(op), 'True')
controllo_stagione = a['actions'][-1]['choose'][0]['sequence'][1]['value_template']
check('Cambio di stagione scarta un comando già preparato', render(controllo_stagione, stagione_ciclo='Inverno'), 'False')
check('Ricontrollo ammette il comando della stagione in uso', render(controllo_stagione, stagione_ciclo='Estate'), 'True')
st.change(D, 'off')
st.change(P, 'on')
check('In Estate una Daikin ancora in heat perde il consenso', gen(), P+'|state|off')
check('Nessuna riscrittura dei termostati con PDC in heat ancora abilitata', prof(), 'ATTESA')
st.change(P, 'off')
check('Il profilo propone il cambio Inim a cool', prof().split('|')[1:], ['state','cool'])
check('Nessun avvio PDC prima del riscontro cool', allow(P+'|state|on'), 'False')
for termostato in ts:
    st.set(termostato, 'cool', {'current_temperature': 25, 'temperature': 26,
                              'preset_mode': 'manual', 'hvac_action': 'idle'})
st.change(daikin, 'cool')
st.attr(ts[0], 'hvac_action', 'cooling')
st.set(P, 'off', age=299)
check('Minimo OFF PDC anche in Estate', gen(), 'ATTESA')
st.set(P, 'off', age=300)
st.set(D, 'off', age=9)
check('Ritardo DAB-PDC in Estate', gen(), 'ATTESA')
st.set(D, 'off', age=10)
check('Consenso PDC da domanda cooling valida', gen(), P+'|state|on')
check('Ultimo controllo estivo consente il comando coerente', allow(P+'|state|on'), 'True')
st.change(ts[4], 'unavailable')
check('Un termine cooling ignoto sospende un nuovo avvio', gen(), 'ATTESA')
st.change(ts[4], 'cool')
st.set(effective, 'Estate')
comfort = yaml.safe_load((root/'packages/hem_comfort.yaml').read_text())
boost_condition = comfort['script']['hem_boost']['sequence'][-1]['else'][0]['value_template']
check('Lo script abilita Boost Estate dopo la convalida', render(boost_condition, stagione='Estate', minuti=60), 'True')
st.set(boost, f'Estate|{int(NOW.timestamp())+1200}')
check('I termostati ricevono il target Boost estivo', prof(), ts[0]+'|temperature|23.0')
st.change(boost, '')
st.set(P, 'on', age=500)
st.set(N, 'on', age=300)
st.attr(ts[0], 'hvac_action', 'idle')
check('PDC estiva rispetta fine ritardo e minimo ON', gen(), P+'|state|off')
st.attr(ts[0], 'hvac_action', 'cooling')
check('Nuova domanda cooling annulla arresto estivo', gen(), 'ATTESA')
st.change(G, 'on')
st.change(B, 85)
check('Dissipazione estiva rimuove prima il consenso PDC', gen(), P+'|state|off')
check('L’interblocco live impedisce il DAB con PDC ON', allow(D+'|state|on'), 'False')
st.set(P, 'off', age=29)
check('Dissipazione estiva rispetta la pausa PDC-DAB', gen(), 'ATTESA')
st.set(P, 'off', age=30)
check('DAB avviabile in guardia dopo riscontro PDC OFF', allow(D+'|state|on'), 'True')
st.set(retry_pdc, f'{P}|state|off;{int(NOW.timestamp()-31)};1')
check('Riscontro pendente impedisce di scegliere avvio DAB', pick(), 'ATTESA')
st.change(retry_pdc, '')
st.change(D, 'on')
st.change(O, 'on')
check('DAB attivo consente forzatura dei fancoil', fc().endswith('|on'), True)
st.change(B, 80)
st.change(G, 'off')
for fan in fans:
    st.change(fan, 'on')
check('Termine guardia estiva spegne DAB prima della riconsegna', gen(), D+'|state|off')
check('Arresto DAB ammesso dopo isteresi e prima della riconsegna', allow(D+'|state|off'), 'True')
check('Uscite ancora forzate finché DAB non è OFF', fc(), 'ATTESA')
st.change(D, 'off')
check('Durante la riconsegna la richiesta cooling preserva la sua uscita', allow(fans[0]+'|state|off'), 'False')
check('Durante la riconsegna si spegne un fancoil senza domanda', fc().endswith('|off'), True)
for fan in fans[1:]:
    st.change(fan, 'off')
check('Riconsegna estiva possibile dopo il riallineamento', render(release), 'True')

st.change(selected, 'Solo ACS')
st.change(requested, 'Solo ACS')
check('Solo ACS attende l’abilitazione del collaudo', render(op), 'False')
st.set('input_boolean.hem_solo_acs_verificata', 'on')
st.change(O, 'off')
st.change(P, 'on')
check('Solo ACS toglie il consenso ordinario', gen(), P+'|state|off')
check('Solo ACS mantiene i preset dei termostati', prof(), 'ATTESA')
st.change(P, 'off')
check('Solo ACS rimuove il consenso generale in standby', gen(), F+'|state|off')
st.change(F, 'off')
check('Solo ACS mantiene le fonti ordinarie in standby', gen(), 'ATTESA')
st.change(requested, 'OFF')
check('OFF usa lo standby con protezioni autonome', decision(), 'OFF')
st.change(G, 'on')
st.change(B, 85)
check('La guardia puffer resta prioritaria in OFF', gen(), D+'|state|on')
st.change(D, 'unavailable')
check('Perdita di riscontri blocca i comandi in OFF', gen(), 'ATTESA')
stagione_package = yaml.safe_load((root/'packages/hem_stagione.yaml').read_text())
antigelo = stagione_package['template'][0]['binary_sensor'][0]
st.set('input_number.hem_antigelo', 8)
st.set('sensor.ct_ambiente_minima', 6)
check('OFF segnala una temperatura sotto soglia', render(antigelo['state']), 'True')
st.change('sensor.ct_ambiente_minima', 'unavailable')
check('Sonda ambiente ignota: avviso antigelo indisponibile', render(antigelo['availability']), 'False')

# Notifiche: precedenza, riscontro di comunicazione e recupero.
reset()
avvisi = yaml.safe_load((root/'packages/hem_avvisi.yaml').read_text())
stato_avvisi = avvisi['template'][0]['sensor'][0]['state']
notify_condition = avvisi['automation'][0]['actions'][1]['value_template']
for entity, state in [('binary_sensor.ct_dab_rele', 'off'), ('binary_sensor.ct_daikin_consenso', 'on'),
                      ('binary_sensor.ct_inim_abil_convettori', 'on')]:
    st.set(entity, state)
check('Sonde opzionali assenti non generano avvisi', render(stato_avvisi), 'Nessuna')
st.change(daikin, 'unavailable')
check('Onecta indisponibile genera un avviso operativo', render(stato_avvisi),
      'Operativa · Telemetria termica incompleta')
st.change(G, 'on')
check('La dissipazione senza riscontri ha priorità', render(stato_avvisi), 'Prioritaria · Dissipazione senza riscontri completi')
evento = render(stato_avvisi)
dest = 'notify.test_locale'
st.set(dest, 'ready')
for durata, precedente, expected in [(59,'Nessuna','False'), (60,'Nessuna','True'), (590,evento,'False')]:
    check(f'Avvisi e ripetizione, persistenza {durata}s',
          render(notify_condition, destinatario=dest, evento=evento, precedente=precedente, durata=durata), expected)
check('Il recupero persistente produce una sola notifica informativa',
      render(notify_condition, destinatario=dest, evento='Nessuna', precedente=evento, durata=180), 'True')
check('Senza destinatario reale nessuna notifica',
      render(notify_condition, destinatario='notify.assente', evento=evento, precedente='Nessuna', durata=600), 'False')

# La Home usa gli URL della plancia installata. Solo Sala e Cucina sono toggle.
def cards_in(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from cards_in(child)
    elif isinstance(value, list):
        for child in value:
            yield from cards_in(child)

casa = dashboard['views'][0]
home_configs = list(cards_in(casa))
energy_configs = list(cards_in(dashboard['views'][2]))
flow_home = next(card for card in home_configs if card.get('type')=='custom:power-flow-card-plus')
flow_energia = next(card for card in energy_configs if card.get('type')=='custom:power-flow-card-plus')
check('La Home riusa la configurazione dei flussi Energia', flow_home is flow_energia, True)
paths = {v['path'] for v in dashboard['views']}
links = {c['navigation_path'] for c in home_configs if c.get('action')=='navigate'}
check('Navigazione Home interna alla plancia installata',
      all(x.startswith('/centrale-termica/') and x.rsplit('/',1)[1] in paths for x in links), True)
check('Anomalie e profili hanno un collegamento diretto',
      {'/centrale-termica/diagnostica','/centrale-termica/profili'} <= links, True)
check('I soli toggle della Home sono le due luci richieste',
      {c['entity'] for c in home_configs if c.get('tap_action',{}).get('action')=='toggle'},
      {'switch.inim_smartliving_luce_sala','switch.inim_smartliving_luce_cucina'})
check('Manuale/Automatico è fuori dalla Home', 'input_select.ct_controller_modo' in str(casa), False)

# FV: permanenze, preferenza e ripristino offset sulle macro effettive.
tempo_fv = """{% from 'hem_fotovoltaico.jinja' import permanenza %}
{% set p=namespace() %}
{% set _ = permanenza(p, fase, prima, candidato, cfg, vecchia, durata_on,
                      durata_off, adesso, riavvio) %}
{{ [p.attiva,p.da,p.residuo] }}"""
def permanenza_fv(fase, prima=False, candidato=0, adesso=1000, riavvio=False,
                 cfg='1', vecchia='1', durata_on=120, durata_off=600):
    return render(tempo_fv, fase=fase, prima=prima, candidato=candidato, adesso=adesso,
                  riavvio=riavvio, cfg=cfg, vecchia=vecchia, durata_on=durata_on, durata_off=durata_off)

check('FV intermittente: inizio della permanenza sopra soglia', permanenza_fv('Alta'), '[False, 1000, 120]')
check('FV intermittente: una nube annulla la permanenza', permanenza_fv('Banda', candidato=1000, adesso=1119), '[False, 0, 0]')
check('FV rientra sopra soglia e avvia un nuovo timer', permanenza_fv('Alta', adesso=1120), '[False, 1120, 120]')
check('FV 119 secondi: nessuna preferenza', permanenza_fv('Alta', candidato=1000, adesso=1119), '[False, 1000, 1]')
check('FV 120 secondi: priorità acquisita', permanenza_fv('Alta', candidato=1000, adesso=1120), '[True, 0, 0]')
check('FV nella banda mantiene la preferenza', permanenza_fv('Banda', prima=True), '[True, 0, 0]')
check('FV a 599 secondi sotto soglia mantiene la preferenza', permanenza_fv('Bassa', True, 1000, 1599), '[True, 1000, 1]')
check('FV risale: il rilascio si annulla', permanenza_fv('Banda', True, 1000, 1599), '[True, 0, 0]')
check('FV a 600 secondi sotto soglia rilascia', permanenza_fv('Bassa', True, 1000, 1600), '[False, 0, 0]')
check('Misura assente annulla immediatamente la preferenza', permanenza_fv('Dato FV indisponibile', True), '[False, 0, 0]')
check('Riavvio non conteggia permanenza senza osservazioni', permanenza_fv('Alta', False, 900, 1100, True), '[False, 1100, 120]')
check('Riavvio mantiene uno stato acquisito nella banda valida', permanenza_fv('Banda', True, 0, 1100, True), '[True, 0, 0]')
check('Cambio strategia invalida la vecchia preferenza', permanenza_fv('Banda', True, cfg='2'), '[False, 0, 0]')

reset()
fv_pref = 'binary_sensor.hem_fv_preferenza_pdc'
fv_production = 'sensor.ems_potenza_fv'
st.set(fv_production,1300)
st.set('input_select.hem_fv_strategia','Produzione FV')
st.set('input_boolean.hem_fv_priorita','on')
st.set(fv_pref,'on',{'strategia':'Produzione FV'})
check('Puffer caldo: con FV il DAB cede alla PDC', gen(), D+'|state|off')
st.set(P,'off',age=299)
check('Puffer caldo: DAB conserva servizio fino al minimo OFF PDC', gen(), 'ATTESA')
st.set(P,'off',age=300)
st.set(D,'off',age=9)
st.change(F,'off')
check('PDC con FV rispetta interblocco DAB-PDC', gen(), 'ATTESA')
st.set(D,'off',age=10)
st.change(F,'off')
check('La PDC riceve consenso solo dopo DAB confermato OFF', gen(), P+'|state|on')
st.change(B,25)
check('FV con puffer freddo individua comunque PDC', decision(), 'PDC · Priorità fotovoltaica')
st.attr(ts[0],'hvac_action','idle')
check('Produzione alta senza domanda non avvia il riscaldamento', gen(), 'ATTESA')
st.attr(ts[0],'hvac_action','heating')
st.change(B,85)
st.change(P,'on')
st.change(G,'on')
check('La guardia prevale sul FV', gen(), P+'|state|off')
st.change(B,55)
st.change(G,'off')
st.change(D,'on')
st.change(P,'off')
st.change(fv_production,'unavailable')
check('Perdita produzione: torna DAB senza sostituire la misura con zero', decision(), 'Accumulo')
st.change(fv_production,1300)
st.change('input_select.ct_controller_modo','Manuale')
check('In Manuale l’ottimizzazione non prepara una commutazione FV', decision(), 'Accumulo')

misura_surplus = """{% from 'hem_fotovoltaico.jinja' import misura_fv %}
{% set m=namespace() %}{% set _ = misura_fv(m,'Surplus FV',attiva) %}
{{ [m.valore,m.compensazione] }}"""
st.set('sensor.ems_potenza_rete',200)
st.set('input_number.hem_fv_assorbimento_pdc',1000)
st.change(P,'on')
check('Surplus: non usa una stima per acquisire la priorità', render(misura_surplus,attiva=False), "[0, 'Nessuna']")
check('Caduta surplus dopo avvio: usa lo scambio firmato e la stima', render(misura_surplus,attiva=True), "[800.0, 'Stima PDC']")
st.set('sensor.ems_potenza_pdc',710)
check('Surplus usa l’eventuale misura dedicata', render(misura_surplus,attiva=True), "[510.0, 'Misura PDC']")
st.change('sensor.ems_potenza_rete','unavailable')
check('Surplus indisponibile resta tale anche con stima', render(misura_surplus,attiva=True), "[None, 'Nessuna']")

macro_curva = """{% from 'hem_curva_fv.jinja' import piano_curva %}
{% set p=namespace() %}{% set _ = piano_curva(p) %}
{{ [p.azione,p.valore,p.ordinario,p.attiva] }}"""
reset()
registro_curva = 'input_text.hem_curva_fv_registro'
offset_daikin = 'number.balcone_pdc_altherma_offset_dell_acqua_in_uscita'
curva_attesa = 'binary_sensor.hem_fv_richiesta_curva'
st.set('input_text.hem_schema','4')
for entity, value in {
    'input_boolean.hem_curva_fv':'on', 'input_boolean.hem_curva_fv_blocco':'off',
    effective:'Inverno', 'sensor.ct_daikin_modalita_operativa':'heating',
    'sensor.ct_daikin_regolazione':'weather_dependent', 'sensor.ct_controller_guardia_config':'Valida',
    'sensor.ct_controller_richieste':1, 'sensor.ct_controller_decisione':'Riscaldamento PDC',
    'binary_sensor.ct_daikin_errore':'off','binary_sensor.ct_daikin_emergenza':'off',
    'sensor.hem_condizione_curva_fv':'Alta','sensor.ems_surplus_fv':1250,
    'input_number.hem_curva_fv_intervallo':600, 'input_number.hem_offset_inverno':-9,
    'input_number.hem_offset_fv_inverno':0, 'input_number.hem_offset_estate':0,
    'input_number.hem_offset_fv_estate':-5, curva_attesa:'on', P:'on', D:'off',
}.items():
    st.set(entity,value)
st.set(offset_daikin,-9,{'min':-10,'max':10,'step':1,'unit_of_measurement':'°C'})
check('Curva Inverno: propone il target assoluto 0 °C', render(macro_curva), "['avvia', 0.0, -9.0, False]")
st.change('sensor.ct_controller_richieste',0)
check('Curva senza domanda non modifica l’offset', render(macro_curva), "['', None, -9.0, False]")
st.change('sensor.ct_controller_richieste',1)
st.set(registro_curva,f'applica|Inverno|-9|0|1|{int(NOW.timestamp())-800}')
st.set('input_text.hem_curva_fv_ultima_scrittura', int(NOW.timestamp())-800)
st.change(offset_daikin,0)
check('Offset confermato dopo riavvio si riconcilia senza riscrivere', render(macro_curva), "['registra', None, -9.0, True]")
st.change(registro_curva,f'attivo|Inverno|-9|0|0|{int(NOW.timestamp())-800}')
st.change('sensor.ems_surplus_fv','unavailable')
check('Perdita FV: ripristino offset assoluto invernale', render(macro_curva), "['scrivi', -9.0, -9.0, True]")
st.change(offset_daikin,'unavailable')
check('Perdita Onecta conserva il ripristino pendente', render(macro_curva), "['registra', None, -9.0, False]")
st.change(registro_curva,f'ripristina|Inverno|-9|0|0|{int(NOW.timestamp())-800}')
st.change(offset_daikin,0)
check('Rientro Onecta ripropone il ripristino pendente', render(macro_curva), "['scrivi', -9.0, -9.0, True]")
st.change('input_select.ct_controller_modo','Manuale')
check('Manuale lascia il registro ma non scrive offset', render(macro_curva), "['', None, -9.0, True]")
st.change('input_select.ct_controller_modo','Automatico')
st.change(offset_daikin,-9)
check('Un riscontro ordinario tardivo libera il registro', render(macro_curva), "['registra', None, -9.0, False]")
st.change(registro_curva,'')
st.change('input_boolean.hem_curva_fv_blocco','on')
st.change('sensor.ems_surplus_fv',1250)
check('Rimbalzo del surplus non riapplica la curva nello stesso consenso', render(macro_curva), "['', None, -9.0, False]")
st.change(P,'off')
check('Consenso realmente OFF consente riarmo dopo il ripristino', render(macro_curva), "['sblocca', None, -9.0, False]")
st.change('input_boolean.hem_curva_fv_blocco','off')
st.set('input_boolean.hem_estate_verificata','on')
st.change(selected,'Estate')
st.change(effective,'Estate')
st.change(daikin,'cool')
st.change(P,'on')
st.change('sensor.ct_daikin_modalita_operativa','cooling')
st.change('sensor.ct_controller_decisione','Raffrescamento PDC')
st.change(offset_daikin,0)
check('Curva Estate: offset assoluto -5 °C se supportato', render(macro_curva), "['avvia', -5.0, 0.0, False]")
st.change('sensor.ct_daikin_regolazione','weather_dependent_heating_fixed_cooling')
check('In Estate con regolazione fissa non scrive un setpoint sostitutivo', render(macro_curva), "['', None, 0.0, False]")

# Commutazione Onecta separata e con una sola richiesta in attesa.
cambio = """{% from 'hem_onecta.jinja' import cambio_onecta %}
{% set c=namespace() %}{% set _ = cambio_onecta(c) %}
{{ [c.in_corso,c.scrivi,c.confermato] }}"""
st.change(selected,'Estate')
st.set(requested,'Estate')
st.change(daikin,'heat')
st.attr(daikin,'hvac_modes',['off','heat','cool'])
st.change('sensor.ct_daikin_modalita_operativa','heating')
st.set('sensor.ct_controller_stato_feedback','Nessun comando in attesa')
st.set('input_text.hem_onecta_ultimo_cambio','')
check('La commutazione Onecta richiede abilitazione dedicata', render(cambio), '[False, False, False]')
st.set('input_boolean.hem_onecta_commutazione','on')
check('La commutazione non avviene con consenso PDC ON', render(cambio), '[True, False, False]')
st.change(P,'off')
check('Commutazione consentita con generatori OFF e feedback risolti', render(cambio), '[True, True, False]')
st.change(G,'on')
check('La guardia sospende anche la commutazione cloud', render(cambio), '[True, False, False]')
st.change(G,'off')
st.change('input_text.hem_onecta_ultimo_cambio','cooling')
check('Commutazione pendente non viene ripetuta', render(cambio), '[True, False, False]')
st.change(daikin,'cool')
st.change('sensor.ct_daikin_modalita_operativa','cooling')
check('Riscontro modalità Daikin riconcilia la commutazione', render(cambio), '[False, False, True]')

# La sola autorizzazione di presenza non scrive mai la centrale.
occupazione_pkg = yaml.safe_load((root/'packages/hem_occupazione.yaml').read_text())
fuori_template = occupazione_pkg['template'][0]['binary_sensor'][0]['state']
reset()
for entity,value in [
    ('input_boolean.hem_fuori_casa_da_inim','on'),('input_boolean.hem_fuori_casa_solo_inim','on'),
    ('input_boolean.hem_profili_ridotti_verificati','on'),('input_boolean.hem_ospiti','off'),
    ('input_select.hem_profilo_richiesto','Casa'),('alarm_control_panel.inim_smartliving','armed_away'),
    ('sensor.hem_presenza','Possibile assenza da confermare'),
]:
    st.set(entity,value)
st.set('sensor.inim_smartliving_active_scenario','Ins. Totale (Index 0)',{'active_scenario_index':0})
check('Totale verificato consente Fuori casa anche senza GPS', render(fuori_template), 'True')
st.change('alarm_control_panel.inim_smartliving','armed_night')
check('Inserimento Notte mai Fuori casa', render(fuori_template), 'False')
st.change('alarm_control_panel.inim_smartliving','armed_away')
st.change('input_boolean.hem_ospiti','on')
check('Ospiti prevale sullo scenario Totale', render(fuori_template), 'False')
st.change('input_boolean.hem_ospiti','off')
st.change('input_select.hem_profilo_richiesto','Vacanza')
check('Lo scenario non modifica il profilo Vacanza scelto', render(fuori_template), 'False')

# Fuori casa conserva i setpoint Giorno solo con surplus effettivo e PDC coerente.
reset()
v_fv_assenza = 'input_number.hem_fuori_casa_fv_soglia'
surplus_fv = 'sensor.ems_surplus_fv'
ridotti = 'input_boolean.hem_profili_ridotti_verificati'
consenso = 'binary_sensor.ct_daikin_consenso'
riscontro_dab = 'binary_sensor.ct_dab_rele'
daikin_operativa = 'sensor.ct_daikin_modalita_operativa'
for entita, valore in {
    'input_text.hem_schema':'5', requested:'Inverno', 'input_select.hem_profilo_richiesto':'Casa',
    ridotti:'on', 'binary_sensor.hem_fuori_casa_automatico':'on', 'input_boolean.hem_ospiti':'off',
    effective:'Inverno', consenso:'on', riscontro_dab:'off', daikin_operativa:'heating',
    'input_number.hem_fuori_casa_inverno':17.5, 'input_number.hem_vacanza_inverno':15,
    'input_number.ct_inverno_ingresso':20.5, 'input_number.ct_setpoint_notte':18.5,
    v_fv_assenza:1000, surplus_fv:1001,
}.items():
    st.set(entita,valore)
def target_ingresso(stagione='Inverno', notte=True):
    return render(macro_setpoint, stanza='ingresso', stagione=stagione, notte=notte)
check('Fuori casa automatico con PDC e surplus usa il Giorno', target_ingresso(), '20.5')
check('La plancia mantiene visibile l’assenza con target diurno', sense('sensor.ct_controller_profilo'), 'Fuori casa · Giorno FV')
check('Il profilo arriva al dispatcher come setpoint ordinario', prof(), ts[0]+'|temperature|20.5')
st.set(boost,f'Inverno|{int(NOW.timestamp())+1200}')
check('Il surplus non riabilita Boost durante Fuori casa', target_ingresso(), '20.5')
st.change(surplus_fv,1000)
check('Soglia esatta non attiva il Giorno', target_ingresso(), '17.5')
st.change(surplus_fv,'unavailable')
check('Surplus non disponibile usa il target Fuori casa', target_ingresso(), '17.5')
st.change(surplus_fv,1200)
st.change(v_fv_assenza,1300)
check('Cambiare la soglia modifica il criterio senza cambiare setpoint', target_ingresso(), '17.5')
st.change(v_fv_assenza,1000)
for entita, valore in (
    (consenso,'off'),(consenso,'unavailable'),(riscontro_dab,'on'),(G,'on'),(O,'on'),
    (daikin_operativa,'cooling'),('input_select.ct_controller_modo','Manuale'),
):
    precedente=st(entita)
    st.change(entita,valore)
    check(f'Fuori casa conserva il ridotto con {entita} {valore}', target_ingresso(), '17.5')
    st.change(entita,precedente)
st.change('input_select.hem_profilo_richiesto','Vacanza')
check('Vacanza prevale anche con surplus elevato', target_ingresso(), '15')
st.change('input_select.hem_profilo_richiesto','Assente')
check('Fuori casa manuale conserva il ridotto selezionato', target_ingresso(), '17.5')
st.change('input_select.hem_profilo_richiesto','Casa')
st.change(effective,'Estate')
st.set('input_boolean.hem_estate_verificata','on')
st.change(daikin_operativa,'cooling')
st.set('input_number.hem_fuori_casa_estate',28)
st.set('input_number.ct_estate_ingresso',25)
check('Estate confermata usa il proprio target Giorno', target_ingresso('Estate'), '25')
st.change(surplus_fv,200)
check('In Estate senza surplus torna al target ridotto di stagione', target_ingresso('Estate'), '28')

# Migrazione incrementale dei setpoint, con lettura dei globali installati.
migrazione = yaml.safe_load((root/'packages/hem_manutenzione.yaml').read_text())['script']['hem_configura']['sequence']
st.set('input_number.ct_setpoint_notte', 17.5)
st.set('input_number.ct_estate_notte', 27.5)
st.change('input_text.hem_schema','4')
check('Schema 4 può avviare la migrazione incrementale', render(migrazione[2]['value_template']), 'True')
soglia_fv = next(step for step in migrazione if any(
    step2.get('target', {}).get('entity_id') == 'input_number.hem_fuori_casa_fv_soglia'
    for step2 in step.get('then', [])))
check('Schema 4 inizializza la soglia Fuori casa', render(soglia_fv['if']), 'True')
check('Soglia di partenza Fuori casa', soglia_fv['then'][0]['data']['value'], 1000)
st.change('input_text.hem_schema','5')
check('Schema 5 migra le notti', render(migrazione[2]['value_template']), 'True')
check('Schema 5 non riscrive la soglia personalizzata', render(soglia_fv['if']), 'False')
fonti = {k:float(render(v)) for k,v in migrazione[3]['variables'].items()}
copia = next(step['repeat'] for step in migrazione if 'repeat' in step)
check('La migrazione comprende il Ripostiglio', len(copia['for_each']), 6)
for stanza in copia['for_each']:
    for step, stagione, valore in zip(copia['sequence'], ('inverno','estate'), (17.5,27.5)):
        item = type('Ripetizione', (), {'item': stanza})()
        check('Destinazione notte '+stagione+' '+stanza,
              render(step['target']['entity_id'], repeat=item), f'input_number.ct_{stagione}_notte_{stanza}')
        check('Copia il globale effettivo '+stagione+' '+stanza,
              float(render(step['data']['value'], **fonti)), valore)
st.change('input_number.ct_setpoint_notte','unavailable')
check('Migrazione sospesa se il valore sorgente è ignoto', render(migrazione[2]['value_template']), 'False')
st.set('input_number.ct_setpoint_notte', 17.5)
st.change('input_text.hem_schema','6')
check('Schema 6 tutela i valori personalizzati', render(migrazione[2]['value_template']), 'False')

# Sincronizzazione seriale. Il riscontro Inim non dipende dal context HA.
sync_template = """{% from 'hem_sincronizzazione.jinja' import sincronizzazione %}
{{ sincronizzazione('ingresso', termostato, memoria, riscontro) }}"""
clima = ts[0]
memoria = 'input_text.hem_sync_ingresso'
riscontro = 'sensor.hem_sync_riscontro_ingresso'
registro = 'input_text.ct_controller_retry_t1'
scelta = 'input_select.hem_profilo_richiesto'
richiesta = 'input_select.hem_modalita_richiesta'
effettiva = 'sensor.hem_modalita_effettiva'
ora_iniziale = NOW

def sincronizzazione():
    return json.loads(render(sync_template, termostato=clima, memoria=memoria, riscontro=riscontro))

def avvia_sync(stagione='Inverno', ora=12, giorno=21, notte=18.5):
    global NOW
    NOW = ora_iniziale.replace(hour=ora, minute=0, second=0)
    reset()
    modo = 'heat' if stagione == 'Inverno' else 'cool'
    st.set('input_text.hem_schema', '6')
    st.set(scelta, 'Casa')
    for entita in (richiesta, effettiva, 'input_select.modalita_climatica'):
        st.set(entita, stagione)
    st.set('input_boolean.hem_estate_verificata', 'on')
    st.set('input_datetime.ct_ora_notte', '23:00:00')
    st.set('input_datetime.ct_ora_mattina', '05:00:00')
    st.set(riscontro, modo)
    st.set(memoria, '')
    suffisso = stagione.lower()
    for i, stanza in enumerate(('ingresso','camera','cucina','cameretta','studio')):
        for chiave, valore in ((f'{suffisso}_{stanza}', giorno), (f'{suffisso}_notte_{stanza}', notte)):
            st.set('input_number.ct_'+chiave, valore, {'min': 12 if stagione == 'Inverno' else 20,
                                                       'max': 25 if stagione == 'Inverno' else 30})
        st.change(ts[i], modo)
        st.attr(ts[i], 'temperature', notte if ora >= 23 or ora < 5 else giorno)
    st.change(D, 'off')
    return sincronizzazione()

for stagione, ora, giorno, notte, valore, origine in (
    ('Inverno', 12, 21, 18.5, 21.5, 'tastiera Giorno'),
    ('Inverno', 23, 21, 18.5, 19, 'tastiera Notte'),
    ('Estate', 12, 25, 27, 24.5, 'climate.set_temperature Giorno'),
    ('Estate', 23, 25, 27, 26.5, 'climate.set_temperature Notte'),
):
    base = avvia_sync(stagione, ora, giorno, notte)
    check(f'{stagione} · osservazione allineata', base['azione'], 'osserva')
    st.set(memoria, base['firma'])
    st.attr(clima, 'temperature', valore)
    esterno = sincronizzazione()
    check(f'{stagione} · adotta {origine}', esterno['azione'], 'adotta')
    atteso = f'input_number.ct_{stagione.lower()}_{"notte_" if ora == 23 else ""}ingresso'
    check(f'{stagione} · destinazione {origine}', esterno['helper'], atteso)
    check(f'{stagione} · valore {origine}', esterno['valore'], valore)
    check(f'{stagione} · proposta HEM lascia spazio all’adozione', prof(), 'ATTESA')
    st.change(atteso, valore)
    check(f'{stagione} · nessun comando dopo la persistenza', prof(), 'ATTESA')

base = avvia_sync()
st.attr(clima, 'temperature', 22)
check('Riavvio: il primo valore divergente non viene adottato', sincronizzazione()['azione'], 'ambigua')
st.set(memoria, base['firma'])
st.set(riscontro, 'heat', age=1)
check('Riconnessione tra cicli invalida la base', sincronizzazione()['azione'], 'ambigua')
st.set(riscontro, 'Sospeso', age=1)
st.change(clima, 'unavailable')
check('Riconnessione: feedback non disponibile escluso', sincronizzazione()['azione'], 'sospesa')
st.set(riscontro, 'heat', age=1)
st.change(clima, 'heat')
check('Riconnessione: prima lettura valida divergente esclusa', sincronizzazione()['azione'], 'ambigua')

base = avvia_sync()
st.set(memoria, base['firma'])
st.set(registro, clima+'|temperature|21.0;'+str(int(NOW.timestamp()))+';1', age=1)
check('Conferma HEM pendente non adottata', sincronizzazione()['azione'], 'sospesa')
st.attr(clima, 'temperature', 22)
check('Modifica simultanea a scrittura HEM: origine ambigua', sincronizzazione()['azione'], 'ambigua')
st.set(registro, '', age=1)
check('Feedback tardivo dopo la conferma non modifica il profilo', sincronizzazione()['azione'], 'ambigua')
st.set('input_number.ct_inverno_ingresso', 22.5, {'min': 15, 'max': 25}, age=0)
check('Impostazione HEM attiva prevale sul feedback simultaneo', sincronizzazione()['azione'], 'ambigua')

base = avvia_sync()
st.set(memoria, base['firma'])
st.set('input_number.ct_inverno_notte_ingresso', 17.5, {'min': 12, 'max': 25}, age=0)
check('Modificare Notte durante Giorno non riscrive il climate', prof(), 'ATTESA')
st.attr(clima, 'temperature', 22)
check('Modificare un helper inattivo non disarma la fascia corrente', sincronizzazione()['azione'], 'adotta')

for inizio, fine, valore, fascia_attesa in ((22, 23, 19, 'notte_'), (4, 5, 21.5, '')):
    base = avvia_sync(ora=inizio)
    st.set(memoria, base['firma'])
    NOW = NOW.replace(hour=fine)
    st.attr(clima, 'temperature', valore)
    check(f'Alle {fine:02}:00 non adotta una modifica coincidente', sincronizzazione()['azione'], 'ambigua')
    check(f'Alle {fine:02}:00 ricalcola l’helper della fascia',
          sincronizzazione()['helper'], 'input_number.ct_inverno_'+fascia_attesa+'ingresso')

base = avvia_sync(ora=23)
st.set(memoria, base['firma'])
st.set('input_text.hem_boost_ingresso', f'Inverno|{int(NOW.timestamp())+120}', age=1)
st.attr(clima, 'temperature', 25)
check('Boost non modifica il target ordinario', sincronizzazione()['azione'], 'ambigua')
NOW += dt.timedelta(minutes=3)
check('Termine Boost scarta il valore Boost come input esterno', sincronizzazione()['azione'], 'ambigua')
check('Termine Boost riallinea alla Notte individuale', prof(), clima+'|temperature|18.5')
for blocco, stato in ((O,'on'),(G,'on'),(richiesta,'Estate'),(effettiva,'Transizione Estate'),
                      (scelta,'Assente'),(scelta,'Vacanza'),(richiesta,'OFF'),(richiesta,'Solo ACS')):
    base = avvia_sync()
    st.set(memoria, base['firma'])
    st.set(blocco, stato, age=0)
    st.attr(clima, 'temperature', 22)
    check(f'Sincronizzazione sospesa con {blocco} = {stato}', sincronizzazione()['azione'], 'ambigua')
base = avvia_sync()
st.set(memoria, base['firma'])
st.set(O, 'off', age=1)
st.attr(clima, 'temperature', 22)
check('Riconsegna dopo dissipazione invalida la base precedente', sincronizzazione()['azione'], 'ambigua')
st.set(clima, 'cool', st[clima].attributes, age=1)
check('Cambio nativo heat/cool comporta riallineamento stagionale', prof(), clima+'|state|heat')
st.change(clima, 'heat')
st.attr(clima, 'preset_mode', 'auto')
check('Cambio nativo preset comporta ritorno a manual', prof(), clima+'|preset_mode|manual')
NOW = ora_iniziale

plancia = (root/'plancia-hem.yaml').read_text()
check('Cinque controlli nativi attivi nelle dieci etichette temperatura e setpoint',
      len(re.findall(r'action: more-info\n +entity: climate\.inim_smartliving_thermostat_[1-5]\b', plancia)), 10)
check('Nessuna entità climate ipotizzata per Ripostiglio', 'climate.inim_smartliving_thermostat_6' in plancia, False)
mappa_sync = "{% from 'hem_mappa.jinja' import stanze_termostati %}{% set m = namespace(valori={}) %}{% set _ = stanze_termostati(m) %}{{ m.valori.keys()|list }}"
check('Ripostiglio escluso dalla sincronizzazione e dai comandi clima', 'stanzino' in render(mappa_sync), False)
check('La plancia amministrativa sostituisce la sottovista informativa', '/hem-inim/scenari' in plancia and 'path: scenari-inim' not in plancia, True)
admin_ui = (root/'opzionali/plancia-inim-admin.yaml').read_text()
check('Tre scenari mediati dal backend', admin_ui.count('perform_action: hem_inim.inserisci'), 3)
check('Il disinserimento è disponibile soltanto nella plancia amministrativa',
      'scenario: disinserito' in admin_ui and 'scenario: disinserito' not in plancia, True)
check('I pulsanti Inim richiedono conferma esplicita', admin_ui.count('confirmation:'), 3)
check('Nessun comando diretto di disinserimento o Blocco GAS nelle plance HEM',
      any(pattern in plancia+admin_ui for pattern in ('alarm_control_panel.alarm_disarm','button.inim_smartliving_scenario_2','Blocco GAS')), False)

text=f'{len(results)} casi Jinja simulati PASS; {compiled} template compilati (inclusi dashboard).\n'+'\n'.join(results)+'\nLimiti: ambiente Jinja simulato; nessun avvio HA Core o comando su hardware.\n';print(text, end="")
