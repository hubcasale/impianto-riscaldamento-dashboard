"""Lettura diretta via Bluetooth di una caldaia/stufa con modulo Micronova T009/Navel (Nobis, Agua IOT).

Rifa' dentro l'ESP32 il dialogo che l'integrazione di Home Assistant fa attraverso un proxy:
servizio Nordic UART, messaggi JSON con intestazione "JSON" + lunghezza, comandi Identity,
GetBufferId e GetBufferReading. Questa versione legge soltanto: non scrive nessun registro.
I valori grezzi dei registri si leggono dalle lambda con id(...).reg(offset).
"""
import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import ble_client
from esphome.const import CONF_ID

DEPENDENCIES = ["ble_client"]
AUTO_LOAD = ["json"]

CONF_IDENTITY = "identity"
CONF_SECURITY_CODE = "security_code"

nobis_ns = cg.esphome_ns.namespace("nobis_ble")
NobisBle = nobis_ns.class_("NobisBle", cg.PollingComponent, ble_client.BLEClientNode)

CONFIG_SCHEMA = (
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(NobisBle),
            cv.Required(CONF_IDENTITY): cv.string_strict,
            cv.Required(CONF_SECURITY_CODE): cv.string_strict,
        }
    )
    .extend(cv.polling_component_schema("30s"))
    .extend(ble_client.BLE_CLIENT_SCHEMA)
)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await ble_client.register_ble_node(var, config)
    cg.add(var.set_identity(config[CONF_IDENTITY]))
    cg.add(var.set_security_code(config[CONF_SECURITY_CODE]))
