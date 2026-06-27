import os
import json
import time
import asyncio
import requests
from bleak import BleakScanner

PK_TOKEN = os.getenv("PK_TOKEN")

HEADERS = {
    "Authorization": PK_TOKEN,
    "User-Agent": "PKAutomation/1.0"
}

STATE_FILE = "state.json"


def get_previous():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)["front"]
    except:
        return None


def save_current(front):
    with open(STATE_FILE, "w") as f:
        json.dump({"front": front}, f)


def hex_to_rgb(hexcolor):
    if not hexcolor:
        return None
    hexcolor = hexcolor.replace("#", "")
    return tuple(int(hexcolor[i:i+2], 16) for i in (0, 2, 4))


def get_front():
    r = requests.get(
        "https://api.pluralkit.me/v2/systems/@me/fronters",
        headers=HEADERS
    )
    r.raise_for_status()

    data = r.json()

    if not data["members"]:
        return None

    m = data["members"][0]

    return {
        "name": m["name"],
        "color": m.get("color")
    }


async def scan_bluetooth():
    devices = await BleakScanner.discover()
    print("\n--- BLE DEVICES ---")
    for d in devices:
        print(d.name, d.address)


def run_cycle():
    current = get_front()
    previous = get_previous()

    if not current:
        return

    if current["name"] != previous:
        print(f"\nFront changed → {current['name']}")

        rgb = hex_to_rgb(current["color"])
        print(f"RGB → {rgb}")

        asyncio.run(scan_bluetooth())

        save_current(current["name"])


if __name__ == "__main__":
    print("PK Automation running...")

    while True:
        try:
            run_cycle()
        except Exception as e:
            print("Error:", e)

        time.sleep(10)