# WSN Smart City Environmental Monitoring

Wireless sensor network (WSN) for smart-city environmental monitoring, built with ESP32, MQTT and a Flask real-time dashboard. Final-year project (PFE) carried out at SOCOFAM Machinery, Sfax.

## Features
- ESP32 nodes with DHT11 (temperature, humidity) and LDR (light), FreeRTOS multitasking
- Protocol comparison: MQTT vs HTTP vs ESP-NOW
- Flask dashboard: authentication, live data, network metrics, alerts history
- Automatic SMTP email alerts (temperature above 40°C or latency above 1500 ms)
- 15-node network simulation in Contiki Cooja, analysed with Python (Pandas, Matplotlib)

## Results

| Protocol | Median latency | Network load | Battery life | Score |
|----------|----------------|--------------|--------------|-------|
| MQTT | 298 ms | 8,619 bits/min | 7.1 days | 0.800 |
| ESP-NOW | 4,285 ms | 12,596 bits/min | 6.9 days | 0.416 |
| HTTP | 4,421 ms | 164,132 bits/min | 6.9 days | 0.200 |

MQTT is the best fit: lowest latency and network load, with only 40 bits of overhead per message against 1,600 bits for HTTP.

## Project structure
```
firmware/     ESP32 code (Arduino, FreeRTOS)
server/       Flask dashboard and MQTT client
simulation/   Cooja simulation and JupyterLab analysis
docs/         Screenshots and diagrams
```
## Run
1. Make sure an MQTT broker is reachable (port 1883)
2. Set environment variables: `MQTT_BROKER`, `SENDER_EMAIL`, `SENDER_PASSWORD`, `RECEIVER_EMAIL`, `ADMIN_PASSWORD`
3. Run `python server/server.py`
4. Open http://localhost:5000 in your browser (works once the server is running) and log in
5. Flash `firmware/` to the ESP32 (set your WiFi and broker address in the firmware)
## Tech stack
ESP32, FreeRTOS, MQTT, Flask, Python, Contiki Cooja, JupyterLab

## Author
Tayssir Marzougui, [LinkedIn](https://linkedin.com/in/tayssir-marzougui-77ba9b342)
