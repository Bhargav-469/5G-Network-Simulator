import subprocess
import threading
import time

# -----------------------------
# Slice Configuration
# -----------------------------

SLICES = {
    "Slice-1 (eMBB)": "10.45.0.2",
    "Slice-2 (URLLC)": "10.45.0.3",
    "Slice-3 (IoT)"  : "10.45.0.4"
}

PING_INTERVAL = 1


def generate_traffic(slice_name, ip):
    """
    Continuously generates ICMP traffic to simulate user traffic.
    """

    while True:
        print(f"[{slice_name}] Sending traffic to {ip}")

        subprocess.run(
            ["ping", "-c", "1", ip],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        time.sleep(PING_INTERVAL)


def main():

    threads = []

    for name, ip in SLICES.items():

        t = threading.Thread(
            target=generate_traffic,
            args=(name, ip),
            daemon=True
        )

        t.start()
        threads.append(t)

    print("=" * 60)
    print("5G Slice Traffic Generator Started")
    print("=" * 60)

    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()
