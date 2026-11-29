// Le entità di Home Assistant che la scheda dell'impianto legge, con i nomi di partenza.
// Nessuna dipendenza da Lit: serve anche all'editor e alle prove.

/** Entità lette dalla scheda. Tutte facoltative: i valori predefiniti sono quelli dell'impianto di casa. */
export interface PlantEntities {
  boiler_top: string;
  boiler_bottom: string;
  solar_power: string;
  /** potenza ceduta ai termosifoni (kW): portata della pompa x (mandata - ritorno) */
  heating_power: string;
  collector_temp: string;
  puffer: string;
  stove_state: string;
  /** stagione impostata sulla caldaia (Estate/Inverno), facoltativa */
  season?: string;
  stove_water: string;
  smoke: string;
  flame: string;
  power: string;
  water_pressure: string;
  brazier_pressure: string;
  extractor: string;
  pump: string;
  alarm: string;
  /** input_boolean acceso quando, dopo un allarme, la caldaia aspetta il ripristino dello stato di prima */
  restore_pending: string;
  /** script che azzera l'allarme e rimette caldaia, cronotermostato e termostato com'erano */
  restore_script: string;
  set_boiler: string;
  set_water: string;
  starts_today: string;
  starts_yesterday: string;
  standby_today: string;
  work_hours_today: string;
  request_heating: string;
  /** riserva di pellet (sta per finire) */
  pellet_reserve: string;
  /** pellet esaurito */
  pellet_empty: string;
  /** coperchio del serbatoio pellet aperto */
  pellet_open: string;
  /** acceso quando la pompa del collettore solare è in funzione */
  collector_pump: string;
  /** potenza (W) letta sull'alimentazione della centralina solare: con la pompa del collettore in marcia circa 32 W */
  collector_power: string;
  /** stima del consumo di pellet (kg) di oggi, della settimana e del mese */
  pellet_today: string;
  pellet_week: string;
  pellet_month: string;
  /** totale stimato del pellet consumato (kg) e riferimento del serbatoio: chili e totale stimato nel momento dell'ultimo carico o misura */
  pellet_total: string;
  pellet_ref_kg: string;
  pellet_ref_total: string;
  /** peso di un sacco (kg) */
  pellet_bag: string;
  /** temperatura misurata in ingresso alla serpentina solare dell'accumulo (fluido caldo dal collettore) */
  coil_solar_in: string;
  /** temperatura misurata in uscita dalla serpentina solare (ritorno al collettore) */
  coil_solar_out: string;
  /** sonde ESP32 nei pozzetti del CLESS: coil_integ_in = pozzetto c di destra (generatore), coil_integ_out = pozzetto b di sinistra (minima per il riscaldamento) */
  coil_integ_in: string;
  coil_integ_out: string;
  /** massima prevista del collettore oggi e massima gia' raggiunta */
  panel_max: string;
  panel_max_today: string;
  /** sonda S. BOILER: lettura della caldaia oppure, senza Internet, stima dalla sonda del pozzetto */
  puffer_effective: string;
  /** CLESS: pozzetti b e c del lato riscaldamento (sinistra), letti dalla caldaia quando le sue sonde saranno montate */
  puffer_left_b: string;
  puffer_left_c: string;
  /** acqua calda sanitaria, sonde sui tubi della centralina: calda miscelata verso le utenze, fredda dalla rete, prelievo in corso e calo dell'ultimo prelievo */
  dhw_hot: string;
  dhw_cold: string;
  dhw_draw: string;
  dhw_drop: string;
  /** portata (L/min, solo durante il prelievo) e potenza (kW) dell'acqua calda, da ha-packages/acqua_calda_consumi.yaml */
  dhw_flow: string;
  dhw_power: string;
  /** il termostato del riscaldamento (modalita', con soglia e attesa del puffer) e il suo "sta scaldando" */
  thermo_mode: string;
  heat_call: string;
  /** irraggiamento sul piano dei collettori: misurato dalla stazione, previsto da Open-Meteo, osservato dal satellite; nuvolosita' prevista */
  gti_station: string;
  gti_forecast: string;
  gti_satellite: string;
  cloud_forecast: string;
  /** irraggiamento orizzontale: stazione originale e corretta, stimato dall'allsky, e copertura nuvolosa dell'allsky */
  irr_station_raw: string;
  irr_station_corrected: string;
  allsky_irradiance: string;
  allsky_cloud: string;
  /** sole: libero dalle nuvole (allsky), analisi dell'allsky, sopra il terreno, elevazione del terreno e posizione del sole */
  allsky_sun_free: string;
  allsky_analysis: string;
  sun_above_horizon: string;
  horizon_elevation: string;
  sun: string;
  /** cronotermostato settimanale acceso e programma attivo adesso */
  crono_master: string;
  program_active: string;
  /** nessuno in casa (iCloud3 + Wi-Fi), spegnimento per assenza: attivo, fatto, ospiti, minuti */
  away: string;
  away_enabled: string;
  away_flag: string;
  away_guests: string;
  away_minutes: string;
}

export const DEFAULT_ENTITIES: PlantEntities = {
  boiler_top: "sensor.boiler_solare_alto_stimato",
  boiler_bottom: "sensor.boiler_solare_basso_stimato",
  solar_power: "sensor.solare_termico_potenza",
  heating_power: "sensor.termosifoni_potenza",
  collector_temp: "sensor.solare_collettore",
  puffer: "sensor.casale_temperatura_boiler",
  stove_state: "sensor.casale_stato",
  season: "sensor.garage_casale_stagione",
  stove_water: "sensor.casale_temperatura_acqua",
  smoke: "sensor.casale_temperatura_fumi",
  flame: "sensor.casale_temperatura_fiamma",
  power: "sensor.casale_potenza_reale",
  water_pressure: "sensor.casale_pressione_acqua",
  brazier_pressure: "sensor.casale_pressione_braciere",
  extractor: "sensor.casale_estrattore_fumi",
  pump: "sensor.casale_pompa_acqua",
  alarm: "sensor.casale_allarme",
  restore_pending: "input_boolean.caldaia_ripristino_in_attesa",
  restore_script: "script.caldaia_ripristina_dopo_allarme",
  set_boiler: "number.casale_setpoint_boiler",
  set_water: "climate.casale_acqua",
  starts_today: "sensor.caldaia_accensioni_oggi",
  starts_yesterday: "sensor.caldaia_accensioni_ieri",
  standby_today: "sensor.caldaia_stand_by_oggi",
  work_hours_today: "sensor.caldaia_ore_in_lavoro_oggi",
  request_heating: "binary_sensor.caldaia_richiesta_riscaldamento",
  pellet_reserve: "binary_sensor.casale_riserva_legna",
  pellet_empty: "binary_sensor.garage_casale_pellet_vuoto",
  pellet_open: "binary_sensor.garage_casale_serbatoio_pellet_aperto",
  collector_pump: "binary_sensor.caldaia_pompa_collettore_attiva",
  collector_power: "sensor.garage_centralina_solare_pompe_potenza",
  pellet_today: "sensor.caldaia_pellet_oggi",
  pellet_week: "sensor.caldaia_pellet_settimana",
  pellet_month: "sensor.caldaia_pellet_mese",
  pellet_total: "sensor.caldaia_pellet_stimato_totale",
  pellet_ref_kg: "input_number.caldaia_pellet_kg_riferimento",
  pellet_ref_total: "input_number.caldaia_pellet_totale_riferimento",
  pellet_bag: "input_number.caldaia_pellet_sacco_kg",
  coil_solar_in: "sensor.solare_termico_solare_serpentina_ingresso",
  coil_solar_out: "sensor.solare_termico_solare_serpentina_uscita",
  coil_integ_in: "sensor.locale_caldaia_solare_termico_puffer_generatore",
  coil_integ_out: "sensor.locale_caldaia_solare_termico_puffer_minima_riscaldamento",
  panel_max: "sensor.solare_pannello_massima_prevista",
  panel_max_today: "sensor.solare_pannello_massima_oggi",
  puffer_effective: "sensor.puffer_temperatura_effettiva",
  puffer_left_b: "",
  puffer_left_c: "",
  dhw_hot: "sensor.locale_caldaia_centralina_caldaia_acs_miscelata",
  dhw_cold: "sensor.locale_caldaia_centralina_caldaia_acs_fredda",
  dhw_draw: "binary_sensor.locale_caldaia_centralina_caldaia_acqua_calda_prelievo",
  dhw_drop: "sensor.locale_caldaia_centralina_caldaia_acqua_calda_calo_ultimo_prelievo",
  dhw_flow: "sensor.acqua_calda_portata",
  dhw_power: "sensor.acqua_calda_potenza",
  thermo_mode: "sensor.termostato_riscaldamento_modalita",
  heat_call: "binary_sensor.termostato_riscaldamento_sta_scaldando",
  gti_station: "sensor.solare_termico_irraggiamento_sul_piano",
  gti_forecast: "sensor.open_meteo_irraggiamento_previsto_sul_piano",
  gti_satellite: "sensor.open_meteo_irraggiamento_osservato_dal_satellite",
  cloud_forecast: "sensor.open_meteo_nuvolosita",
  irr_station_raw: "sensor.esterno_e_garage_stazione_meteo_sqm_irraggiamento_solare_stimato",
  irr_station_corrected: "sensor.irraggiamento_stazione_corretto",
  allsky_irradiance: "sensor.allsky_irraggiamento_stimato",
  allsky_cloud: "sensor.allsky_copertura_equivalente",
  allsky_sun_free: "binary_sensor.allsky_sole_libero",
  allsky_analysis: "sensor.allsky_analisi",
  sun_above_horizon: "binary_sensor.sole_sopra_l_orizzonte",
  horizon_elevation: "sensor.sole_elevazione_orizzonte",
  sun: "sun.sun",
  crono_master: "switch.casale_cronotermostato_settimanale",
  program_active: "binary_sensor.caldaia_programma_attivo_ora",
  away: "binary_sensor.caldaia_nessuno_in_casa",
  away_enabled: "input_boolean.caldaia_assenza_attiva",
  away_flag: "input_boolean.caldaia_assenza_ha_spento",
  away_guests: "input_boolean.caldaia_assenza_ospiti",
  away_minutes: "input_number.caldaia_assenza_minuti",
};
