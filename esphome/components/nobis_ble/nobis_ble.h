#pragma once

#include "esphome/core/component.h"
#include "esphome/components/ble_client/ble_client.h"

#ifdef USE_ESP32

#include <map>
#include <string>
#include <vector>
#include <cmath>
#include <esp_gattc_api.h>

namespace esphome {
namespace nobis_ble {

enum class Passo : uint8_t { FERMO, IDENTITA, ELENCO_BLOCCHI, LETTURA_BLOCCO, ESTERNO };
enum class Fase : uint8_t { LIBERO, INVIO, ATTESA_AVVISO, LETTURA };

class NobisBle : public PollingComponent, public ble_client::BLEClientNode {
 public:
  void set_identity(const std::string &v) { this->identity_ = v; }
  void set_security_code(const std::string &v) { this->security_ = v; }

  void dump_config() override;
  void update() override;
  void loop() override;
  float get_setup_priority() const override { return setup_priority::AFTER_BLUETOOTH; }
  void gattc_event_handler(esp_gattc_cb_event_t event, esp_gatt_if_t gattc_if,
                           esp_ble_gattc_cb_param_t *param) override;

  /// Valore grezzo di un registro (NAN se non ancora letto o se i dati sono vecchi di oltre 3 minuti).
  float reg(int offset) const;
  /// Registro a 16 bit (byte basso in offset, alto in offset + 1).
  float reg16(int offset) const;
  bool dati_validi() const;
  bool collegata() const { return this->pronto_; }
  uint32_t letture() const { return this->letture_ok_; }
  uint32_t errori() const { return this->errori_; }
  const std::string &ultimo_errore() const { return this->ultimo_errore_; }
  /// Registri letti (offset -> valore grezzo).
  const std::map<int, int> &registri() const { return this->registri_; }
  /// Secondi dall'ultima lettura completa (-1 se mai letta).
  int eta_lettura_s() const { return this->ultimo_ok_ms_ == 0 ? -1 : (int) ((millis() - this->ultimo_ok_ms_) / 1000); }
  bool occupata() const { return this->passo_ != Passo::FERMO; }
  /// Inoltra un comando (il "pl" JSON del protocollo Micronova) arrivato da Home Assistant. Risposta asincrona:
  /// quando comando_finito() e' vero, comando_ok() e comando_risposta() dicono com'e' andata.
  bool avvia_comando(const std::string &pl);
  bool comando_finito() const { return this->esterno_finito_; }
  bool comando_ok() const { return this->esterno_ok_; }
  const std::string &comando_risposta() const { return this->esterno_risposta_; }
  /// Scrive nel log tutti i registri letti (per confrontarli con quelli di Home Assistant).
  void scrivi_registri_nel_log() const;

 protected:
  void invia_(const std::string &pl);
  void scrivi_prossimo_();
  void leggi_();
  void risposta_completa_();
  void prossimo_passo_();
  void fallito_(const char *motivo);
  void azzera_();

  std::string identity_;
  std::string security_;
  uint16_t handle_{0};
  bool pronto_{false};
  bool identificato_{false};
  Passo passo_{Passo::FERMO};
  Fase fase_{Fase::LIBERO};
  uint32_t inizio_passo_{0};
  std::vector<std::vector<uint8_t>> coda_;
  size_t coda_pos_{0};
  int attesi_{-1};
  std::vector<uint8_t> risposta_;
  std::vector<uint8_t> ultimo_pezzo_;
  uint8_t tentativi_lettura_{0};
  uint8_t pezzi_letti_{0};
  std::vector<int> blocchi_;
  size_t blocco_pos_{0};
  std::map<int, int> registri_;
  uint32_t ultimo_ok_ms_{0};
  uint32_t letture_ok_{0};
  uint32_t errori_{0};
  uint8_t errori_di_fila_{0};
  std::string ultimo_errore_;
  bool esterno_finito_{true};
  bool esterno_ok_{false};
  bool esterno_scrittura_{false};
  std::string esterno_risposta_;
};

}  // namespace nobis_ble
}  // namespace esphome

#endif
