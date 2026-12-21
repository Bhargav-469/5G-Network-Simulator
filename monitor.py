import time
import psutil


def collect_metrics():
    """
    Collect CPU, memory and network statistics.
    """

    cpu = psutil.cpu_percent(interval=1)

    memory = psutil.virtual_memory().percent

    network = psutil.net_io_counters()

    return {
        "cpu": cpu,
        "memory": memory,
        "bytes_sent": network.bytes_sent,
        "bytes_recv": network.bytes_recv
    }


def main():

    print("=" * 60)
    print("5G Slice Resource Monitor")
    print("=" * 60)

    while True:

        metrics = collect_metrics()

        print(f"""
CPU Usage      : {metrics['cpu']} %
Memory Usage   : {metrics['memory']} %
Bytes Sent     : {metrics['bytes_sent']}
Bytes Received : {metrics['bytes_recv']}
--------------------------------------------------------
""")

        time.sleep(2)


if __name__ == "__main__":
    main()
