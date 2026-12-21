import psutil
import subprocess
import json
import os
import time
import random

# ------------------------
# Project Paths
# ------------------------

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STATUS_FILE = os.path.join(BASE_DIR, "logs", "attack_status.json")
MODE_FILE = os.path.join(BASE_DIR, "logs", "isolation_mode.txt")


class Simulator:

    def __init__(self):

        self.prev_sent = None
        self.prev_recv = None
        self.prev_time = None

    # ------------------------
    # System Metrics
    # ------------------------

    def cpu(self):
        return psutil.cpu_percent(interval=0.1)

    def memory(self):
        return psutil.virtual_memory().percent

    def network(self):
        net = psutil.net_io_counters()

        return {
            "sent": net.bytes_sent,
            "recv": net.bytes_recv
        }

    def bandwidth(self):

        net = psutil.net_io_counters()
        now = time.time()

        if self.prev_time is None:

            self.prev_sent = net.bytes_sent
            self.prev_recv = net.bytes_recv
            self.prev_time = now

            return {
                "upload": 0,
                "download": 0
            }

        dt = now - self.prev_time

        upload = (net.bytes_sent - self.prev_sent) / dt
        download = (net.bytes_recv - self.prev_recv) / dt

        self.prev_sent = net.bytes_sent
        self.prev_recv = net.bytes_recv
        self.prev_time = now

        return {
            "upload": round(upload / 1024, 2),
            "download": round(download / 1024, 2)
        }

    # ------------------------
    # Docker Statistics
    # ------------------------

    def docker(self):

        try:

            result = subprocess.check_output(

                [
                    "docker",
                    "stats",
                    "--no-stream",
                    "--format",
                    "{{json .}}"
                ]

            ).decode()

            containers = []

            for line in result.splitlines():
                containers.append(json.loads(line))

            return containers

        except:
            return []

    # ------------------------
    # Attack Status
    # ------------------------

    def attack(self):

        if not os.path.exists(STATUS_FILE):

            return {
                "attack": False,
                "target": None
            }

        with open(STATUS_FILE) as f:
            return json.load(f)

    # ------------------------
    # Isolation Mode
    # ------------------------

    def isolation_mode(self):

        if not os.path.exists(MODE_FILE):
            return "strong"

        return open(MODE_FILE).read().strip().lower()

    # ------------------------
    # Live QoS Calculator
    # ------------------------

    def qos(self, slice_name):

        cpu = self.cpu()
        mem = self.memory()

        bw = self.bandwidth()

        upload = bw["upload"]
        download = bw["download"]

        attack = self.attack()

        mode = self.isolation_mode()

        # -------- Base values (derived from live metrics) --------

        latency = round(
            5 +
            cpu * 0.20 +
            random.uniform(0, 1),
            2
        )

        throughput = round(
            max(
                10,
                120 -
                cpu * 0.60 -
                mem * 0.20
            ),
            2
        )

        packet_loss = round(
            max(
                0,
                cpu * 0.03 +
                random.uniform(0, 0.3)
            ),
            2
        )

        jitter = round(
            latency * 0.15,
            2
        )

        # -------- Attack Effect --------

        if attack["attack"]:

            if attack["target"] == slice_name:

                latency *= 4

                throughput *= 0.35

                packet_loss += 30

                jitter *= 5

            elif mode == "weak":

                latency *= 1.6

                throughput *= 0.8

                packet_loss += 5

                jitter *= 2

        health = max(
            0,
            round(
                100 -
                packet_loss -
                latency / 2,
                1
            )
        )

        return {

            "latency": round(latency, 2),

            "throughput": round(throughput, 2),

            "packet_loss": round(packet_loss, 2),

            "jitter": round(jitter, 2),

            "health": health,

            "upload": upload,

            "download": download

        }


simulator = Simulator()
