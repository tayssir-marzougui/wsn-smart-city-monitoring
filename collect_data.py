import socket
import csv
from datetime import datetime
import paho.mqtt.client as mqtt

# ── COOJA Serial Socket ─────────────────────
COOJA_HOST = "127.0.0.1"
COOJA_PORT = 1234

# ── MQTT config ─────────────────────────────c
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT   = 1883
MQTT_TOPIC  = "iot/sensor"

# ── CSV ─────────────────────────────────────
CSV_FILE = "sensor_data.csv"
CSV_HEADER = [
    "timestamp", "node_id", "temperature", "humidity",
    "ldr", "power", "latency_ms", "debit_msg_per_min", "raw"
]

# ── MQTT client ─────────────────────────────
def make_mqtt_client():
    try:
        client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,
                             client_id="collector")
    except:
        client = mqtt.Client(client_id="collector")
    return client

# ── PARSE ───────────────────────────────────
def parse_line(line):
    line = line.strip()
    if line.startswith("MQTT:"):
        line = line[5:]
    parts = line.split(",")
    if len(parts) < 7:
        return None
    try:
        return {
            "node_id":           parts[0],
            "temperature":       int(parts[1]),
            "humidity":          int(parts[2]),
            "ldr":               int(parts[3]),
            "power":             int(parts[4]),
            "latency_ms":        int(parts[5]),
            "debit_msg_per_min": int(parts[6]),
        }
    except:
        return None

# ── DISPLAY ─────────────────────────────────
def format_display(d, ts):
    print(f"\n{'─'*32}")
    print(f"  Node       : {d['node_id']}")
    print(f"  Temperature: {d['temperature']} C")
    print(f"  Humidity   : {d['humidity']} %")
    print(f"  LDR        : {d['ldr']}")
    print(f"  Power      : {d['power']} W")
    print(f"  Latency    : {d['latency_ms']} ms")
    print(f"  Debit      : {d['debit_msg_per_min']} msg/min")
    print(f"  Time       : {ts}")
    print(f"{'─'*32}")

# ── MAIN ────────────────────────────────────
def main():
    print("=" * 40)
    print("  MQTT + COOJA Collector")
    print("=" * 40)

    # MQTT
    client = make_mqtt_client()
    mqtt_ok = False
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        client.loop_start()
        mqtt_ok = True
        print("Connected to MQTT broker:", MQTT_BROKER)
    except Exception as e:
        print("MQTT OFF:", e)

    # COOJA
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(10)
    try:
        print(f"Connecting to COOJA at {COOJA_HOST}:{COOJA_PORT}...")
        sock.connect((COOJA_HOST, COOJA_PORT))
        print("Connected to COOJA\n")
    except Exception as e:
        print("COOJA connection failed:", e)
        if mqtt_ok:
            client.loop_stop()
            client.disconnect()
        return

    # CSV
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADER)
        writer.writeheader()
        f.flush()
        print(f"CSV created: {CSV_FILE}")

        buffer = ""
        total  = 0

        try:
            while True:
                chunk = sock.recv(4096).decode("utf-8", errors="ignore")
                if not chunk:
                    break

                buffer += chunk

                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    line = line.strip()
                    if not line:
                        continue

                    print("RAW:", line)

                    parsed = parse_line(line)
                    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                    if parsed:
                        total += 1
                        format_display(parsed, ts)

                        # MQTT publish
                        if mqtt_ok:
                            topic   = f"{MQTT_TOPIC}/{parsed['node_id']}"
                            payload = ",".join([
                                parsed["node_id"],
                                str(parsed["temperature"]),
                                str(parsed["humidity"]),
                                str(parsed["ldr"]),
                                str(parsed["power"]),
                                str(parsed["latency_ms"]),
                                str(parsed["debit_msg_per_min"])
                            ])
                            client.publish(topic, payload)

                        # CSV write
                        writer.writerow({
                            "timestamp":         ts,
                            "node_id":           parsed["node_id"],
                            "temperature":       parsed["temperature"],
                            "humidity":          parsed["humidity"],
                            "ldr":               parsed["ldr"],
                            "power":             parsed["power"],
                            "latency_ms":        parsed["latency_ms"],
                            "debit_msg_per_min": parsed["debit_msg_per_min"],
                            "raw":               line
                        })
                        f.flush()
                        print(f"✅ Row {total} saved")

        except KeyboardInterrupt:
            print("\nStopped by user")

        finally:
            sock.close()
            if mqtt_ok:
                client.loop_stop()
                client.disconnect()
            print(f"\nTotal messages: {total}")
            print(f"Saved in: {CSV_FILE}")

if __name__ == "__main__":
    main()