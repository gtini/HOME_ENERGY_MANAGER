"""Scenari Inim riservati agli amministratori, con riscontro della centrale."""

import asyncio

import voluptuous as vol
from homeassistant.exceptions import ServiceValidationError, Unauthorized
from homeassistant.helpers import config_validation as cv, entity_registry
from homeassistant.helpers.service import async_register_admin_service

from custom_components.inim_smartliving_alarm.const import (
    CONF_ZONES_NOT_READY,
    DATA_COORDINATOR,
    DEFAULT_ZONES_NOT_READY,
    DOMAIN as INIM,
    ZONES_NOT_READY_REFUSE,
)
from custom_components.inim_smartliving_alarm.protocol.commands import ArmMode
from custom_components.inim_smartliving_alarm.protocol.config import decode_scenario_records
from custom_components.inim_smartliving_alarm.protocol.errors import ProtocolError
from custom_components.inim_smartliving_alarm.protocol.status import AreaMode
from custom_components.inim_smartliving_alarm.selection import panel_config
from custom_components.inim_smartliving_alarm.stored_config import (
    SCENARIO_RECORDS,
    raw_block,
    scenario_label,
    stored_model,
)

DOMAIN = "hem_inim"
CONFIG_SCHEMA = cv.empty_config_schema(DOMAIN)
SCENARIO_ATTIVO = "sensor.inim_smartliving_active_scenario"
ATTESA_FEEDBACK = 30
SCENARI = {
    "totale": (0, "Ins. Totale", {1: ArmMode.AWAY, 2: ArmMode.AWAY, 3: ArmMode.AWAY}),
    "notte": (1, "Ins. Notte", {1: ArmMode.AWAY, 2: ArmMode.DISARM, 3: ArmMode.AWAY}),
    "disinserito": (2, "Disinserito", dict.fromkeys((1, 2, 3), ArmMode.DISARM)),
}


def _verifica_programmazione(entry, indice, nome, atteso, disinserimento):
    """Sospende i comandi se è cambiata la programmazione letta da Inim."""
    config = panel_config(entry.data)
    modello = stored_model(config)
    record = raw_block(config, SCENARIO_RECORDS)
    if modello is None or record is None:
        raise ServiceValidationError("Programmazione Inim non disponibile.")
    try:
        scenario = decode_scenario_records(record, modello)[indice]
    except (ProtocolError, IndexError) as err:
        raise ServiceValidationError("Programmazione Inim non leggibile.") from err
    if scenario.area_modes != atteso or scenario.output != 0 or scenario_label(config, indice + 1) != nome:
        raise ServiceValidationError("Scenario Inim modificato. Verificare nome, aree e uscite in SmartLeague.")
    if (
        not disinserimento
        and entry.options.get(CONF_ZONES_NOT_READY, DEFAULT_ZONES_NOT_READY) != ZONES_NOT_READY_REFUSE
    ):
        raise ServiceValidationError("In Inim abilitare il rifiuto dell’inserimento con zone non pronte.")


def _riscontro(hass, coordinator, indice, atteso, disinserimento):
    """Usa il sensore scenario e i modi di tutte le aree letti dal coordinatore."""
    scenario = hass.states.get(SCENARIO_ATTIVO)
    if scenario is None or scenario.state in ("unknown", "unavailable"):
        return False
    if not coordinator.last_update_success or coordinator.data is None:
        return False
    stato = coordinator.data.status
    return (
        scenario.attributes.get("active_scenario_index") == indice
        and stato.active_scenario == indice
        and (disinserimento or not stato.areas.alarm)
        and all(stato.areas.modes.get(area) == AreaMode(modo) for area, modo in atteso.items())
    )


async def async_setup(hass, config):
    """Registra soltanto gli scenari verificati per questo impianto."""
    occupato = asyncio.Lock()

    async def inserisci(call):
        if call.context.user_id is None:
            raise Unauthorized(context=call.context)
        if occupato.locked():
            raise ServiceValidationError("Verifica di uno scenario Inim già in corso.")
        async with occupato:
            indice, nome, atteso = SCENARI[call.data["scenario"]]
            disinserimento = all(modo == ArmMode.DISARM for modo in atteso.values())
            pulsante = f"button.inim_smartliving_scenario_{indice}"
            registro = entity_registry.async_get(hass)
            entita = registro.async_get(pulsante)
            sensore = registro.async_get(SCENARIO_ATTIVO)
            if (
                entita is None or entita.platform != INIM or entita.config_entry_id is None
                or sensore is None or sensore.platform != INIM
                or sensore.config_entry_id != entita.config_entry_id
            ):
                raise ServiceValidationError("Pulsante o sensore scenario Inim non configurato.")
            entry = hass.config_entries.async_get_entry(entita.config_entry_id)
            collegamento = hass.data.get(INIM, {}).get(entita.config_entry_id, {})
            coordinator = collegamento.get(DATA_COORDINATOR)
            stato_pulsante = hass.states.get(pulsante)
            scenario_attivo = hass.states.get(SCENARIO_ATTIVO)
            if (
                entry is None or coordinator is None or coordinator.data is None
                or not coordinator.last_update_success
                or stato_pulsante is None or stato_pulsante.state == "unavailable"
                or scenario_attivo is None or scenario_attivo.state in ("unknown", "unavailable")
                or any(coordinator.data.status.areas.modes.get(area, AreaMode.NONE) == AreaMode.NONE
                       for area in atteso)
            ):
                raise ServiceValidationError("Feedback Inim o comando non disponibile.")
            _verifica_programmazione(entry, indice, nome, atteso, disinserimento)
            # Allarme attivo e zone non pronte non devono impedire il disinserimento.
            if not disinserimento and coordinator.data.status.areas.alarm:
                raise ServiceValidationError("Inserimento sospeso: allarme attivo in centrale.")
            if _riscontro(hass, coordinator, indice, atteso, disinserimento):
                return

            # Inim controlla le zone, segnala il rifiuto e aggiorna il coordinatore.
            # Il risultato del pulsante e il suo timestamp non confermano le aree.
            await hass.services.async_call(
                "button", "press", {"entity_id": pulsante},
                context=call.context, blocking=True,
            )
            limite = asyncio.get_running_loop().time() + ATTESA_FEEDBACK
            while not _riscontro(hass, coordinator, indice, atteso, disinserimento):
                if asyncio.get_running_loop().time() >= limite:
                    raise ServiceValidationError(
                        f"{nome}: scenario e aree non confermati. Controllare la centrale."
                    )
                await asyncio.sleep(1)

    async_register_admin_service(
        hass, DOMAIN, "inserisci", inserisci,
        schema=vol.Schema({vol.Required("scenario"): vol.In(SCENARI)}),
    )
    return True
