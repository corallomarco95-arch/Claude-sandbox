"""Invio stampe alla Bambu Lab P2S in rete locale (FTPS + MQTT).

Comandi:
  python bambu.py stato                      # legge lo stato della stampante (sola lettura)
  python bambu.py invia FILE.gcode.3mf       # carica il file e avvia la stampa
        [--piatto N] [--ams 0,1] [--no-livellamento]

Configurazione: stampante/config.json (NON va su git), vedi config.esempio.json.
Dipendenze: pip install paho-mqtt
"""
import argparse, ftplib, json, os, socket, ssl, sys, time

QUI = os.path.dirname(os.path.abspath(__file__))


def carica_config():
    p = os.path.join(QUI, "config.json")
    if not os.path.exists(p):
        sys.exit(f"Manca {p}: copia config.esempio.json in config.json e compila IP, seriale e codice di accesso.")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def ssl_ctx():
    # la stampante usa un certificato autofirmato
    c = ssl.create_default_context()
    c.check_hostname = False
    c.verify_mode = ssl.CERT_NONE
    return c


class FTPSImplicito(ftplib.FTP_TLS):
    """FTPS implicito (porta 990) con riuso della sessione TLS sul canale dati."""
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self._sock = None

    @property
    def sock(self):
        return self._sock

    @sock.setter
    def sock(self, value):
        if value is not None and not isinstance(value, ssl.SSLSocket):
            value = self.context.wrap_socket(value)
        self._sock = value

    def ntransfercmd(self, cmd, rest=None):
        conn, size = ftplib.FTP.ntransfercmd(self, cmd, rest)
        if self._prot_p:
            conn = self.context.wrap_socket(conn, server_hostname=self.host, session=self.sock.session)
        return conn, size


def carica_file(cfg, percorso):
    nome = os.path.basename(percorso)
    ftp = FTPSImplicito(context=ssl_ctx())
    ftp.connect(cfg["ip"], 990, timeout=30)
    ftp.login("bblp", cfg["codice_accesso"])
    ftp.prot_p()
    with open(percorso, "rb") as f:
        ftp.storbinary(f"STOR {nome}", f)
    ftp.quit()
    return nome


def mqtt_client(cfg):
    import paho.mqtt.client as mqtt
    try:
        c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    except AttributeError:  # paho-mqtt < 2
        c = mqtt.Client()
    c.username_pw_set("bblp", cfg["codice_accesso"])
    c.tls_set_context(ssl_ctx())
    c.tls_insecure_set(True)
    c.connect(cfg["ip"], 8883, 60)
    return c


def stato(cfg, attesa=8):
    seriale = cfg["seriale"]
    dati = {}

    def on_message(client, userdata, msg):
        try:
            p = json.loads(msg.payload).get("print", {})
        except Exception:
            return
        dati.update({k: v for k, v in p.items() if not isinstance(v, (dict, list))})

    c = mqtt_client(cfg)
    c.on_message = on_message
    c.subscribe(f"device/{seriale}/report")
    c.loop_start()
    c.publish(f"device/{seriale}/request",
              json.dumps({"pushing": {"sequence_id": "0", "command": "pushall"}}))
    time.sleep(attesa)
    c.loop_stop(); c.disconnect()
    chiavi = ["gcode_state", "mc_percent", "mc_remaining_time", "subtask_name",
              "nozzle_temper", "bed_temper", "print_error"]
    return {k: dati.get(k) for k in chiavi}


def invia(cfg, percorso, piatto=1, ams=None, livellamento=True):
    if not percorso.endswith(".gcode.3mf"):
        sys.exit("Serve un file già preparato (.gcode.3mf): in Bambu Studio 'Esporta file del piatto preparato'.")
    s = stato(cfg, attesa=5)
    if s.get("gcode_state") in ("RUNNING", "PREPARE", "PAUSE"):
        sys.exit(f"Stampante occupata (stato {s.get('gcode_state')}): non invio.")
    nome = carica_file(cfg, percorso)
    ams = ams if ams is not None else cfg.get("ams_mappa_predefinita", [])
    comando = {"print": {
        "sequence_id": "0", "command": "project_file",
        "param": f"Metadata/plate_{piatto}.gcode",
        "project_id": "0", "profile_id": "0", "task_id": "0", "subtask_id": "0",
        "subtask_name": nome.replace(".gcode.3mf", ""),
        "url": f"ftp://{nome}", "md5": "",
        "timelapse": False, "bed_type": "auto", "bed_levelling": livellamento,
        "flow_cali": False, "vibration_cali": False, "layer_inspect": False,
        "use_ams": bool(ams), "ams_mapping": ams,
    }}
    c = mqtt_client(cfg)
    c.loop_start()
    c.publish(f"device/{cfg['seriale']}/request", json.dumps(comando)).wait_for_publish()
    c.loop_stop(); c.disconnect()
    time.sleep(10)
    return stato(cfg, attesa=5)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("stato")
    i = sub.add_parser("invia")
    i.add_argument("file")
    i.add_argument("--piatto", type=int, default=1)
    i.add_argument("--ams", help="slot AMS per ogni filamento del file, es. 0,1")
    i.add_argument("--no-livellamento", action="store_true")
    a = ap.parse_args()
    cfg = carica_config()
    try:
        if a.cmd == "stato":
            print(json.dumps(stato(cfg), indent=2, ensure_ascii=False))
        else:
            ams = [int(x) for x in a.ams.split(",")] if a.ams else None
            print(json.dumps(invia(cfg, a.file, a.piatto, ams, not a.no_livellamento),
                             indent=2, ensure_ascii=False))
    except (socket.error, ftplib.Error, ssl.SSLError) as e:
        sys.exit(f"Errore di rete verso la stampante ({cfg['ip']}): {e}\n"
                 "Controlla che PC e stampante siano sulla stessa rete e che l'accesso LAN sia attivo.")


if __name__ == "__main__":
    main()
