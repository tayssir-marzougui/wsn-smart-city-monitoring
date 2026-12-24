from flask import Flask, jsonify, render_template, request, session, redirect
from flask_cors import CORS
import paho.mqtt.client as mqtt
import threading
import json
import os
import time
from datetime import datetime
import smtplib
from email.message import EmailMessage


# ================= CONFIG (from environment variables) =================
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465
SENDER_EMAIL = os.environ.get("SENDER_EMAIL", "")
SENDER_PASSWORD = os.environ.get("SENDER_PASSWORD", "")
RECEIVER_EMAIL = os.environ.get("RECEIVER_EMAIL", "")
ENABLE_EMAIL_ALERTS = bool(SENDER_EMAIL and SENDER_PASSWORD and RECEIVER_EMAIL)
MQTT_BROKER = os.environ.get("MQTT_BROKER", "localhost")
ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")


# ================= FLASK =================
app = Flask(__name__, template_folder='dashboard')
app.secret_key = os.environ.get("SECRET_KEY", "change-me")
CORS(app)

# ================= DATA =================
latest = {
    "N1": {
        "temp": "--",
        "hum": "--",
        "light": "--",
        "power": "--",
        "latency": "--",
        "debit": "--",
        "state": "--"
    },

    "N2": {
        "temp": "--",
        "hum": "--",
        "light": "--",
        "power": "--",
        "latency": "--",
        "debit": "--",
        "state": "--"
    }
}

alerts_history = []
last_alert_time = {"N1": 0, "N2": 0}

# ================= ALERTS ENGINE =================
def trigger_alert(node, metric, val, limit, message):
    global alerts_history, last_alert_time
    now = time.time()
    
    # Rate limit: 60 seconds cooldown per node to prevent spam
    if now - last_alert_time.get(node, 0) < 60:
        return

    last_alert_time[node] = now
    
    timestamp = datetime.now().strftime("%H:%M:%S")
    alert_obj = {
        "time": timestamp,
        "node": node,
        "metric": metric,
        "val": val,
        "limit": limit,
        "message": message,
        "type": "CRITICAL"
    }
    
    alerts_history.insert(0, alert_obj)
    if len(alerts_history) > 50:
        alerts_history.pop()
        
    print(f"\n🚨 [WEBHOOK ALERT SENT] {node} - {message} (Val: {val})")

    # --- EMAIL DISPATCH ---
    if ENABLE_EMAIL_ALERTS:
        try:
            msg = EmailMessage()
            msg['Subject'] = f"WSN CRITICAL ALERT: {node} - {message}"
            msg['From'] = SENDER_EMAIL
            msg['To'] = RECEIVER_EMAIL
            msg.set_content(f"Alert triggered at {timestamp}\nNode: {node}\nMetric: {metric}\nValue: {val}\nThreshold: {limit}\n\nPlease check the dashboard immediately.")
            
            with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as smtp:
                smtp.login(SENDER_EMAIL, SENDER_PASSWORD)
                smtp.send_message(msg)
            print("✉️  Email notification sent successfully!")
        except Exception as e:
            print("❌ Failed to send email alert:", e)

def check_thresholds(node, data):
    temp = float(data.get("temp", 0))
    lat = float(data.get("lat_ms", 0))
    
    if temp > 40.0:
        trigger_alert(node, "Temperature", temp, "40.0 °C", "Core Overheating!")
    if lat > 1500.0:
        trigger_alert(node, "Latency", lat, "1500 ms", "Severe Network Delay!")

# ================= MQTT ================= 
def on_connect(client, userdata, flags, rc, properties=None):

    if rc == 0:
        print("✅ Connected to MQTT Broker")
        client.subscribe("sensors/#")
    else:
        print("❌ MQTT Failed")

def on_message(client, userdata, msg):

    global latest

    try:
        print("\n📩 MQTT MESSAGE RECEIVED")

        topic = msg.topic
        payload = msg.payload.decode()

        print("TOPIC :", topic)
        print("DATA  :", payload)

        # sensors/N2/all
        parts = topic.split("/")

        if len(parts) != 3:
            print("❌ Invalid topic")
            return

        node = parts[1]

        if node not in latest:
            print("❌ Unknown node")
            return

        data = json.loads(payload)

        latest[node]["temp"] = round(float(data.get("temp", 0)), 1)

        latest[node]["hum"] = round(float(data.get("hum", 0)), 1)

        latest[node]["light"] = int(data.get("ldr", 0))

        latest[node]["power"] = round(float(data.get("power_mW", 0)), 1)

        latest[node]["latency"] = round(float(data.get("lat_ms", 0)), 1)

        latest[node]["debit"] = round(float(data.get("debit_msg_min", 0)), 2)

        if int(data.get("ldr", 0)) > 0:
            latest[node]["state"] = "JOUR"
        else:
            latest[node]["state"] = "NUIT"

        print(f"✅ {node} UPDATED")
        
        # Check alerts
        check_thresholds(node, data)

    except Exception as e:
        print("❌ ERROR :", e)

def mqtt_thread():

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

    client.on_connect = on_connect
    client.on_message = on_message

    # IMPORTANT
    client.connect(MQTT_BROKER, 1883, 60)

    client.loop_forever()

# START MQTT THREAD
threading.Thread(target=mqtt_thread, daemon=True).start()

# ================= ROUTES =================

@app.route("/")
def home():

    if not session.get("ok"):
        return redirect("/login")

    return render_template("index.html")

@app.route("/api/live")
def api_live():

    print("📡 API LIVE CALLED")
    print(latest)

    return jsonify(latest)

# ================= LOGIN =================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        user = request.form.get("user")
        pwd  = request.form.get("pwd")

        if user == ADMIN_USER and ADMIN_PASSWORD and pwd == ADMIN_PASSWORD:

            session["ok"] = True
            return redirect("/")

        return redirect("/login?error=invalid")

    return render_template("login.html")

# ================= PAGE 2 =================

@app.route("/page2")
def page2():

    if not session.get("ok"):
        return redirect("/login")

    return render_template("page2.html")

# ================= ALERTS =================

@app.route("/alerts")
def alerts_page():

    if not session.get("ok"):
        return redirect("/login")

    return render_template("alerts.html")

@app.route("/api/alerts")
def api_alerts():
    return jsonify(alerts_history)

# ================= LOGOUT =================

@app.route("/logout")
def logout():

    session.clear()
    return redirect("/login")

# ================= RUN =================

if __name__ == "__main__":

    print("🚀 WSN Server Running")
    print("🌐 http://localhost:5000")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )