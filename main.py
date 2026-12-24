import subprocess
import sys
import time

def run_script(script_name):
    return subprocess.Popen(
        [sys.executable, script_name],
        creationflags=subprocess.CREATE_NEW_CONSOLE 
    )

if __name__ == "__main__":
    print("🚀 Démarrage du système WSN...")

    print("📡 Démarrage du Broker...")
    broker = run_script("broker.py")
    time.sleep(4)  

    if broker.poll() is not None:
        print("❌ Broker a échoué! Lance: python broker.py")
        sys.exit(1)

    print("🗄️  Démarrage du Collector...")
    collector = run_script("collector.py")
    time.sleep(2)

    print("🌐 Démarrage du Server...")
    server = run_script("server.py")
    time.sleep(2)

    print("✅ Tous les services lancés!")
    print("   Ctrl+C pour arrêter\n")

    try:
        while True:
            time.sleep(5)
    except KeyboardInterrupt:
        print("\n🛑 Arrêt...")
        broker.terminate()
        collector.terminate()
        server.terminate()
        print("✅ Arrêtés.")