import os

import joblib
import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


DATA_PATH = "data/5g_network_data.csv"
MODEL_PATH = "models/anomaly_detector.joblib"
RESULTS_PATH = "results/anomaly_predictions.csv"


FEATURES = [
    "active_ues",
    "latency_ms",
    "throughput_mbps",
    "packet_loss_pct",
    "rsrp_dbm",
    "rsrq_db",
    "sinr_db",
    "prb_utilization_pct",
]


def load_data():
    data = pd.read_csv(DATA_PATH)

    print("Dataset loaded successfully.")
    print(f"Total measurements: {len(data)}")

    return data


def prepare_training_and_test_data(data):
    normal_data = data[
        data["scenario"] == "normal"
    ].copy()

    anomaly_data = data[
        data["scenario"] != "normal"
    ].copy()

    normal_train, normal_test = train_test_split(
        normal_data,
        test_size=0.30,
        random_state=42,
    )

    test_data = pd.concat(
        [
            normal_test,
            anomaly_data,
        ]
    )

    test_data = test_data.sample(
        frac=1,
        random_state=42,
    ).reset_index(drop=True)

    print()
    print("=== DATA SPLIT ===")
    print(
        f"Normal training measurements: "
        f"{len(normal_train)}"
    )

    print(
        f"Unseen normal test measurements: "
        f"{len(normal_test)}"
    )

    print(
        f"Anomaly test measurements: "
        f"{len(anomaly_data)}"
    )

    print(
        f"Total evaluation measurements: "
        f"{len(test_data)}"
    )

    return normal_train, test_data


def train_model(normal_train):
    x_train = normal_train[FEATURES]

    print()
    print(
        f"Training Isolation Forest on "
        f"{len(x_train)} healthy measurements..."
    )

    model = Pipeline(
        [
            (
                "scaler",
                StandardScaler(),
            ),
            (
                "isolation_forest",
                IsolationForest(
                    n_estimators=200,
                    contamination=0.02,
                    random_state=42,
                ),
            ),
        ]
    )

    model.fit(x_train)

    return model


def add_predictions(model, data):
    data = data.copy()

    x = data[FEATURES]

    predictions = model.predict(x)

    data["anomaly_prediction"] = predictions

    data["predicted_status"] = (
        data["anomaly_prediction"].map(
            {
                1: "normal",
                -1: "anomaly",
            }
        )
    )

    return data


def evaluate_model(model, test_data):
    evaluated_data = add_predictions(
        model,
        test_data,
    )

    actual = evaluated_data[
        "scenario"
    ].apply(
        lambda scenario:
        0 if scenario == "normal" else 1
    )

    predicted = evaluated_data[
        "anomaly_prediction"
    ].apply(
        lambda prediction:
        0 if prediction == 1 else 1
    )

    accuracy = accuracy_score(
        actual,
        predicted,
    )

    print()
    print(
        "=== UNSEEN DATA EVALUATION ==="
    )

    print(
        f"Accuracy: {accuracy * 100:.2f}%"
    )

    print()
    print("Confusion Matrix:")

    print(
        confusion_matrix(
            actual,
            predicted,
        )
    )

    print()
    print("Classification Report:")

    print(
        classification_report(
            actual,
            predicted,
            target_names=[
                "Normal",
                "Anomaly",
            ],
        )
    )


def save_results(model, full_data):
    os.makedirs(
        "models",
        exist_ok=True,
    )

    os.makedirs(
        "results",
        exist_ok=True,
    )

    full_predictions = add_predictions(
        model,
        full_data,
    )

    joblib.dump(
        model,
        MODEL_PATH,
    )

    full_predictions.to_csv(
        RESULTS_PATH,
        index=False,
    )

    print(
        f"Model saved to: {MODEL_PATH}"
    )

    print(
        f"Predictions saved to: "
        f"{RESULTS_PATH}"
    )


def main():
    print(
        "=== 5G NETWORK ANOMALY DETECTOR ==="
    )

    print()

    data = load_data()

    normal_train, test_data = (
        prepare_training_and_test_data(
            data
        )
    )

    model = train_model(
        normal_train
    )

    evaluate_model(
        model,
        test_data,
    )

    save_results(
        model,
        data,
    )


if __name__ == "__main__":
    main()