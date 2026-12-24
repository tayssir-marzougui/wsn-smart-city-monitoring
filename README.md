# WSN Smart City Environmental Monitoring

Wireless sensor network (WSN) for smart-city environmental monitoring, built with ESP32, MQTT and a Flask real-time dashboard. Final-year project (PFE) carried out at SOCOFAM Machinery, Sfax.

## Features
- ESP32 nodes with DHT11 (temperature, humidity) and LDR (light), FreeRTOS multitasking
- Protocol comparison: MQTT vs HTTP vs ESP-NOW
- Flask dashboard: authentication, live data, network metrics, alerts history
- Automatic SMTP email alerts (temperature above 40°C or latency above 1500 ms)
- 15-node network simulation in Contiki Cooja, with data collected through MQTT and HTTP

## Results

| Protocol | Median latency | Network load | Battery life | Score |
|----------|----------------|--------------|--------------|-------|
| MQTT | 298 ms | 8,619 bits/min | 7.1 days | 0.800 |
| ESP-NOW | 4,285 ms | 12,596 bits/min | 6.9 days | 0.416 |
| HTTP | 4,421 ms | 164,132 bits/min | 6.9 days | 0.200 |

MQTT is the best fit: lowest latency and network load, with only 40 bits of overhead per message against 1,600 bits for HTTP.

## Project structure
```
main.py          Starts the broker, the collector and the dashboard (Windows)
broker.py        MQTT broker (amqtt)
server.py        Flask dashboard and MQTT client
collector.py     Console monitor for the ESP32 nodes (MQTT subscriber)
collect_data.py  Cooja simulation collector (serial socket to MQTT and CSV)
collect_http.py  Cooja simulation collector for HTTP (CSV)
dashboard/       Dashboard pages (HTML)
```

## Run (Windows)
1. Install dependencies: `pip install flask flask-cors paho-mqtt amqtt`
2. Set environment variables (PowerShell):
   ```
   $env:MQTT_BROKER="localhost"
   $env:ADMIN_PASSWORD="your_password"
   $env:SENDER_EMAIL="you@gmail.com"
   $env:SENDER_PASSWORD="your_gmail_app_password"
   $env:RECEIVER_EMAIL="receiver@gmail.com"
   ```
3. Start everything: `python main.py` (broker, collector and dashboard)
4. Open http://localhost:5000 and log in with user `admin` and your `ADMIN_PASSWORD`
5. Flash the ESP32 firmware (set your WiFi and the broker IP in the code)

Email variables are optional: without them the dashboard runs without sending emails.

## Tech stack
ESP32, FreeRTOS, MQTT, Flask, Python, Contiki Cooja, JupyterLab

## Author
Tayssir Marzougui, [LinkedIn](https://linkedin.com/in/tayssir-marzougui-77ba9b342)
