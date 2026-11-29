"""Prova offline dei template dei pacchetti di Home Assistant (ha-packages/) con un motore Jinja e stati simulati.
Uso: python3 test-ha/test_templates.py   (richiede PyYAML e jinja2)"""
import datetime as dt
import sys
import types
import yaml
from jinja2 import Environment

PKG = yaml.safe_load(open("ha-packages/caldaia_contatori.yaml"))
BOILER = yaml.safe_load(open("ha-packages/boiler_solare.yaml"))


def find(domain, name, pkg=None):
    for item in (pkg or PKG)["template"]:
        for e in item.get(domain, []):
            if e["name"] == name:
                return e
    raise KeyError(name)


def make_env(states, attrs, now, changed=None):
    env = Environment()

    def st(eid):
        return states.get(eid, "unknown")

    def is_state(eid, v):
        return st(eid) == v

    def is_number(v):
        try:
            float(v)
            return True
        except (TypeError, ValueError):
            return False

    def state_attr(eid, a):
        return attrs.get((eid, a))

    import math
    env.filters['as_datetime'] = lambda v, d=None: dt.datetime.fromisoformat(v) if isinstance(v, str) else d
    env.filters['as_local'] = lambda v: v
    env.globals.update(sin=math.sin, cos=math.cos, tan=math.tan, sqrt=math.sqrt, pi=math.pi, e=math.e, asin=math.asin, acos=math.acos, atan=math.atan, atan2=math.atan2)
    class _Dom:
        def __init__(self, dom): self._d = dom
        def __getattr__(self, name):
            eid = f"{self._d}.{name}"
            return types.SimpleNamespace(state=st(eid), last_changed=(changed or {}).get(eid, now)) if eid in states else None

    class _States:
        def __call__(self, eid): return st(eid)
        def __getattr__(self, dom): return _Dom(dom)

    env.globals.update(timedelta=dt.timedelta, states=_States(), is_state=is_state, is_number=is_number, state_attr=state_attr, now=lambda: now)
    return env


def render(tpl, states, attrs=None, now=None, this_state=None, extra=None, this_attrs=None, changed=None):
    now = now or dt.datetime(2026, 10, 5, 6, 0)  # lunedi
    env = make_env(states, attrs or {}, now, changed or {})
    this = types.SimpleNamespace(state=this_state, attributes=this_attrs or {})
    return env.from_string(tpl).render(this=this, **(extra or {})).strip()


fails = 0


def check(label, got, want):
    global fails
    ok = got.lower() == want.lower() if isinstance(got, str) and isinstance(want, str) else got == want
    fails += 0 if ok else 1
    print(("ok   " if ok else "FAIL ") + label + ("" if ok else f"  -> ottenuto {got!r}, atteso {want!r}"))


# ---------------------------------------------------------------- programma attivo ora
prog = find("binary_sensor", "Caldaia programma attivo ora")["state"]
days_mon_sat = {f"switch.casale_crono_p1_{d}": "on" for d in ["lunedi", "martedi", "mercoledi", "giovedi", "venerdi", "sabato"]}
base = {"switch.casale_cronotermostato_settimanale": "on", "time.casale_crono_p1_accensione": "05:30:00", "time.casale_crono_p1_spegnimento": "08:00:00", **days_mon_sat}
LUN = dt.datetime(2026, 10, 5)  # lunedi
check("programma: lunedi 06:00 dentro P1", render(prog, base, now=LUN.replace(hour=6)), "True")
check("programma: lunedi 05:20 prima di P1", render(prog, base, now=LUN.replace(hour=5, minute=20)), "False")
check("programma: lunedi 08:00 fine esclusa", render(prog, base, now=LUN.replace(hour=8)), "False")
check("programma: domenica 06:00 giorno spento", render(prog, base, now=dt.datetime(2026, 10, 4, 6)), "False")
off_master = {**base, "switch.casale_cronotermostato_settimanale": "off"}
check("programma: cronotermostato spento", render(prog, off_master, now=LUN.replace(hour=6)), "False")
wrap = {"switch.casale_cronotermostato_settimanale": "on", "time.casale_crono_p2_accensione": "22:00:00", "time.casale_crono_p2_spegnimento": "02:00:00", "switch.casale_crono_p2_lunedi": "on"}
check("programma: scavalcamento, lunedi 23:00", render(prog, wrap, now=LUN.replace(hour=23)), "True")
check("programma: scavalcamento, martedi 01:00", render(prog, wrap, now=LUN.replace(hour=1) + dt.timedelta(days=1)), "True")
check("programma: scavalcamento, martedi 02:00", render(prog, wrap, now=LUN.replace(hour=2) + dt.timedelta(days=1)), "False")
mezz = {"switch.casale_cronotermostato_settimanale": "on", "time.casale_crono_p4_accensione": "12:00:00", "time.casale_crono_p4_spegnimento": "00:00:00", "switch.casale_crono_p4_lunedi": "on"}
check("programma: fino a mezzanotte, lunedi 23:50", render(prog, mezz, now=LUN.replace(hour=23, minute=50)), "True")
check("programma: orari non disponibili", render(prog, {"switch.casale_cronotermostato_settimanale": "on"}, now=LUN.replace(hour=6)), "False")

# ---------------------------------------------------------------- correzione fissa delle sonde del boiler (lettura grezza + delta)
alto_t = find("sensor", "Boiler solare - sonda alta (S3 corretta)", BOILER)
basso_t = find("sensor", "Boiler solare - sonda bassa (S2 corretta)", BOILER)
par = {"input_number.boiler_solare_delta_alto": "4", "input_number.boiler_solare_delta_basso": "3"}
check("alto: grezza 49,5 + 4 = 53,5", render(alto_t["state"], {**par, "sensor.solare_termico_boiler_alto": "49.5"}), "53.5")
check("basso: grezza 21,4 + 3 = 24,4", render(basso_t["state"], {**par, "sensor.garage_solare_termico_boiler_basso": "21.4"}), "24.4")
check("alto: delta modificato", render(alto_t["state"], {**par, "sensor.solare_termico_boiler_alto": "49.5", "input_number.boiler_solare_delta_alto": "1"}), "50.5")
check("alto: delta mancante vale 0", render(alto_t["state"], {"sensor.solare_termico_boiler_alto": "49.5"}), "49.5")
check("alto: sonda scollegata (-30,7) non disponibile", render(alto_t["availability"], {**par, "sensor.solare_termico_boiler_alto": "-30.7"}), "False")
check("basso: sonda scollegata (-30,7) non disponibile", render(basso_t["availability"], {**par, "sensor.garage_solare_termico_boiler_basso": "-30.7"}), "False")
check("alto: sonda normale disponibile", render(alto_t["availability"], {**par, "sensor.solare_termico_boiler_alto": "40"}), "True")
check("alto: sonda non disponibile", render(alto_t["availability"], {**par, "sensor.solare_termico_boiler_alto": "unavailable"}), "False")
check("pacchetto boiler senza curva, scritture a mano e modello", all(k not in BOILER for k in ("script", "input_text")), True)
check("pacchetto boiler: un solo automatismo per i valori iniziali", len(BOILER["automation"]), 1)

# ---- consumo di pellet (stima)
PELLET = yaml.safe_load(open("ha-packages/caldaia_pellet.yaml"))
rate_tpl = find("sensor", "Caldaia pellet consumo istantaneo", PELLET)["state"]
acc_tpl = PELLET["template"][1]["sensor"][0]["state"]
tot_tpl = find("sensor", "Caldaia pellet stimato totale", PELLET)["state"]
def rate(stato, pot="100", fattore="1", kgh="5.6", kmin="1.63", mant="0.2"):
    return render(rate_tpl, {"sensor.casale_stato": stato, "sensor.casale_potenza_reale": pot,
                             "input_number.caldaia_pellet_fattore": fattore, "input_number.caldaia_pellet_kg_h_max": kgh,
                             "input_number.caldaia_pellet_kg_h_min": kmin,
                             "input_number.caldaia_pellet_kg_h_mantenimento": mant})
check("pellet: WORK al 100 %", float(rate("WORK")), 5.6)
check("pellet: WORK al 30 %", float(rate("WORK", "30")), 1.63)
check("pellet: WORK al 65 % (interpolato)", float(rate("WORK", "65")), 3.615)
check("pellet: WORK al 50 % (interpolato)", abs(float(rate("WORK", "50")) - 2.764) < 0.001, True)
check("pellet: WORK sotto il 30 % in proporzione", float(rate("WORK", "15")), 0.815)
check("pellet: WORK con fattore di taratura", float(rate("WORK", "100", "1.1")), 6.16)
check("pellet: potenza non valida vale 100 %", float(rate("WORK", "32768")), 5.6)
check("pellet: potenza non disponibile vale 100 %", float(rate("WORK", "unavailable")), 5.6)
check("pellet: STAND BY mantenimento", float(rate("STAND BY")), 0.2)
check("pellet: STOP mantenimento", float(rate("STOP")), 0.2)
for st_ in ("ECO STOP", "OFF", "WAIT", "START", "unavailable"):
    check(f"pellet: {st_} nessun consumo", float(rate(st_)), 0.0)
def acc(prima, g="200", f="1"):
    return render(acc_tpl, {"input_number.caldaia_pellet_g_accensione": g, "input_number.caldaia_pellet_fattore": f}, this_state=prima)
check("pellet: prima accensione (stato sconosciuto)", float(acc("unknown")), 0.2)
check("pellet: seconda accensione si somma", float(acc("0.2")), 0.4)
check("pellet: accensione con fattore", float(acc("1.0", "150", "1.2")), 1.18)
tot = lambda c, a: render(tot_tpl, {"sensor.caldaia_pellet_consumato_combustione": c, "sensor.caldaia_pellet_accensioni": a})
check("pellet: totale = combustione + accensioni", float(tot("3.5", "0.4")), 3.9)
check("pellet: totale senza accensioni ancora registrate", float(tot("3.5", "unknown")), 3.5)


# ---- pannello solare: temperatura mostrata e massima prevista
import math as _m
sys.path.insert(0, "test-ha")
from panel_model import simulate as _sim
PAN = yaml.safe_load(open("ha-packages/solare_pannello.yaml"))
def _sens(name):
    for item in PAN["template"]:
        for e_ in item.get("sensor", []):
            if e_["name"] == name: return e_
    raise KeyError(name)
max_tpl = _sens("Solare pannello massima prevista")["state"]
def massima(n, now_h=7.5, t0=17.0, oss=None, gobs=0.0, text=17.0, tmax=None):
    ore = [{"h": h, "oggi": True, "t": (16 + 10 * _m.sin(_m.pi * (h - 7) / 12)) if 7 < h < 19 else 16, "u": 60.0, "n": n} for h in range(7, 20)]
    stati = {"sensor.solare_collettore": str(t0), "sensor.solare_pannello_massima_oggi": str(oss if oss is not None else t0),
             "sensor.solare_termico_irraggiamento_sul_piano": str(gobs), "sensor.temperatura_esterna_2_decimali": str(text),
             "input_number.solare_termico_inclinazione": "35", "input_number.solare_termico_orientamento": "180",
             "input_number.solare_termico_k": "0.07", "input_number.solare_termico_tau": "150", "input_number.solare_pannello_fattore_sereno": "1"}
    attrs = {("sensor.solare_previsione_oraria", "ore"): ore, ("sensor.solare_previsione_oraria", "mezzogiorno"): 13.1, ("zone.home", "latitude"): 43.11}
    now_ = dt.datetime(2026, 10, 7, int(now_h), int(round((now_h % 1) * 60)))
    got = float(render(max_tpl, stati, attrs, now_))
    exp, _, _, _ = _sim(ore, now_h, t0, 13.1, 43.11, 280, t_ext_now=text)
    return got, max(exp, oss if oss is not None else t0)
for nome, n in (("sereno", 5), ("variabile", 50), ("coperto", 95)):
    got, exp = massima(n)
    check(f"pannello: massima prevista {nome} come il modello Python (+-0,6)", abs(got - exp) <= 0.6, True)
g1, _ = massima(5); g2, _ = massima(50); g3, _ = massima(95)
check("pannello: piu nuvole, massima piu bassa", g1 > g2 > g3, True)
check("pannello: giornata serena oltre i 60 C", g1 > 60, True)
check("pannello: giornata coperta sotto i 50 C", g3 < 50, True)
got, _ = massima(95, oss=58.0)
check("pannello: non scende sotto la massima gia' raggiunta oggi", got >= 58, True)
got, _ = massima(5, now_h=19.5, t0=40.0, oss=58.0)
check("pannello: dopo il tramonto resta la massima osservata", got, 58.0)


# persistenza dell'irraggiamento misurato: nuvolo adesso -> massima piu' bassa che con cielo sereno misurato
low, _ = massima(5, now_h=12.0, t0=40.0, gobs=100.0)
high, _ = massima(5, now_h=12.0, t0=40.0, gobs=850.0)
check("pannello: irraggiamento misurato basso abbassa la previsione", low < high, True)

# previsione oraria: costruzione dell'attributo "ore" dal servizio meteo
ore_tpl = _sens("Solare previsione oraria")["attributes"]["ore"] if False else None
for item in PAN["template"]:
    if "actions" in item:
        ore_tpl = item["sensor"][0]["attributes"]["ore"]
fc = {"weather.casale": {"forecast": [
    {"datetime": "2026-10-07T10:00:00", "temperature": 20, "humidity": 55, "cloud_coverage": 30, "condition": "sunny"},
    {"datetime": "2026-10-07T11:30:00", "temperature": 22, "condition": "cloudy"},
    {"datetime": "2026-10-08T00:00:00", "temperature": 12, "humidity": 80, "cloud_coverage": 0, "condition": "sunny"}]}}
out = eval(render(ore_tpl, {}, now=dt.datetime(2026, 10, 7, 9, 0), extra={"fc": fc}).replace("True", "True"))
check("previsione: tre ore", len(out), 3)
check("previsione: oggi e domani", [o["oggi"] for o in out], [True, True, False])
check("previsione: nuvolosita dichiarata", out[0]["n"], 30.0)
check("previsione: nuvolosita dalla condizione se manca", out[1]["n"], 85.0)
check("previsione: umidita di riserva", out[1]["u"], 60.0)
check("previsione: ora decimale", out[1]["h"], 11.5)
out2 = eval(render(ore_tpl, {}, now=dt.datetime(2026, 10, 7, 9, 0), extra={}, this_state=None).replace("[]", "[]") or "[]")
check("previsione: senza servizio resta l'elenco precedente (vuoto)", out2, [])


# ---- puffer effettivo senza Internet: riserva dal regolatore solare
EFF = find("sensor", "Puffer temperatura effettiva", yaml.safe_load(open("ha-packages/puffer_effettiva.yaml")))
def eff(cloud, cs="55.3", minuti_da=10, attesa="5"):
    now_ = dt.datetime(2026, 11, 29, 19, 0)
    stati = {"sensor.casale_temperatura_boiler": cloud, "sensor.solare_termico_boiler_alto": cs, "input_number.caldaia_puffer_attesa_minuti": attesa}
    ch = {"sensor.casale_temperatura_boiler": now_ - dt.timedelta(minutes=minuti_da)}
    return (render(EFF["availability"], stati, now=now_, changed=ch), render(EFF["state"], stati, now=now_, changed=ch),
            render(EFF["attributes"]["fonte"], stati, now=now_, changed=ch), render(EFF["attributes"]["affidabile"], stati, now=now_, changed=ch))
check("puffer: con la lettura della caldaia usa quella", eff("64.0")[1], "64.0")
check("puffer: fonte caldaia", eff("64.0")[2], "caldaia")
check("puffer: caldaia non disponibile da 3 minuti, si aspetta", eff("unavailable", minuti_da=3)[0], "False")
check("puffer: caldaia non disponibile da 10 minuti, disponibile dal regolatore solare", eff("unavailable", minuti_da=10)[0], "True")
check("puffer: dal puffer alto del CS Plus", float(eff("unavailable")[1]), 55.3)
check("puffer: fonte regolatore solare", eff("unavailable")[2], "sonda puffer alto CS Plus")
check("puffer: nessuna delle due letture", eff("unavailable", cs="unavailable")[0], "False")

# ---------------------------------------------------------------- assenza (nessuno in casa)
ASSENZA = yaml.safe_load(open("ha-packages/caldaia_assenza.yaml"))
NES = find("binary_sensor", "Caldaia nessuno in casa", ASSENZA)["state"]
TEL = ["device_tracker.iphone_camilla", "device_tracker.iphone_corrado", "device_tracker.iphone_matilde", "device_tracker.iphone_roberta"]
RTR = ["device_tracker.iphone", "device_tracker.iphone_2", "device_tracker.iphone_3", "device_tracker.iphone12camilla"]
def nes(tel="not_home", rtr="not_home", ssid="CASALE2G", **over):
    st_ = {e: tel for e in TEL}
    st_.update({e: rtr for e in RTR})
    st_.update(over)
    return render(NES, st_, attrs={(e, "ssid"): ssid for e in RTR})
check("assenza: tutti fuori e nessun iPhone sul Wi-Fi", nes(), "True")
check("assenza: un telefono iCloud3 a casa", nes(**{TEL[1]: "home"}), "False")
check("assenza: telefono in un'altra zona conta come fuori", nes(**{TEL[2]: "Nonna Maria"}), "True")
check("assenza: iPhone sul Wi-Fi CASALE2G", nes(**{RTR[1]: "home"}), "False")
check("assenza: iPhone del router a casa ma su un'altra rete", render(NES, {**{e: "not_home" for e in TEL}, **{e: "home" for e in RTR}}, attrs={(e, "ssid"): "OSPITI" for e in RTR}), "True")
check("assenza: telefono iCloud3 non disponibile, nel dubbio non fuori", nes(**{TEL[0]: "unavailable"}), "False")
check("assenza: router non disponibile, nel dubbio non fuori", nes(**{RTR[2]: "unavailable"}), "False")

# ---------------------------------------------------------------- Open-Meteo (solare)
import json
OM = yaml.safe_load(open("ha-packages/solare_open_meteo.yaml"))
FC = json.load(open("test-ha/fixtures/open_meteo_forecast.json"))["hourly"]
SAT = json.load(open("test-ha/fixtures/open_meteo_satellite.json"))["hourly"]
ATTRS = {("sensor.open_meteo_previsione", "hourly"): FC, ("sensor.open_meteo_satellite", "hourly"): SAT}
def om(name, now, key="state", attrs=None, states=None):
    ent = find("sensor", name, OM)
    tpl = ent[key] if key == "state" else ent["attributes"][key]
    return render(tpl, states or {}, attrs=attrs if attrs is not None else ATTRS, now=now)
def om_av(name, now, attrs=None):
    return render(find("sensor", name, OM)["availability"], {}, attrs=attrs if attrs is not None else ATTRS, now=now)
T = dt.datetime(2026, 10, 12, 12, 40)  # 12:40 locale
check("open-meteo: GTI dell'ora in corso (etichetta 13:00)", om("Open-Meteo irraggiamento previsto sul piano", T), "230")
check("open-meteo: nuvolosita' all'ora piu' vicina (12:00)", om("Open-Meteo nuvolosita", T), "100")
check("open-meteo: strato basso", om("Open-Meteo nuvolosita", T, key="bassa"), "91")
check("open-meteo: strato alto", om("Open-Meteo nuvolosita", T, key="alta"), "0")
tot = sum(v or 0 for t, v in zip(FC["time"], FC["global_tilted_irradiance"]) if t.startswith("2026-10-12")) / 1000
check("open-meteo: energia prevista oggi", float(om("Open-Meteo energia prevista oggi", T)), round(tot, 2))
picco = max(v or 0 for t, v in zip(FC["time"], FC["global_tilted_irradiance"]) if t.startswith("2026-10-12"))
check("open-meteo: picco previsto oggi", float(om("Open-Meteo energia prevista oggi", T, key="picco_w_m2")), round(picco))
check("open-meteo: domani senza dati completi ma calcolabile", om("Open-Meteo energia prevista domani", T) != "", True)
# satellite: a mezzogiorno le ore osservate arrivano fino alle 10:00 (ora attuale meno 2)
check("open-meteo: satellite, ultima ora osservata", om("Open-Meteo irraggiamento osservato dal satellite", T, key="ora"), "10:00")
idx = SAT["time"].index("2026-10-12T10:00")
check("open-meteo: satellite, valore dell'ultima ora osservata", float(om("Open-Meteo irraggiamento osservato dal satellite", T)), round(SAT["global_tilted_irradiance"][idx]))
oss = sum(v or 0 for t, v in zip(SAT["time"], SAT["global_tilted_irradiance"]) if t.startswith("2026-10-12") and t <= "2026-10-12T10:00") / 1000
check("open-meteo: satellite, le ore future (cielo sereno) non si sommano", float(om("Open-Meteo energia osservata dal satellite oggi", T)), round(oss, 2))
check("open-meteo: senza dati non disponibile", om_av("Open-Meteo irraggiamento previsto sul piano", T, attrs={}), "False")
check("open-meteo: ora fuori dall'elenco non disponibile", om_av("Open-Meteo irraggiamento previsto sul piano", dt.datetime(2027, 1, 1, 12, 0)), "False")

# l'indirizzo del servizio: coordinate di esempio (non quelle di casa), inclinazione e orientamento dai parametri
URL = OM["rest"][0]["resource_template"]
st_geo = {"input_number.solare_termico_inclinazione": "35", "input_number.solare_termico_orientamento": "180"}
u = render(URL, st_geo, attrs={("zone.home", "latitude"): 45.4567, ("zone.home", "longitude"): 9.1234})
check("open-meteo: indirizzo con le coordinate arrotondate", ("latitude=45.46&longitude=9.12" in u), True)
check("open-meteo: orientamento sud = azimuth 0, inclinazione 35", ("tilt=35.0&azimuth=0.0" in u), True)
u2 = render(URL, st_geo, attrs={("zone.home", "latitude"): None})
check("open-meteo: senza zone.home coordinate non valide (999), mai 0,0", ("latitude=999&longitude=999" in u2), True)
u3 = render(URL, {**st_geo, "input_number.solare_termico_orientamento": "225"}, attrs={("zone.home", "latitude"): 45.0, ("zone.home", "longitude"): 9.0})
check("open-meteo: orientamento sud-ovest 225 = azimuth 45", ("azimuth=45.0" in u3), True)

# ---------------------------------------------------------------- AllSky
AS = yaml.safe_load(open("ha-packages/solare_allsky.yaml"))
def find_in(domain, name, pkg):
    for item in pkg["template"]:
        for e in item.get(domain, []):
            if e["name"] == name: return e
    raise KeyError(name)
ATT = {"ok": True, "sole_libero": True, "kt_scala_stazione": 0.535, "ghi_sereno": 644.0}
def a(key): return {("sensor.allsky_analisi", k): v for k, v in {**ATT, **key}.items()}
STX = {"input_number.solare_fattore_stazione": "1.6", "sensor.esterno_e_garage_stazione_meteo_sqm_irraggiamento_solare_stimato": "300"}
check("allsky: irraggiamento stimato = kt x sereno x fattore (0,535 x 644 x 1,6 = 551)", render(find_in("sensor", "AllSky irraggiamento stimato", AS)["state"], STX, attrs=a({})), "551")
check("allsky: irraggiamento stimato con il fattore della stazione 1,0", render(find_in("sensor", "AllSky irraggiamento stimato", AS)["state"], {**STX, "input_number.solare_fattore_stazione": "1.0"}, attrs=a({})), "345")
check("allsky: disponibile solo se lo script risponde ok", render(find_in("sensor", "AllSky irraggiamento stimato", AS)["availability"], STX, attrs=a({"ok": False})), "False")
check("allsky: sole libero", render(find_in("binary_sensor", "AllSky sole libero", AS)["state"], {}, attrs=a({})), "True")
check("allsky: sole coperto", render(find_in("binary_sensor", "AllSky sole libero", AS)["state"], {}, attrs=a({"sole_libero": False})), "False")
check("allsky: stazione corretta 300 x 1,6 = 480", render(find_in("sensor", "Irraggiamento stazione corretto", AS)["state"], STX), "480")
cmd = AS["command_line"][0]["sensor"]["command"]
check("allsky: il comando passa le coordinate di zone.home", ("43.5 13.5" in render(cmd, {}, attrs={("zone.home", "latitude"): 43.5, ("zone.home", "longitude"): 13.5})), True)
vt = AS["command_line"][0]["sensor"]["value_template"]
class _V(dict):
    __getattr__ = dict.get
check("allsky: stato dell'analisi ok", render(vt, {}, extra={"value_json": _V(ok=True, copertura_eq=42.5)}), "ok")
check("allsky: stato dell'analisi con il motivo", render(vt, {}, extra={"value_json": _V(ok=False, motivo="sole basso")}), "sole basso")
check("allsky: copertura numerica dalla analisi", render(find_in("sensor", "AllSky copertura equivalente", AS)["state"], {}, attrs=a({"copertura_eq": 42.5})), "42.5")
check("allsky: copertura non disponibile se l'analisi non e' ok", render(find_in("sensor", "AllSky copertura equivalente", AS)["availability"], {}, attrs=a({"ok": False})), "False")

# ---- orizzonte reale: la previsione del pannello ignora il contributo diretto quando il terreno nasconde il sole
import json as _json
PROF = _json.load(open("allsky/horizon_profile.json"))["elevazione_orizzonte"]
ORZ = yaml.safe_load(open("ha-packages/solare_orizzonte.yaml"))
check("orizzonte: il profilo del pacchetto coincide con il file", [float(x) for x in eval(render(ORZ["template"][0]["sensor"][0]["attributes"]["profilo"], {}))] == [float(x) for x in PROF], True)
def massima_orz(n, attivo=True, now_h=7.5, t0=17.0, oss=17.0, profilo=PROF):
    ore = [{"h": h, "oggi": True, "t": (16 + 10 * _m.sin(_m.pi * (h - 7) / 12)) if 7 < h < 19 else 16, "u": 60.0, "n": n} for h in range(7, 20)]
    stati = {"sensor.solare_collettore": str(t0), "sensor.solare_pannello_massima_oggi": str(oss),
             "sensor.solare_termico_irraggiamento_sul_piano": "0", "sensor.temperatura_esterna_2_decimali": "17",
             "input_number.solare_termico_inclinazione": "22", "input_number.solare_termico_orientamento": "270",
             "input_number.solare_termico_k": "0.07", "input_number.solare_termico_tau": "150", "input_number.solare_pannello_fattore_sereno": "1",
             "input_boolean.solare_orizzonte_attivo": "on" if attivo else "off"}
    attrs = {("sensor.solare_previsione_oraria", "ore"): ore, ("sensor.solare_previsione_oraria", "mezzogiorno"): 13.1, ("zone.home", "latitude"): 43.11,
             ("sensor.sole_orizzonte_profilo", "profilo"): profilo}
    now_ = dt.datetime(2026, 10, 14, int(now_h), int(round((now_h % 1) * 60)))
    got = float(render(max_tpl, stati, attrs, now_))
    exp, _, _, _ = _sim(ore, now_h, t0, 13.1, 43.11, 287, tilt=22, orient=270, t_ext_now=17.0, prof=profilo if attivo else None)
    return got, max(exp, oss)
for nome, n in (("sereno", 5), ("variabile", 50)):
    got, exp = massima_orz(n)
    check(f"orizzonte: massima prevista {nome} come il modello Python con il terreno (+-0,6)", abs(got - exp) <= 0.6, True)
con, _ = massima_orz(5, attivo=True)
senza, _ = massima_orz(5, attivo=False)
check("orizzonte: spento, la massima e' uguale o piu' alta (il terreno toglie sole)", senza >= con, True)
muro = [90.0] * 120   # terreno altissimo: nessun contributo diretto, solo il diffuso
c2, _ = massima_orz(5, attivo=True, profilo=muro)
check("orizzonte: con il sole sempre nascosto la massima crolla", c2 < con - 5, True)
check("orizzonte: interruttore spento ignora il profilo", abs(massima_orz(5, attivo=False, profilo=muro)[0] - senza) < 0.01, True)

# ---- energia prevista con l'orizzonte (Open-Meteo)
def en_orz(nome, now, profilo, attivo=True, giorno_off=0):
    stati = {"input_boolean.solare_orizzonte_attivo": "on" if attivo else "off"}
    at = {("sensor.open_meteo_previsione", "hourly"): FC, ("sensor.sole_orizzonte_profilo", "profilo"): profilo,
          ("sensor.solare_previsione_oraria", "mezzogiorno"): 13.1, ("zone.home", "latitude"): 43.11}
    return float(render(find("sensor", nome, OM)["state"], stati, attrs=at, now=now))
def rif_orz(giorno, now, profilo):
    rad = _m.pi / 180; N = now.timetuple().tm_yday + (1 if giorno != now.strftime("%Y-%m-%d") else 0)
    dec = 23.45 * _m.sin(2 * _m.pi * (284 + N) / 365) * rad; phi = 43.11 * rad; tot = 0.0
    for t, g, sw, dr in zip(FC["time"], FC["global_tilted_irradiance"], FC["shortwave_radiation"], FC["direct_radiation"]):
        if not t.startswith(giorno): continue
        g = g or 0; w = (int(t[11:13]) - 0.5 - 13.1) * 15 * rad
        se = _m.sin(phi) * _m.sin(dec) + _m.cos(phi) * _m.cos(dec) * _m.cos(w)
        quota = min(max((dr or 0) / sw, 0), 1) if (sw or 0) > 5 else 0
        azs = (_m.degrees(_m.atan2(_m.sin(w), _m.cos(w) * _m.sin(phi) - _m.tan(dec) * _m.cos(phi))) + 180) % 360
        nasc = profilo and se > 0 and _m.degrees(_m.asin(se)) < profilo[int(round(azs / 3.0)) % 120]
        tot += g * (1 - quota) if nasc else g
    return round(tot / 1000, 2)
TT = dt.datetime(2026, 10, 12, 12, 40)
raw_oggi = float(om("Open-Meteo energia prevista oggi", TT))
check("orizzonte: energia prevista oggi, come il calcolo di riferimento", en_orz("Open-Meteo energia prevista oggi con orizzonte", TT, PROF), rif_orz("2026-10-12", TT, PROF))
check("orizzonte: energia prevista domani, come il calcolo di riferimento", en_orz("Open-Meteo energia prevista domani con orizzonte", TT, PROF), rif_orz("2026-10-13", TT, PROF))
check("orizzonte: con il terreno l'energia e' uguale o minore", en_orz("Open-Meteo energia prevista oggi con orizzonte", TT, PROF) <= raw_oggi, True)
check("orizzonte: interruttore spento, energia uguale a quella senza terreno", en_orz("Open-Meteo energia prevista oggi con orizzonte", TT, PROF, attivo=False), raw_oggi)
check("orizzonte: terreno altissimo, resta solo il diffuso (energia molto minore)", en_orz("Open-Meteo energia prevista oggi con orizzonte", TT, [90.0] * 120) < raw_oggi * 0.8, True)
check("orizzonte: senza profilo non toglie niente", en_orz("Open-Meteo energia prevista oggi con orizzonte", TT, None), raw_oggi)

# ---- sensori dell'orizzonte (sole.sun)
def orz_sensor(dom, nome):
    for item in ORZ["template"]:
        for e_ in item.get(dom, []):
            if e_["name"] == nome: return e_
    raise KeyError(nome)
el_t = orz_sensor("sensor", "Sole elevazione orizzonte")["state"]
so_t = orz_sensor("binary_sensor", "Sole sopra l'orizzonte")["state"]
def sun_at(az, el, hor):
    at = {("sensor.sole_orizzonte_profilo", "profilo"): PROF, ("sun.sun", "azimuth"): az, ("sun.sun", "elevation"): el}
    stati = {"sensor.sole_elevazione_orizzonte": str(hor)}
    return render(el_t, {}, attrs=at), render(so_t, stati, attrs=at)
e1, b1 = sun_at(240.0, 20.0, 9.5)
check("orizzonte: elevazione del terreno verso 240 gradi", float(e1), PROF[80])
check("orizzonte: sole a 20 gradi verso sud-ovest e' visibile", b1, "True")
check("orizzonte: sole a 5 gradi verso 240 gradi e' dietro il terreno", sun_at(240.0, 5.0, PROF[80])[1], "False")
check("orizzonte: sole a 2 gradi a nord e' visibile (orizzonte libero)", sun_at(0.0, 2.0, 0)[1], "True")
check("orizzonte: azimut 359 usa l'ultimo punto del profilo (non esce dall'elenco)", float(sun_at(359.0, 10.0, 0)[0]), PROF[0])

# docce disponibili (stessa formula della scheda: zone alta e bassa, una zona conta se e' ad almeno 38 C, doccia da 40 L)
BOI = yaml.safe_load(open("ha-packages/boiler_solare.yaml"))
docce_tpl = next(e_ for t_ in BOI["template"] for e_ in t_.get("sensor", []) if e_["name"] == "Boiler solare - docce disponibili")["state"]
def docce(alto, basso, vol="200", peso="50", rete="15", cless=None, tmin=None):
    st_ = {"sensor.boiler_solare_alto_stimato": alto, "sensor.boiler_solare_basso_stimato": basso, "input_number.boiler_solare_volume": vol,
           "input_number.boiler_solare_peso_alto": peso, "input_number.boiler_solare_t_rete": rete}
    if cless is not None: st_["input_boolean.impianto_modo_cless"] = cless
    if tmin is not None: st_["input_number.boiler_solare_t_minima_zona"] = tmin
    return render(docce_tpl, st_)
check("docce: 44,6 sopra e 38,4 sotto sono 5 docce (come la scheda)", docce("44.6", "38.4"), "5")
check("docce: 41,3 sopra e 35,0 sotto sono 2 docce (il fondo non conta)", docce("41.3", "35.0"), "2")
check("docce: tutto freddo e' zero", docce("30", "20"), "0")
check("docce: tutto a 60 C con 190 L sono 9 docce", docce("60", "60", vol="190"), "9")
check("docce: senza sonda bassa vale la alta", docce("44.6", "unavailable"), "6")
# modo CLESS: l'energia si conta sopra la temperatura minima della zona (serpentina sanitaria), non fino all'acqua di rete
check("docce CLESS: 230 L a 65 C con minima 47 sono 4 docce", docce("65", "20", vol="510", peso="45", cless="on", tmin="47"), "4")
check("docce CLESS spento: stessi valori col conto da boiler sono 12 docce", docce("65", "20", vol="510", peso="45", cless="off", tmin="47"), "12")
check("docce CLESS: sotto la minima non conta", docce("46", "20", vol="510", peso="45", cless="on", tmin="47"), "0")
check("docce CLESS: il fondo caldo di sole conta sopra la minima", docce("65", "55", vol="510", peso="45", cless="on", tmin="47"), "6")


# ---------------------------------------------------------------- pellet: il totale non esiste se manca un addendo (niente salti nei contatori)
PEL = yaml.safe_load(open("ha-packages/caldaia_pellet.yaml"))
_tot = next(e_ for t_ in PEL["template"] for e_ in t_.get("sensor", []) if e_["name"] == "Caldaia pellet stimato totale")
def tot_disp(comb, acc):
    return render(_tot["availability"], {"sensor.caldaia_pellet_consumato_combustione": comb, "sensor.caldaia_pellet_accensioni": acc})
def tot_stato(comb, acc):
    return render(_tot["state"], {"sensor.caldaia_pellet_consumato_combustione": comb, "sensor.caldaia_pellet_accensioni": acc})
check("pellet: con entrambi gli addendi il totale e' disponibile", tot_disp("28.21", "11.8"), "True")
check("pellet: senza le accensioni (ricarica) il totale non e' disponibile", tot_disp("28.21", "unavailable"), "False")
check("pellet: senza le accensioni (sconosciute) il totale non e' disponibile", tot_disp("28.21", "unknown"), "False")
check("pellet: senza la combustione il totale non e' disponibile", tot_disp("unknown", "11.8"), "False")
check("pellet: il totale e' la somma", tot_stato("29.161", "12.2"), "41.36")

# ---------------------------------------------------------------- pellet nel serbatoio
SERB = yaml.safe_load(open("ha-packages/caldaia_pellet_serbatoio.yaml"))
serb_sens = {e_["name"]: e_ for t_ in SERB["template"] for e_ in t_.get("sensor", [])}
serb_state = serb_sens["Caldaia pellet serbatoio"]["state"]
serb_av = serb_sens["Caldaia pellet serbatoio"]["availability"]
giorni_state = serb_sens["Caldaia pellet serbatoio giorni"]["state"]
def serb(ref, tot, totref):
    return {"input_number.caldaia_pellet_kg_riferimento": ref, "sensor.caldaia_pellet_stimato_totale": tot, "input_number.caldaia_pellet_totale_riferimento": totref}
check("serbatoio: 105 kg al riferimento e nessun consumo", render(serb_state, serb("105", "59.27", "59.27")), "105.0")
check("serbatoio: i chili consumati da allora si sottraggono", render(serb_state, serb("105", "65.27", "59.27")), "99.0")
check("serbatoio: non scende sotto zero", render(serb_state, serb("10", "100", "59.27")), "0")
check("serbatoio: non supera 120 kg", render(serb_state, serb("130", "59.27", "59.27")), "120")
check("serbatoio: il totale che si azzera non aggiunge pellet", render(serb_state, serb("105", "10", "59.27")), "105.0")
check("serbatoio: riferimento non impostato (totale 0) non disponibile", render(serb_av, serb("105", "60", "0")), "False")
check("serbatoio: impostato e' disponibile", render(serb_av, serb("105", "60", "59.27")), "True")
gs = {"sensor.caldaia_pellet_serbatoio": "105.0", "sensor.caldaia_pellet_settimana": "42"}
GIO = dt.datetime(2026, 10, 29, 7, 10)  # giovedi, 3 giorni e 7 ore dal lunedi
check("serbatoio: a meta' settimana si divide per i giorni trascorsi, non per 7 (78 kg, 19,16 kg in 3,3 giorni = 13,4 giorni)",
      render(giorni_state, {"sensor.caldaia_pellet_serbatoio": "78.0", "sensor.caldaia_pellet_settimana": "19.16", "sensor.caldaia_pellet_mese": "156.81"}, now=GIO), "13.4")
check("serbatoio: a fine settimana (domenica sera, 6,9 giorni) 40 kg fanno 5,8 kg al giorno", render(giorni_state, {**gs, "sensor.caldaia_pellet_settimana": "40"}, now=dt.datetime(2026, 10, 11, 21, 0)), "18.0")
LUN26 = dt.datetime(2026, 10, 26, 10, 0)
check("serbatoio: il lunedi' (settimana appena ripartita) si usa il contatore del mese (140 kg in 25,4 giorni)",
      render(giorni_state, {**gs, "sensor.caldaia_pellet_settimana": "2", "sensor.caldaia_pellet_mese": "140"}, now=LUN26), "19.1")
check("serbatoio: senza dati sufficienti si usano 6 kg al giorno", render(giorni_state, {**gs, "sensor.caldaia_pellet_settimana": "0.5", "sensor.caldaia_pellet_mese": "unavailable"}, now=GIO), "17.5")

# ---------------------------------------------------------------- allarme AllSky (foto ferma)
ALM = yaml.safe_load(open("ha-packages/solare_allsky_allarme.yaml"))
ferma = find_in("binary_sensor", "AllSky foto ferma", ALM)
eta_s = find_in("sensor", "AllSky eta foto", ALM)
def alm(stato, eta=None, soglia="10", motivo=None):
    at = {("sensor.allsky_controllo_foto", "eta_min"): eta, ("sensor.allsky_controllo_foto", "motivo"): motivo}
    return {"states": {"sensor.allsky_controllo_foto": stato, "input_number.allsky_allarme_minuti": soglia}, "attrs": at}
x = alm("ok", 1.2); check("allarme allsky: foto di 1,2 minuti = nessun allarme", render(ferma["state"], x["states"], attrs=x["attrs"]), "False")
x = alm("ok", 10.0); check("allarme allsky: foto di 10,0 minuti con soglia 10 = nessun allarme (serve oltre la soglia)", render(ferma["state"], x["states"], attrs=x["attrs"]), "False")
x = alm("ok", 10.1); check("allarme allsky: foto di 10,1 minuti = allarme", render(ferma["state"], x["states"], attrs=x["attrs"]), "True")
x = alm("ok", 6.0, soglia="5"); check("allarme allsky: la soglia si legge dall'helper (6 > 5)", render(ferma["state"], x["states"], attrs=x["attrs"]), "True")
x = alm("non raggiungibile", None, motivo="non raggiungibile: timeout"); check("allarme allsky: Raspberry non raggiungibile = allarme", render(ferma["state"], x["states"], attrs=x["attrs"]), "True")
x = alm("ok", None); check("allarme allsky: stato ok ma senza eta' = allarme (dati incompleti)", render(ferma["state"], x["states"], attrs=x["attrs"]), "True")
x = alm("unknown", None); check("allarme allsky: all'avvio (sensore sconosciuto) il sensore non e' disponibile", render(ferma["availability"], x["states"], attrs=x["attrs"]), "False")
x = alm("ok", 2.5); check("allarme allsky: sensore disponibile quando il controllo ha girato", render(ferma["availability"], x["states"], attrs=x["attrs"]), "True")
x = alm("ok", 3.4); check("allarme allsky: eta' numerica in minuti", render(eta_s["state"], x["states"], attrs=x["attrs"]), "3.4")
x = alm("non raggiungibile", None, motivo="x"); check("allarme allsky: eta' non disponibile se il Raspberry non risponde", render(eta_s["availability"], x["states"], attrs=x["attrs"]), "False")
mot = ferma["attributes"]["motivo"]
x = alm("ok", 14.5); check("allarme allsky: motivo con foto vecchia", render(mot, x["states"], attrs=x["attrs"]), "ultima foto di 14.5 minuti fa")
x = alm("non raggiungibile", None, motivo="non raggiungibile: timeout"); check("allarme allsky: motivo con Raspberry spento", render(mot, x["states"], attrs=x["attrs"]), "non raggiungibile: timeout")


# ---------------------------------------------------------------- gestione dall'accumulo: non lasciar ripartire con l'accumulo caldo, riaccendere quando scende
ACC = yaml.safe_load(open("ha-packages/caldaia_accumulo.yaml"))
_acc_annulla = next(a for a in ACC["automation"] if a["id"] == "caldaia_accumulo_annulla_partenza")
_acc_tpl = [c["value_template"] for c in _acc_annulla["actions"] if isinstance(c, dict) and c.get("condition") == "template"]
_acc_allarme, _acc_caldo = _acc_tpl
_acc_riaccendi = next(a for a in ACC["automation"] if a["id"] == "caldaia_accumulo_riaccendi")
_acc_serve = next(c["value_template"] for c in _acc_riaccendi["conditions"] if c.get("condition") == "template")
def acc_caldo(s_boiler, spegni="55"):
    return render(_acc_caldo, {"sensor.casale_temperatura_boiler": s_boiler, "input_number.caldaia_accumulo_t_spegni": spegni})
def acc_serve(s_boiler, richiesta="off", accendi="53", spegni="55"):
    return render(_acc_serve, {"sensor.casale_temperatura_boiler": s_boiler, "binary_sensor.caldaia_richiesta_riscaldamento": richiesta,
                               "input_number.caldaia_accumulo_t_accendi": accendi, "input_number.caldaia_accumulo_t_spegni": spegni})
check("accumulo: S. BOILER 75 con soglia 55 annulla la partenza", acc_caldo("75"), "True")
check("accumulo: esattamente 55 annulla la partenza", acc_caldo("55"), "True")
check("accumulo: 54 non annulla (la caldaia puo' partire)", acc_caldo("54"), "False")
check("accumulo: soglia 60 con 58 non annulla", acc_caldo("58", spegni="60"), "False")
check("accumulo: sonda non disponibile non annulla", acc_caldo("unavailable"), "False")
check("accumulo: allarme assente (____) non blocca", render(_acc_allarme, {"sensor.casale_allarme": "____"}), "True")
check("accumulo: allarme presente blocca", render(_acc_allarme, {"sensor.casale_allarme": "A01"}), "False")
check("accumulo: allarme non disponibile non blocca", render(_acc_allarme, {"sensor.casale_allarme": "unavailable"}), "True")
check("accumulo: S. BOILER 52 riaccende (sotto 53)", acc_serve("52"), "True")
check("accumulo: esattamente 53 non riaccende", acc_serve("53"), "False")
check("accumulo: 54 senza richiesta non riaccende", acc_serve("54"), "False")
check("accumulo: 54 con richiesta di riscaldamento riaccende", acc_serve("54", richiesta="on"), "True")
check("accumulo: 56 con richiesta di riscaldamento non riaccende (accumulo gia' caldo)", acc_serve("56", richiesta="on"), "False")
check("accumulo: sonda non disponibile non riaccende", acc_serve("unavailable", richiesta="on"), "False")
check("accumulo: l'annulla parte solo da ECO STOP e STAND BY", _acc_annulla["triggers"][0]["from"], ["ECO STOP", "STAND BY"])
check("accumulo: l'annulla non guarda la richiesta di riscaldamento", any(c.get("entity_id") == "binary_sensor.caldaia_richiesta_riscaldamento" for c in _acc_annulla["actions"] if isinstance(c, dict) and c.get("condition") == "state"), False)
_cless = yaml.safe_load(open("ha-packages/impianto_cless.yaml"))
_avviso = next(a for a in _cless["automation"] if a["id"] == "impianto_cless_caldaia_spenta")
_avv_tpl = next(c["value_template"] for c in _avviso["conditions"] if c.get("condition") == "template")
check("avviso caldaia spenta: non scatta se l'ha spenta la gestione dall'accumulo", render(_avv_tpl, {"input_boolean.caldaia_accumulo_ha_spento": "on"}), "False")
check("avviso caldaia spenta: scatta senza la gestione (o pacchetto assente)", render(_avv_tpl, {}), "True")

print("\nTutto ok" if not fails else f"\n{fails} prove FALLITE")
sys.exit(1 if fails else 0)
