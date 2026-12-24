import paho.mqtt.client as mqtt
import json
import os
import time

BROKER_IP = os.environ.get("MQTT_BROKER", "localhost")
PORT      = 1883

nodes = {
    "N1": {},
    "N2": {}
}

message_count = 0
start_time    = time.time()

def on_connect(client, userdata, flags, rc):
    print("✅ Connected to MQTT Broker")
    client.subscribe("sensors/#")

def on_message(client, userdata, msg):
    global message_count, start_time

    # Topic: sensors/N1/all  ou  sensors/N2/all
    parts = msg.topic.split("/")
    if len(parts) != 3 or parts[2] != "all":
        return

    node = parts[1]
    if node not in nodes:
        return

    try:
        data = json.loads(msg.payload.decode())
    except:
        print(f"❌ JSON invalide: {msg.payload}")
        return

    # Stocker toutes les valeurs
    nodes[node] = data
    nodes[node]["rx_time"] = int(time.time() * 1000)  # temps réception

    # Débit
    message_count += 1
    elapsed = time.time() - start_time

    if elapsed >= 10:
        debit_s   = message_count / elapsed
        debit_min = debit_s * 60
        print(f"\n📶 Débit: {debit_s:.2f} msg/s | {debit_min:.2f} msg/min")
        message_count = 0
        start_time    = time.time()

    # Affichage si data complète
    d = nodes[node]
    if all(k in d for k in ["temp", "hum", "ldr", "power_mW", "lat_ms"]):

        # Latence réelle = temps réception - temps envoi (millis ESP32 non comparable)
        # On utilise la latence calculée dans l'ESP32 directement
        lat = d.get("lat_ms", "?")

        print(f"\n{'='*40}")
        print(f"📡 Node     : {node}")
        print(f"🌡  Temp     : {d.get('temp')} °C")
        print(f"💧 Humidité : {d.get('hum')} %")
        print(f"💡 LDR      : {d.get('ldr')} | {'☀️ JOUR' if int(d.get('ldr',0)) > 0 else '🌙 NUIT'}")
        print(f"⚡ Power    : {d.get('power_mW')} mW")
        print(f"📶 Débit    : {d.get('debit_msg_min', '?')} msg/min")
        print(f"⏱  Latence  : {lat} ms")
        print(f"{'='*40}")

client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER_IP, PORT, 60)
client.loop_forever()