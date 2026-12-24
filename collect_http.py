import socket
import csv
from datetime import datetime

COOJA_HOST = "127.0.0.1"
COOJA_PORT = 1234

CSV_FILE = "http_results.csv"

CSV_HEADER = [
    "timestamp", "node_id", "temperature", "humidity",
    "ldr", "power", "latency_ms", "debit_msg_per_min"
]

def parse_line(line):
    if not line.startswith("HTTP:"):
        return None

    parts = line[5:].split(",")

    if len(parts) < 7:
        return None

    try:
        return {
            "node_id": parts[0],
            "temperature": int(parts[1]),
            "humidity": int(parts[2]),
            "ldr": int(parts[3]),
            "power": int(parts[4]),
            "latency_ms": int(parts[5]),
            "debit_msg_per_min": int(parts[6]),
        }
    except:
        return None

def main():

    print("Starting HTTP Collector...")
    print("CSV:", CSV_FILE)

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(10)

    try:
        sock.connect((COOJA_HOST, COOJA_PORT))
        print("Connected to COOJA\n")
    except Exception as e:
        print("Connection failed:", e)
        return

    with open(CSV_FILE, "w", newline="", encoding="utf-8", buffering=1) as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADER)
        writer.writeheader()

        buffer = ""
        total = 0

        try:
            while True:
                try:
                    chunk = sock.recv(4096).decode("utf-8", errors="ignore")
                except socket.timeout:
                    continue  # 🔥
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

                    if parsed:
                        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                        total += 1
                        print(f"Saved {total}")

                        writer.writerow({
                            "timestamp": ts,
                            **parsed
                        })

        except KeyboardInterrupt:
            print("\nStopped manually")

        finally:
            sock.close()
            print("\nTotal messages:", total)
            print("Saved in:", CSV_FILE)

if __name__ == "__main__":
    main()