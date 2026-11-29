#include "nobis_ble.h"

#ifdef USE_ESP32

#include "esphome/core/log.h"
#include "esphome/core/hal.h"
#include "esphome/components/json/json_util.h"

namespace esphome {
namespace nobis_ble {

static const char *const TAG = "nobis_ble";
static const char *const SERVIZIO = "6e400001-b5a3-f393-e0a9-e50e24dcca9e";
static const char *const CARATTERISTICA = "6e400002-b5a3-f393-e0a9-e50e24dcca9e";
static const char *const SESSIONE = "7C1B6C2E-52F4-4B0B-9D2A-6B0C3F5A9E11";
static const size_t PEZZO = 20;            // carico utile garantito con la MTU predefinita
static const uint32_t TEMPO_MASSIMO = 12000;  // ms per un singolo scambio

void NobisBle::dump_config() {
  ESP_LOGCONFIG(TAG, "Caldaia Nobis via Bluetooth (sola lettura)");
  ESP_LOGCONFIG(TAG, "  Identita' impostata: %s", this->identity_.empty() ? "NO" : "si'");
  LOG_UPDATE_INTERVAL(this);
}

bool NobisBle::dati_validi() const {
  return this->ultimo_ok_ms_ != 0 && (millis() - this->ultimo_ok_ms_) < 180000UL;
}

float NobisBle::reg(int offset) const {
  if (!this->dati_validi())
    return NAN;
  auto it = this->registri_.find(offset);
  return it == this->registri_.end() ? NAN : (float) it->second;
}

float NobisBle::reg16(int offset) const {
  float lo = this->reg(offset), hi = this->reg(offset + 1);
  if (std::isnan(lo))
    return NAN;
  if (lo > 255.0f || std::isnan(hi))
    return lo;  // il modulo ha gia' dato il valore intero
  return lo + 256.0f * hi;
}

void NobisBle::scrivi_registri_nel_log() const {
  ESP_LOGI(TAG, "Registri letti: %u (dati %s)", (unsigned) this->registri_.size(), this->dati_validi() ? "validi" : "vecchi o assenti");
  std::string riga;
  int n = 0;
  for (auto &kv : this->registri_) {
    char b[24];
    snprintf(b, sizeof(b), "%d=%d ", kv.first, kv.second);
    riga += b;
    if (++n % 12 == 0) {
      ESP_LOGI(TAG, "  %s", riga.c_str());
      riga.clear();
    }
  }
  if (!riga.empty())
    ESP_LOGI(TAG, "  %s", riga.c_str());
}

void NobisBle::azzera_() {
  this->passo_ = Passo::FERMO;
  this->fase_ = Fase::LIBERO;
  this->coda_.clear();
  this->coda_pos_ = 0;
  this->attesi_ = -1;
  this->risposta_.clear();
  this->ultimo_pezzo_.clear();
}

void NobisBle::fallito_(const char *motivo) {
  if (this->passo_ == Passo::ESTERNO) {
    this->esterno_ok_ = false;
    this->esterno_risposta_ = motivo;
    this->esterno_finito_ = true;
  }
  this->errori_++;
  this->errori_di_fila_++;
  this->ultimo_errore_ = motivo;
  ESP_LOGW(TAG, "Scambio fallito: %s (errori di fila %u)", motivo, this->errori_di_fila_);
  this->azzera_();
  this->identificato_ = false;
  if (this->errori_di_fila_ >= 3 && this->pronto_) {
    ESP_LOGW(TAG, "Troppi errori di fila: chiudo il collegamento per ripartire da capo");
    this->errori_di_fila_ = 0;
    this->pronto_ = false;
    this->parent()->disconnect();
  }
}

void NobisBle::loop() {
  if (this->fase_ != Fase::LIBERO && (millis() - this->inizio_passo_) > TEMPO_MASSIMO)
    this->fallito_("tempo scaduto");
}

bool NobisBle::avvia_comando(const std::string &pl) {
  this->esterno_ok_ = false;
  if (!this->pronto_ || !this->identificato_) {
    this->esterno_risposta_ = "caldaia non collegata alla centralina";
    this->esterno_finito_ = true;
    return false;
  }
  if (this->occupata()) {
    this->esterno_risposta_ = "centralina occupata con un'altra lettura";
    this->esterno_finito_ = true;
    return false;
  }
  ESP_LOGI(TAG, "Comando da Home Assistant: %.120s", pl.c_str());
  // solo una scrittura cambia i registri: dopo una semplice lettura non serve rileggerli tutti
  this->esterno_scrittura_ = pl.find("RequestWriting") != std::string::npos;
  this->esterno_finito_ = false;
  this->esterno_risposta_.clear();
  this->passo_ = Passo::ESTERNO;
  this->invia_(pl);
  return true;
}

void NobisBle::update() {
  if (!this->pronto_ || this->passo_ != Passo::FERMO)
    return;
  this->blocchi_.clear();
  this->blocco_pos_ = 0;
  if (!this->identificato_) {
    this->passo_ = Passo::IDENTITA;
    this->invia_("{\"Id\":\"" + this->identity_ + "\",\"Security\":\"" + this->security_ + "\",\"Cmd\":\"Identity\"}");
  } else {
    this->passo_ = Passo::ELENCO_BLOCCHI;
    this->invia_("{\"Cmd\":\"GetBufferId\"}");
  }
}

void NobisBle::invia_(const std::string &pl) {
  std::string corpo = std::string("{\"mt\":\"Q\",\"s\":{\"ss\":\"Apk\",\"sj\":\"") + SESSIONE +
                      "\"},\"r\":{\"rj\":\"Navel\"},\"pl\":" + pl + "}";
  this->coda_.clear();
  std::vector<uint8_t> testa = {'J', 'S', 'O', 'N', (uint8_t) (corpo.size() & 0xFF), (uint8_t) (corpo.size() >> 8), 0xF9, 0x01};
  this->coda_.push_back(testa);
  for (size_t i = 0; i < corpo.size(); i += PEZZO) {
    size_t n = std::min(PEZZO, corpo.size() - i);
    this->coda_.emplace_back(corpo.begin() + i, corpo.begin() + i + n);
  }
  this->coda_pos_ = 0;
  this->attesi_ = -1;
  this->risposta_.clear();
  this->ultimo_pezzo_.clear();
  this->tentativi_lettura_ = 0;
  this->pezzi_letti_ = 0;
  this->inizio_passo_ = millis();
  this->fase_ = Fase::INVIO;
  this->scrivi_prossimo_();
}

void NobisBle::scrivi_prossimo_() {
  if (this->coda_pos_ >= this->coda_.size()) {
    // tutto inviato: se l'avviso con la lunghezza e' gia' arrivato si legge subito
    this->fase_ = Fase::ATTESA_AVVISO;
    if (this->attesi_ > 0) {
      this->fase_ = Fase::LETTURA;
      this->leggi_();
    }
    return;
  }
  auto &p = this->coda_[this->coda_pos_];
  auto st = esp_ble_gattc_write_char(this->parent()->get_gattc_if(), this->parent()->get_conn_id(), this->handle_,
                                     p.size(), p.data(), ESP_GATT_WRITE_TYPE_RSP, ESP_GATT_AUTH_REQ_NONE);
  if (st != ESP_OK)
    this->fallito_("scrittura rifiutata");
}

void NobisBle::leggi_() {
  auto st = esp_ble_gattc_read_char(this->parent()->get_gattc_if(), this->parent()->get_conn_id(), this->handle_,
                                    ESP_GATT_AUTH_REQ_NONE);
  if (st != ESP_OK)
    this->fallito_("lettura rifiutata");
}

void NobisBle::gattc_event_handler(esp_gattc_cb_event_t event, esp_gatt_if_t gattc_if,
                                   esp_ble_gattc_cb_param_t *param) {
  switch (event) {
    case ESP_GATTC_OPEN_EVT:
      this->pronto_ = false;
      this->identificato_ = false;
      this->azzera_();
      break;
    case ESP_GATTC_DISCONNECT_EVT:
      ESP_LOGI(TAG, "Collegamento con la caldaia chiuso");
      this->pronto_ = false;
      this->identificato_ = false;
      this->handle_ = 0;
      this->azzera_();
      break;
    case ESP_GATTC_SEARCH_CMPL_EVT: {
      auto *chr = this->parent()->get_characteristic(esp32_ble_tracker::ESPBTUUID::from_raw(SERVIZIO),
                                                     esp32_ble_tracker::ESPBTUUID::from_raw(CARATTERISTICA));
      if (chr == nullptr) {
        ESP_LOGW(TAG, "Caratteristica del modulo non trovata: non e' un modulo Micronova?");
        this->ultimo_errore_ = "caratteristica non trovata";
        break;
      }
      this->handle_ = chr->handle;
      auto st = esp_ble_gattc_register_for_notify(this->parent()->get_gattc_if(), this->parent()->get_remote_bda(),
                                                  this->handle_);
      if (st != ESP_OK)
        ESP_LOGW(TAG, "Richiesta degli avvisi fallita (%d)", st);
      break;
    }
    case ESP_GATTC_REG_FOR_NOTIFY_EVT:
      if (param->reg_for_notify.handle != this->handle_)
        break;
      this->node_state = esp32_ble_tracker::ClientState::ESTABLISHED;
      this->pronto_ = true;
      ESP_LOGI(TAG, "Collegata al modulo della caldaia");
      // prima lettura un paio di secondi dopo, per lasciare al modulo il tempo di attivare gli avvisi
      this->set_timeout("prima", 2000, [this]() { this->update(); });
      break;
    case ESP_GATTC_WRITE_CHAR_EVT:
      if (param->write.conn_id != this->parent()->get_conn_id() || param->write.handle != this->handle_)
        break;
      if (this->fase_ != Fase::INVIO)
        break;
      if (param->write.status != ESP_GATT_OK) {
        this->fallito_("scrittura non accettata");
        break;
      }
      this->coda_pos_++;
      this->scrivi_prossimo_();
      break;
    case ESP_GATTC_NOTIFY_EVT:
      if (param->notify.conn_id != this->parent()->get_conn_id() || param->notify.handle != this->handle_)
        break;
      if (param->notify.value_len >= 2) {
        this->attesi_ = param->notify.value[0] | (param->notify.value[1] << 8);
        if (this->fase_ == Fase::ATTESA_AVVISO) {
          this->fase_ = Fase::LETTURA;
          this->leggi_();
        }
      }
      break;
    case ESP_GATTC_READ_CHAR_EVT: {
      if (param->read.conn_id != this->parent()->get_conn_id() || param->read.handle != this->handle_)
        break;
      if (this->fase_ != Fase::LETTURA)
        break;
      if (param->read.status != ESP_GATT_OK) {
        // la risposta puo' non essere ancora pronta: si riprova qualche volta
        if (++this->tentativi_lettura_ <= 4) {
          this->set_timeout("rileggi", 200, [this]() {
            if (this->fase_ == Fase::LETTURA)
              this->leggi_();
          });
        } else {
          this->fallito_("lettura non riuscita");
        }
        break;
      }
      std::vector<uint8_t> pezzo(param->read.value, param->read.value + param->read.value_len);
      bool fine = pezzo.empty() || pezzo == this->ultimo_pezzo_;
      if (!fine) {
        this->risposta_.insert(this->risposta_.end(), pezzo.begin(), pezzo.end());
        this->ultimo_pezzo_ = pezzo;
        this->pezzi_letti_++;
      }
      if (fine || (this->attesi_ > 0 && (int) this->risposta_.size() >= this->attesi_) || this->pezzi_letti_ >= 250)
        this->risposta_completa_();
      else
        this->leggi_();
      break;
    }
    default:
      break;
  }
}

void NobisBle::risposta_completa_() {
  this->fase_ = Fase::LIBERO;
  std::vector<uint8_t> &r = this->risposta_;
  if (this->attesi_ > 0 && (int) r.size() > this->attesi_)
    r.resize(this->attesi_);
  size_t da = 0;
  if (r.size() >= 8 && r[0] == 'J' && r[1] == 'S' && r[2] == 'O' && r[3] == 'N')
    da = 8;
  while (da < r.size() && r[da] != '{')
    da++;
  if (da >= r.size()) {
    this->fallito_("risposta vuota");
    return;
  }
  std::string testo(r.begin() + da, r.end());
  ESP_LOGV(TAG, "Risposta (%u byte): %s", (unsigned) testo.size(), testo.c_str());

  if (this->passo_ == Passo::ESTERNO) {
    // la risposta torna a Home Assistant cosi' com'e': la interpreta l'integrazione
    this->esterno_risposta_ = testo;
    this->esterno_ok_ = true;
    this->esterno_finito_ = true;
    this->passo_ = Passo::FERMO;
    this->errori_di_fila_ = 0;
    ESP_LOGI(TAG, "Risposta del comando inoltrata (%u byte)", (unsigned) testo.size());
    // dopo una scrittura i registri si rileggono subito (Home Assistant aspetta la lettura nuova)
    if (this->esterno_scrittura_)
      this->set_timeout("dopo_comando", 1500, [this]() { this->update(); });
    return;
  }

  bool ok = false;
  bool rifiutato = false;
  Passo passo = this->passo_;
  json::parse_json(testo, [&](JsonObject radice) -> bool {
    JsonObject pl = radice["pl"];
    if (pl.isNull())
      return false;
    if (!pl["NackErrCode"].isNull()) {
      ESP_LOGW(TAG, "Il modulo ha rifiutato il comando (codice %d)", pl["NackErrCode"].as<int>());
      rifiutato = true;
      return true;
    }
    if (passo == Passo::IDENTITA) {
      ok = true;
    } else if (passo == Passo::ELENCO_BLOCCHI) {
      JsonArray idx = pl["Indexes"];
      if (idx.isNull())
        idx = pl["indexes"];
      for (JsonVariant v : idx)
        this->blocchi_.push_back(v.as<int>());
      if (this->blocchi_.empty())
        this->blocchi_.push_back(1);
      ok = true;
    } else if (passo == Passo::LETTURA_BLOCCO) {
      JsonArray items = pl["Items"];
      JsonArray values = pl["Values"];
      if (!items.isNull() && !values.isNull()) {
        size_t n = std::min(items.size(), values.size());
        for (size_t i = 0; i < n; i++)
          this->registri_[items[i].as<int>()] = values[i].as<int>();
        ok = n > 0;
      }
    }
    return true;
  });

  if (rifiutato) {
    this->fallito_("comando rifiutato dal modulo");
    return;
  }
  if (!ok) {
    this->fallito_("risposta non capita");
    return;
  }
  this->prossimo_passo_();
}

void NobisBle::prossimo_passo_() {
  char b[64];
  switch (this->passo_) {
    case Passo::IDENTITA:
      this->identificato_ = true;
      ESP_LOGI(TAG, "Identita' accettata dal modulo");
      this->passo_ = Passo::ELENCO_BLOCCHI;
      this->invia_("{\"Cmd\":\"GetBufferId\"}");
      break;
    case Passo::ELENCO_BLOCCHI:
      this->blocco_pos_ = 0;
      this->passo_ = Passo::LETTURA_BLOCCO;
      snprintf(b, sizeof(b), "{\"Cmd\":\"GetBufferReading\",\"BufferId\":%d}", this->blocchi_[0]);
      this->invia_(b);
      break;
    case Passo::LETTURA_BLOCCO:
      this->blocco_pos_++;
      if (this->blocco_pos_ < this->blocchi_.size()) {
        snprintf(b, sizeof(b), "{\"Cmd\":\"GetBufferReading\",\"BufferId\":%d}", this->blocchi_[this->blocco_pos_]);
        this->invia_(b);
      } else {
        this->passo_ = Passo::FERMO;
        this->ultimo_ok_ms_ = millis();
        this->letture_ok_++;
        this->errori_di_fila_ = 0;
        ESP_LOGD(TAG, "Lettura completa: %u registri", (unsigned) this->registri_.size());
      }
      break;
    default:
      this->passo_ = Passo::FERMO;
      break;
  }
}

}  // namespace nobis_ble
}  // namespace esphome

#endif
