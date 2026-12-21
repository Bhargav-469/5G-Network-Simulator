from flask import Flask, render_template, redirect, jsonify
import sys

# ----------------------------------
# Import Attack Engine
# ----------------------------------

sys.path.append("../attack-engine")
import attack

# ----------------------------------
# Import Simulation Engine
# ----------------------------------

sys.path.append("..")
from simulation.simulator import simulator

# ----------------------------------
# Import Isolation Controller
# ----------------------------------

from controller.isolation import get_mode, set_mode

app = Flask(__name__)

SLICE_IPS = {
    "eMBB": "10.45.0.2",
    "URLLC": "10.45.0.3",
    "IoT": "10.45.0.4"
}


# ----------------------------------
# Dashboard
# ----------------------------------

@app.route("/")
def index():

    cpu = simulator.cpu()
    memory = simulator.memory()
    network = simulator.network()
    attack_status = simulator.attack()

    slices = []

    for name, ip in SLICE_IPS.items():

        qos = simulator.qos(name)

        status = "Connected"

        if attack_status["attack"]:

            if attack_status["target"] == name:
                status = "Under Attack"

            elif get_mode() == "weak":
                status = "Degraded"

        slices.append({

            "name": name,
            "ip": ip,
            "status": status,

            "latency": qos["latency"],
            "throughput": qos["throughput"],
            "packet_loss": qos["packet_loss"],
            "jitter": qos["jitter"],
            "health": qos["health"]

        })

    return render_template(

        "index.html",

        cpu=cpu,
        memory=memory,

        sent=network["sent"],
        recv=network["recv"],

        slices=slices,

        attack=attack_status,

        mode=get_mode()

    )


# ----------------------------------
# Live Metrics API
# ----------------------------------

@app.route("/metrics")
def metrics():

    cpu = simulator.cpu()
    memory = simulator.memory()
    network = simulator.network()
    attack_status = simulator.attack()

    slices = []

    for name, ip in SLICE_IPS.items():

        qos = simulator.qos(name)

        status = "Connected"

        if attack_status["attack"]:

            if attack_status["target"] == name:
                status = "Under Attack"

            elif get_mode() == "weak":
                status = "Degraded"

        slices.append({

            "name": name,
            "ip": ip,

            "status": status,

            "latency": qos["latency"],
            "throughput": qos["throughput"],
            "packet_loss": qos["packet_loss"],
            "jitter": qos["jitter"],
            "health": qos["health"],

            "upload": qos["upload"],
            "download": qos["download"]

        })

    return jsonify({

        "cpu": cpu,

        "memory": memory,

        "sent": network["sent"],

        "recv": network["recv"],

        "attack": attack_status,

        "mode": get_mode(),

        "slices": slices

    })


# ----------------------------------
# Attack Controls
# ----------------------------------

@app.route("/attack/<slice_name>")
def attack_slice(slice_name):

    attack.start(slice_name)

    return redirect("/")


@app.route("/stop")
def stop_attack():

    attack.stop()

    return redirect("/")


# ----------------------------------
# Isolation Mode
# ----------------------------------

@app.route("/mode/<mode>")
def change_mode(mode):

    mode = mode.lower()

    if mode in ["strong", "weak"]:

        set_mode(mode)

    return redirect("/")


# ----------------------------------
# Run Flask
# ----------------------------------

if __name__ == "__main__":

    app.run(

        host="0.0.0.0",

        port=5000,

        debug=True

    )
