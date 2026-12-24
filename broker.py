import asyncio
from amqtt.broker import Broker

config = {
    "listeners": {
        "default": {
            "type": "tcp",
            "bind": "0.0.0.0:1883"
        }
    },
    "sys_interval": 10,
    "auth": {
        "allow-anonymous": True
    }
}

async def start_broker():
    broker = Broker(config)
    print("🚀 Starting MQTT Broker...")
    await broker.start()
    while True:
        await asyncio.sleep(1)

if __name__ == "__main__":
    try:
        asyncio.run(start_broker())
    except KeyboardInterrupt:
        print("⛔ Broker stopped")