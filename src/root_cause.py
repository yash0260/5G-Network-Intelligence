import os

import pandas as pd


INPUT_PATH = "results/anomaly_predictions.csv"
OUTPUT_PATH = "results/root_cause_analysis.csv"

MIN_DIAGNOSTIC_SCORE = 5


def diagnose_root_cause(row):
    # If the ML model considers the measurement normal,
    # there is no incident to diagnose.
    if row["predicted_status"] == "normal":
        return "none", 0, "No anomaly detected"

    scores = {
        "congestion": 0,
        "interference": 0,
        "backhaul_degradation": 0,
    }

    evidence = {
        "congestion": [],
        "interference": [],
        "backhaul_degradation": [],
    }

    # -------------------------------------------------
    # CONGESTION
    # -------------------------------------------------

    if row["active_ues"] >= 70:
        scores["congestion"] += 2

        evidence["congestion"].append(
            f"high active UE count ({int(row['active_ues'])})"
        )

    if row["prb_utilization_pct"] >= 85:
        scores["congestion"] += 3

        evidence["congestion"].append(
            f"very high PRB utilization "
            f"({row['prb_utilization_pct']:.1f}%)"
        )

    if row["latency_ms"] >= 60:
        scores["congestion"] += 1

        evidence["congestion"].append(
            f"high latency ({row['latency_ms']:.1f} ms)"
        )

    if row["packet_loss_pct"] >= 2:
        scores["congestion"] += 1

        evidence["congestion"].append(
            f"elevated packet loss "
            f"({row['packet_loss_pct']:.1f}%)"
        )

    if row["throughput_mbps"] <= 80:
        scores["congestion"] += 1

        evidence["congestion"].append(
            f"reduced throughput "
            f"({row['throughput_mbps']:.1f} Mbps)"
        )

    # -------------------------------------------------
    # RADIO INTERFERENCE
    # -------------------------------------------------

    if row["sinr_db"] <= 10:
        scores["interference"] += 3

        evidence["interference"].append(
            f"poor SINR ({row['sinr_db']:.1f} dB)"
        )

    if row["rsrq_db"] <= -13:
        scores["interference"] += 3

        evidence["interference"].append(
            f"poor RSRQ ({row['rsrq_db']:.1f} dB)"
        )

    if row["packet_loss_pct"] >= 2:
        scores["interference"] += 1

        evidence["interference"].append(
            f"elevated packet loss "
            f"({row['packet_loss_pct']:.1f}%)"
        )

    if row["throughput_mbps"] <= 90:
        scores["interference"] += 1

        evidence["interference"].append(
            f"reduced throughput "
            f"({row['throughput_mbps']:.1f} Mbps)"
        )

    if row["prb_utilization_pct"] < 80:
        scores["interference"] += 1

        evidence["interference"].append(
            "radio resources are not saturated"
        )

    # -------------------------------------------------
    # BACKHAUL DEGRADATION
    # -------------------------------------------------

    if row["latency_ms"] >= 80:
        scores["backhaul_degradation"] += 2

        evidence["backhaul_degradation"].append(
            f"very high latency "
            f"({row['latency_ms']:.1f} ms)"
        )

    if row["throughput_mbps"] <= 70:
        scores["backhaul_degradation"] += 2

        evidence["backhaul_degradation"].append(
            f"low throughput "
            f"({row['throughput_mbps']:.1f} Mbps)"
        )

    if row["packet_loss_pct"] >= 3:
        scores["backhaul_degradation"] += 2

        evidence["backhaul_degradation"].append(
            f"high packet loss "
            f"({row['packet_loss_pct']:.1f}%)"
        )

    # Healthy radio conditions increase the likelihood
    # that the problem is outside the radio interface.

    if row["sinr_db"] >= 15:
        scores["backhaul_degradation"] += 1

        evidence["backhaul_degradation"].append(
            f"healthy SINR ({row['sinr_db']:.1f} dB)"
        )

    if row["rsrq_db"] >= -12:
        scores["backhaul_degradation"] += 1

        evidence["backhaul_degradation"].append(
            f"healthy RSRQ ({row['rsrq_db']:.1f} dB)"
        )

    if row["prb_utilization_pct"] <= 65:
        scores["backhaul_degradation"] += 1

        evidence["backhaul_degradation"].append(
            f"normal PRB utilization "
            f"({row['prb_utilization_pct']:.1f}%)"
        )

    # -------------------------------------------------
    # SELECT MOST LIKELY CAUSE
    # -------------------------------------------------

    predicted_cause = max(
        scores,
        key=scores.get,
    )

    highest_score = scores[predicted_cause]

    # An anomaly can be real without matching any of our
    # currently supported root-cause patterns strongly enough.
    if highest_score < MIN_DIAGNOSTIC_SCORE:
        return (
            "unknown",
            highest_score,
            (
                "Anomaly detected, but available KPI evidence "
                "is insufficient to assign a reliable root cause"
            ),
        )

    cause_evidence = "; ".join(
        evidence[predicted_cause]
    )

    return (
        predicted_cause,
        highest_score,
        cause_evidence,
    )


def analyze_incidents(data):
    diagnoses = data.apply(
        diagnose_root_cause,
        axis=1,
    )

    data = data.copy()

    data["predicted_root_cause"] = [
        result[0] for result in diagnoses
    ]

    data["diagnostic_score"] = [
        result[1] for result in diagnoses
    ]

    data["diagnostic_evidence"] = [
        result[2] for result in diagnoses
    ]

    return data


def evaluate_root_cause(data):
    actual_incidents = data[
        data["scenario"] != "normal"
    ]

    detected_incidents = actual_incidents[
        actual_incidents["predicted_status"] == "anomaly"
    ]

    correctly_diagnosed = detected_incidents[
        detected_incidents["scenario"]
        == detected_incidents["predicted_root_cause"]
    ]

    all_detected_anomalies = data[
        data["predicted_status"] == "anomaly"
    ]

    unknown_diagnoses = all_detected_anomalies[
        all_detected_anomalies[
            "predicted_root_cause"
        ] == "unknown"
    ]

    if len(detected_incidents) > 0:
        diagnosis_accuracy = (
            len(correctly_diagnosed)
            / len(detected_incidents)
        ) * 100
    else:
        diagnosis_accuracy = 0

    if len(actual_incidents) > 0:
        end_to_end_accuracy = (
            len(correctly_diagnosed)
            / len(actual_incidents)
        ) * 100
    else:
        end_to_end_accuracy = 0

    print()
    print("=== ROOT-CAUSE ANALYSIS RESULTS ===")

    print(
        f"Actual incidents: "
        f"{len(actual_incidents)}"
    )

    print(
        f"Incidents detected by ML: "
        f"{len(detected_incidents)}"
    )

    print(
        f"Correctly diagnosed incidents: "
        f"{len(correctly_diagnosed)}"
    )

    print(
        f"Unknown anomaly diagnoses: "
        f"{len(unknown_diagnoses)}"
    )

    print(
        f"Root-cause accuracy among detected incidents: "
        f"{diagnosis_accuracy:.2f}%"
    )

    print(
        f"End-to-end incident identification rate: "
        f"{end_to_end_accuracy:.2f}%"
    )


def show_example_incidents(data):
    incidents = data[
        data["predicted_root_cause"] != "none"
    ].head(8)

    print()
    print("=== EXAMPLE INCIDENTS ===")

    for _, row in incidents.iterrows():
        print()

        print(
            f"Cell: {row['cell_id']} | "
            f"Time: {row['timestamp']}"
        )

        print(
            f"Detected Cause: "
            f"{row['predicted_root_cause']}"
        )

        print(
            f"Diagnostic Score: "
            f"{row['diagnostic_score']}"
        )

        print(
            f"Evidence: "
            f"{row['diagnostic_evidence']}"
        )


def save_results(data):
    os.makedirs(
        "results",
        exist_ok=True,
    )

    data.to_csv(
        OUTPUT_PATH,
        index=False,
    )

    print()

    print(
        f"Root-cause results saved to: "
        f"{OUTPUT_PATH}"
    )


def main():
    print(
        "=== 5G NETWORK ROOT-CAUSE ANALYSIS ==="
    )

    print()

    data = pd.read_csv(
        INPUT_PATH
    )

    print(
        f"Loaded {len(data)} network measurements."
    )

    analyzed_data = analyze_incidents(
        data
    )

    evaluate_root_cause(
        analyzed_data
    )

    show_example_incidents(
        analyzed_data
    )

    save_results(
        analyzed_data
    )


if __name__ == "__main__":
    main()