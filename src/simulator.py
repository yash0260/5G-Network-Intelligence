import csv
import os
import random
from datetime import datetime, timedelta


CELL_IDS = [
    "BUD-001",
    "BUD-002",
    "BUD-003",
    "BUD-004",
    "BUD-005",
]


def generate_normal_kpis(timestamp, cell_id):
    return {
        "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "cell_id": cell_id,
        "scenario": "normal",
        "active_ues": random.randint(20, 60),
        "latency_ms": round(random.uniform(15, 35), 2),
        "throughput_mbps": round(random.uniform(80, 160), 2),
        "packet_loss_pct": round(random.uniform(0.0, 0.8), 2),
        "rsrp_dbm": round(random.uniform(-95, -75), 2),
        "rsrq_db": round(random.uniform(-12, -7), 2),
        "sinr_db": round(random.uniform(15, 30), 2),
        "prb_utilization_pct": round(random.uniform(30, 65), 2),
    }


def generate_congestion_kpis(timestamp, cell_id):
    return {
        "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "cell_id": cell_id,
        "scenario": "congestion",
        "active_ues": random.randint(70, 120),
        "latency_ms": round(random.uniform(60, 120), 2),
        "throughput_mbps": round(random.uniform(30, 80), 2),
        "packet_loss_pct": round(random.uniform(2.0, 8.0), 2),
        "rsrp_dbm": round(random.uniform(-95, -75), 2),
        "rsrq_db": round(random.uniform(-12, -7), 2),
        "sinr_db": round(random.uniform(15, 30), 2),
        "prb_utilization_pct": round(random.uniform(85, 100), 2),
    }


def generate_interference_kpis(timestamp, cell_id):
    return {
        "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "cell_id": cell_id,
        "scenario": "interference",
        "active_ues": random.randint(20, 60),
        "latency_ms": round(random.uniform(40, 90), 2),
        "throughput_mbps": round(random.uniform(30, 90), 2),
        "packet_loss_pct": round(random.uniform(2.0, 6.0), 2),
        "rsrp_dbm": round(random.uniform(-100, -80), 2),
        "rsrq_db": round(random.uniform(-20, -13), 2),
        "sinr_db": round(random.uniform(-5, 10), 2),
        "prb_utilization_pct": round(random.uniform(35, 70), 2),
    }


def generate_backhaul_kpis(timestamp, cell_id):
    return {
        "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "cell_id": cell_id,
        "scenario": "backhaul_degradation",
        "active_ues": random.randint(20, 60),
        "latency_ms": round(random.uniform(80, 160), 2),
        "throughput_mbps": round(random.uniform(20, 70), 2),
        "packet_loss_pct": round(random.uniform(3.0, 10.0), 2),
        "rsrp_dbm": round(random.uniform(-95, -75), 2),
        "rsrq_db": round(random.uniform(-12, -7), 2),
        "sinr_db": round(random.uniform(15, 30), 2),
        "prb_utilization_pct": round(random.uniform(30, 65), 2),
    }


def generate_dataset(number_of_rows=2000):
    dataset = []

    start_time = datetime.now()

    for i in range(number_of_rows):
        timestamp = start_time + timedelta(seconds=i * 30)
        cell_id = random.choice(CELL_IDS)

        scenario = random.choices(
            [
                "normal",
                "congestion",
                "interference",
                "backhaul_degradation",
            ],
            weights=[
                70,
                10,
                10,
                10,
            ],
            k=1,
        )[0]

        if scenario == "normal":
            sample = generate_normal_kpis(timestamp, cell_id)

        elif scenario == "congestion":
            sample = generate_congestion_kpis(timestamp, cell_id)

        elif scenario == "interference":
            sample = generate_interference_kpis(timestamp, cell_id)

        else:
            sample = generate_backhaul_kpis(timestamp, cell_id)

        dataset.append(sample)

    return dataset


def save_dataset(dataset):
    os.makedirs("data", exist_ok=True)

    file_path = "data/5g_network_data.csv"

    fieldnames = [
        "timestamp",
        "cell_id",
        "scenario",
        "active_ues",
        "latency_ms",
        "throughput_mbps",
        "packet_loss_pct",
        "rsrp_dbm",
        "rsrq_db",
        "sinr_db",
        "prb_utilization_pct",
    ]

    with open(file_path, "w", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(dataset)

    return file_path


dataset = generate_dataset(2000)
file_path = save_dataset(dataset)

print("=== 5G NETWORK DATASET GENERATED ===")
print(f"Measurements: {len(dataset)}")
print(f"Cells: {len(CELL_IDS)}")
print(f"Saved to: {file_path}")

print()
print("Scenario distribution:")

scenarios = {}

for row in dataset:
    scenario = row["scenario"]

    if scenario not in scenarios:
        scenarios[scenario] = 0

    scenarios[scenario] += 1

for scenario, count in scenarios.items():
    print(f"{scenario}: {count}")