"""Prove offline del backend HEM con Home Assistant e centrale simulati."""

import asyncio
from enum import IntEnum
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace as NS
import unittest
from unittest.mock import AsyncMock, patch


class ServiceValidationError(Exception):
    pass


class Unauthorized(Exception):
    def __init__(self, *, context):
        super().__init__(context)


class ArmMode(IntEnum):
    AWAY = 1
    DISARM = 4


class AreaMode(IntEnum):
    NONE = 0
    AWAY = 1
    DISARMED = 4


INIM = 'custom_components.inim_smartliving_alarm'
MODULI = {
    'voluptuous': NS(Schema=lambda value: value, Required=lambda value: value, In=lambda values: values),
    'homeassistant.exceptions': NS(ServiceValidationError=ServiceValidationError, Unauthorized=Unauthorized),
    'homeassistant.helpers': NS(
        config_validation=NS(empty_config_schema=lambda domain: {}),
        entity_registry=NS(async_get=lambda hass: hass.registro),
    ),
    'homeassistant.helpers.service': NS(
        async_register_admin_service=lambda hass, *args, **kwargs: hass.registra_admin(*args, **kwargs)
    ),
    INIM+'.const': NS(
        CONF_ZONES_NOT_READY='zones_not_ready', DATA_COORDINATOR='coordinator',
        DEFAULT_ZONES_NOT_READY='refuse', DOMAIN='inim_smartliving_alarm', ZONES_NOT_READY_REFUSE='refuse',
    ),
    INIM+'.protocol.commands': NS(ArmMode=ArmMode),
    INIM+'.protocol.status': NS(AreaMode=AreaMode),
    INIM+'.protocol.errors': NS(ProtocolError=ValueError),
    INIM+'.protocol.config': NS(decode_scenario_records=lambda records, modello: records),
    INIM+'.selection': NS(panel_config=lambda data: data),
    INIM+'.stored_config': NS(
        SCENARIO_RECORDS='scenario_records',
        raw_block=lambda config, key: config.get(key),
        scenario_label=lambda config, number: config['nomi'][number-1],
        stored_model=lambda config: config.get('modello'),
    ),
}
SPEC = importlib.util.spec_from_file_location(
    'hem_inim', Path(__file__).parent/'custom_components/hem_inim/__init__.py'
)
hem_inim = importlib.util.module_from_spec(SPEC)
with patch.dict(sys.modules, MODULI):
    SPEC.loader.exec_module(hem_inim)


class ScenariInim(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        backend = 'inim_smartliving_alarm'
        self.aree = NS(modes={area: AreaMode.DISARMED for area in (1, 2, 3)}, alarm=set())
        self.panel = NS(areas=self.aree, active_scenario=2)
        self.coordinator = NS(data=NS(status=self.panel), last_update_success=True)
        self.scenario = NS(state='Disinserito', attributes={'active_scenario_index': 2})
        self.stati = {
            hem_inim.SCENARIO_ATTIVO: self.scenario,
            # Un button mai premuto parte da unknown.
            'button.inim_smartliving_scenario_0': NS(state='unknown'),
            'button.inim_smartliving_scenario_1': NS(state='unknown'),
            'button.inim_smartliving_scenario_2': NS(state='unknown'),
        }
        self.voci = {e: NS(platform=backend, config_entry_id='centrale') for e in self.stati}
        self.entry = NS(options={}, data={
            'modello': True, 'nomi': ['Ins. Totale', 'Ins. Notte', 'Disinserito'],
            'scenario_records': [
                NS(area_modes={1: ArmMode.AWAY, 2: ArmMode.AWAY, 3: ArmMode.AWAY}, output=0),
                NS(area_modes={1: ArmMode.AWAY, 2: ArmMode.DISARM, 3: ArmMode.AWAY}, output=0),
                NS(area_modes={1: ArmMode.DISARM, 2: ArmMode.DISARM, 3: ArmMode.DISARM}, output=0),
            ],
        })
        self.press = AsyncMock()
        self.hass = NS(
            data={backend: {'centrale': {'coordinator': self.coordinator}}},
            states=self.stati,
            registro=NS(async_get=self.voci.get),
            config_entries=NS(async_get_entry=lambda _: self.entry),
            services=NS(async_call=self.press),
            registra_admin=self.registra_admin,
        )
        self.assertTrue(await hem_inim.async_setup(self.hass, {}))

    def registra_admin(self, domain, name, handler, *, schema):
        self.assertEqual((domain, name), ('hem_inim', 'inserisci'))
        self.scenari = schema['scenario']

        async def esegui(scenario, utente='admin'):
            if scenario not in self.scenari:
                raise ServiceValidationError('Scenario fuori schema')
            if utente not in ('admin', None):
                raise Unauthorized(context=utente)
            await handler(NS(data={'scenario': scenario}, context=NS(user_id=utente)))

        self.inserisci = esegui

    def aggiorna_feedback(self, indice):
        self.panel.active_scenario = indice
        self.scenario.attributes['active_scenario_index'] = indice
        self.aree.modes = {area: AreaMode(modo) for area, modo in
                           self.entry.data['scenario_records'][indice].area_modes.items()}

    async def test_totale_conferma_e_seconda_richiesta_idempotente(self):
        self.press.side_effect = lambda *a, **kw: self.aggiorna_feedback(0)
        await self.inserisci('totale')
        await self.inserisci('totale')
        self.press.assert_awaited_once()
        self.assertEqual(self.press.await_args.args, (
            'button', 'press', {'entity_id': 'button.inim_smartliving_scenario_0'},
        ))
        self.assertEqual(self.press.await_args.kwargs['context'].user_id, 'admin')

    async def test_notte_controlla_perimetrale_e_sensori_casa(self):
        def feedback_incongruente(*args, **kwargs):
            self.aggiorna_feedback(1)
            self.aree.modes[3] = AreaMode.DISARMED

        self.press.side_effect = feedback_incongruente
        with patch.object(hem_inim, 'ATTESA_FEEDBACK', 0), self.assertRaisesRegex(
            ServiceValidationError, 'aree non confermati'
        ):
            await self.inserisci('notte')
        self.assertEqual(self.aree.modes[2], AreaMode.DISARMED)
        self.press.side_effect = lambda *a, **kw: self.aggiorna_feedback(1)
        await self.inserisci('notte')
        self.assertEqual(self.aree.modes[3], AreaMode.AWAY)

    async def test_timestamp_del_pulsante_non_conferma(self):
        with patch.object(hem_inim, 'ATTESA_FEEDBACK', 0), self.assertRaisesRegex(
            ServiceValidationError, 'non confermati'
        ):
            await self.inserisci('totale')
        self.press.assert_awaited_once()

    async def test_rifiuto_della_centrale_preserva_diagnostica(self):
        self.press.side_effect = ServiceValidationError('Zone non pronte')
        with self.assertRaisesRegex(ServiceValidationError, 'Zone non pronte'):
            await self.inserisci('totale')

    async def test_pulsante_non_disponibile(self):
        self.stati['button.inim_smartliving_scenario_0'].state = 'unavailable'
        with self.assertRaisesRegex(ServiceValidationError, 'non disponibile'):
            await self.inserisci('totale')
        self.press.assert_not_awaited()

    async def test_perimetrale_sconosciuto(self):
        self.aree.modes.pop(3)
        with self.assertRaisesRegex(ServiceValidationError, 'non disponibile'):
            await self.inserisci('notte')
        self.press.assert_not_awaited()

    async def test_programmazione_variata_o_zone_ignorate(self):
        scenario = self.entry.data['scenario_records'][1]
        scenario.output = 7
        with self.assertRaisesRegex(ServiceValidationError, 'Scenario Inim modificato'):
            await self.inserisci('notte')
        scenario.output = 0
        self.entry.options['zones_not_ready'] = 'warn'
        with self.assertRaisesRegex(ServiceValidationError, 'zone non pronte'):
            await self.inserisci('notte')
        self.press.assert_not_awaited()

    async def test_autorizzazione_e_scenario_non_esposto(self):
        for scenario in ('totale', 'notte', 'disinserito'):
            for utente in ('ospite', None):
                with self.assertRaises(Unauthorized):
                    await self.inserisci(scenario, utente)
        with self.assertRaisesRegex(ServiceValidationError, 'fuori schema'):
            await self.inserisci('blocco_gas')
        self.press.assert_not_awaited()

    async def test_disinserimento_con_allarme_attivo(self):
        self.aggiorna_feedback(0)
        self.aree.alarm = {1}
        self.entry.options['zones_not_ready'] = 'warn'
        self.press.side_effect = lambda *a, **kw: self.aggiorna_feedback(2)
        await self.inserisci('disinserito')
        await self.inserisci('disinserito')
        self.press.assert_awaited_once()
        self.assertEqual(self.press.await_args.args, (
            'button', 'press', {'entity_id': 'button.inim_smartliving_scenario_2'},
        ))

    async def test_disinserimento_rifiuta_una_programmazione_che_inserisce(self):
        self.aggiorna_feedback(0)
        self.entry.data['scenario_records'][2].area_modes[3] = ArmMode.AWAY
        with self.assertRaisesRegex(ServiceValidationError, 'Scenario Inim modificato'):
            await self.inserisci('disinserito')
        self.press.assert_not_awaited()

    async def test_disinserimento_non_confermato_con_area_ancora_inserita(self):
        self.aggiorna_feedback(0)

        def feedback_incongruente(*args, **kwargs):
            self.aggiorna_feedback(2)
            self.aree.modes[3] = AreaMode.AWAY

        self.press.side_effect = feedback_incongruente
        with patch.object(hem_inim, 'ATTESA_FEEDBACK', 0), self.assertRaisesRegex(
            ServiceValidationError, 'non confermati'
        ):
            await self.inserisci('disinserito')
        self.press.assert_awaited_once()

    async def test_due_inserimenti_concorrenti(self):
        scrittura = asyncio.Event()
        continua = asyncio.Event()

        async def prima_scrittura(*args, **kwargs):
            scrittura.set()
            await continua.wait()
            self.aggiorna_feedback(0)

        self.press.side_effect = prima_scrittura
        task = asyncio.create_task(self.inserisci('totale'))
        await scrittura.wait()
        try:
            with self.assertRaisesRegex(ServiceValidationError, 'già in corso'):
                await self.inserisci('notte')
        finally:
            continua.set()
            await task
        self.press.assert_awaited_once()


if __name__ == '__main__':
    unittest.main()
