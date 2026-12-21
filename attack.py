import json
import os
import random
import threading
import time

STATUS_FILE = "../logs/attack_status.json"
LOG_FILE = "../logs/attack.log"

running = False


def save_status(target, state):

    data = {
        "attack": state,
        "target": target,
        "timestamp": time.strftime("%H:%M:%S")
    }

    with open(STATUS_FILE, "w") as f:
        json.dump(data, f, indent=4)


def write_log(message):

    with open(LOG_FILE, "a") as f:
        f.write(
            "[" +
            time.strftime("%H:%M:%S") +
            "] " +
            message +
            "\n"
        )


def traffic():

    while running:

        x = 0

        for i in range(2000000):
            x += random.randint(1, 10)

        time.sleep(0.05)


def start(target):

    global running

    if running:
        return

    running = True

    save_status(target, True)

    write_log("Attack Started -> " + target)

    threading.Thread(
        target=traffic,
        daemon=True
    ).start()


def stop():

    global running

    running = False

    save_status(None, False)

    write_log("Attack Stopped")
