# 5G Network Intelligence
## Live Demo

[Open the 5G Network Intelligence Dashboard](https://5g-network-intelligence-zans3kqwkv3mxe4kg4bxch.streamlit.app)

---

A 5G network monitoring and anomaly detection project built around simulated radio access network data.

The system generates KPI measurements from multiple simulated 5G cells, detects unusual network behavior using an Isolation Forest model, estimates the likely cause of detected incidents, and presents the results through an interactive Streamlit dashboard.

The project focuses on telecommunications monitoring, network troubleshooting, anomaly detection, and data analysis.

---

## Project Overview

Mobile network engineers continuously monitor key performance indicators (KPIs) to understand the condition of network cells and identify possible service degradation.

This project simulates that process using five virtual 5G cells and several common telecom KPIs.

The monitored KPIs include:

- Active UEs
- Latency
- Throughput
- Packet loss
- RSRP
- RSRQ
- SINR
- PRB utilization

The simulated network supports four operating conditions:

- Normal operation
- Congestion
- Radio interference
- Backhaul degradation

---

## Project Flow

The system follows this pipeline:

```text
5G KPI Simulator
        |
        v
Network Dataset
        |
        v
Anomaly Detection
        |
        v
Normal / Anomaly
        |
        v
Root-Cause Analysis
        |
        v
Streamlit Dashboard
```

The simulator first generates network measurements. The anomaly detection model then decides whether each measurement appears normal or unusual.

Detected anomalies are passed to the root-cause analysis stage, which examines the telecom KPIs and estimates the most likely network problem.

The final results are displayed through the dashboard.

---

## Simulated Network

The simulator represents five virtual 5G cells:

```text
BUD-001
BUD-002
BUD-003
BUD-004
BUD-005
```

Each measurement contains the following information:

```text
timestamp
cell_id
scenario
active_ues
latency_ms
throughput_mbps
packet_loss_pct
rsrp_dbm
rsrq_db
sinr_db
prb_utilization_pct
```

The current generated dataset contains:

```text
2,000 network measurements
5 simulated cells
```

Most measurements represent normal network operation, while the remaining measurements represent different network incidents.

---

## Network Scenarios

### Normal Operation

Normal measurements represent a healthy network cell.

Typical characteristics include:

- moderate number of active users
- low latency
- high throughput
- low packet loss
- acceptable radio quality
- moderate PRB utilization

### Congestion

Congestion represents a cell operating under heavy traffic load.

Typical indicators include:

- high number of active users
- very high PRB utilization
- increased latency
- reduced throughput
- increased packet loss

### Radio Interference

Radio interference primarily affects radio signal quality.

Typical indicators include:

- poor SINR
- poor RSRQ
- increased packet loss
- reduced throughput
- PRB utilization that may remain within a normal range

### Backhaul Degradation

Backhaul degradation represents problems outside the radio interface.

In this case, radio conditions may still appear healthy while transport performance becomes worse.

Typical indicators include:

- increased latency
- reduced throughput
- increased packet loss
- normal SINR
- normal RSRQ
- normal or moderate PRB utilization

---

## Anomaly Detection

The project uses an **Isolation Forest** model from scikit-learn to detect unusual network measurements.

The detector is trained only using measurements representing normal network operation.

The following features are used by the model:

```text
active_ues
latency_ms
throughput_mbps
packet_loss_pct
rsrp_dbm
rsrq_db
sinr_db
prb_utilization_pct
```

The `scenario` column is not used as a model input.

It is kept separately so that predictions can later be compared against the simulated network condition.

---

## Training and Evaluation

Normal measurements are divided into training and testing data.

```text
70% of normal measurements -> training
30% of normal measurements -> testing
```

All simulated abnormal measurements are included in the evaluation set.

This prevents the detector from being evaluated only on the same normal measurements it learned from.

---

## Anomaly Detection Results

The current evaluation produced the following results:

| Metric | Result |
|---|---:|
| Accuracy | 93.01% |
| Anomaly Precision | 0.99 |
| Anomaly Recall | 0.89 |
| Anomaly F1 Score | 0.94 |

Confusion matrix:

```text
                  Predicted
                Normal   Anomaly

Actual Normal      415        7
Actual Anomaly      64      530
```

The simulated dataset contains:

```text
594 abnormal measurements
530 detected abnormal measurements
```

These results are based entirely on simulated data and should not be interpreted as expected performance on a commercial 5G network.

---

## Root-Cause Analysis

After an anomaly is detected, the project analyzes its KPI values to estimate the most likely cause.

The supported diagnostic outcomes are:

```text
congestion
interference
backhaul_degradation
unknown
```

The diagnosis is based on telecom-specific indicators.

For example, an interference event may contain:

```text
SINR:        -0.8 dB
RSRQ:       -13.5 dB
Packet loss:  5.2%
Throughput:  74.6 Mbps
```

The system can then generate diagnostic evidence such as:

```text
Detected cause: interference

Evidence:
poor SINR
poor RSRQ
elevated packet loss
reduced throughput
radio resources are not saturated
```

---

## Unknown Anomalies

The system does not force every anomaly into one of the known fault categories.

If an unusual measurement is detected but the available KPI evidence does not strongly match congestion, interference, or backhaul degradation, the root-cause result becomes:

```text
unknown
```

In the current dataset:

```text
557 anomaly alerts
530 correctly identified simulated incidents
27 unknown anomaly alerts
```

This makes the diagnostic stage more conservative instead of assigning a cause without enough evidence.

---

## Dashboard

The project includes an interactive Streamlit dashboard for exploring network behavior and investigating detected incidents.

The dashboard provides:

- total measurement count
- detected anomaly count
- unknown anomaly count
- overall anomaly rate
- average latency
- network health status
- normal vs anomalous measurement distribution
- detected root-cause distribution
- KPI time-series analysis
- cell filtering
- cell risk ranking
- cell performance statistics
- incident explorer
- incident investigation
- diagnostic evidence
- raw network telemetry

---

## Dashboard Preview

### Network Overview

The main dashboard gives a quick overview of the simulated network and its current health indicators.

![5G Network Intelligence Dashboard Overview](screenshots/dashboard-overview.png)

A second overview captures the full health charts and root-cause distribution.

![5G Network Health Overview](screenshots/dashboard-overview2.png)

### KPI Trends

Individual cells and KPIs can be inspected over time to compare normal and anomalous measurements.

![5G Network KPI Trends](screenshots/kpi-trends.png)

### Cell Risk Ranking

The dashboard calculates the anomaly rate for each simulated cell and ranks the cells by risk level.

![5G Cell Risk Ranking](screenshots/cell-risk-ranking.png)

### Incident Explorer

Detected incidents can be explored together with the KPI measurements associated with each event.

![5G Incident Explorer](screenshots/incident-explorer.png)

### Incident Investigation

A selected incident can be examined in more detail, including its estimated root cause, diagnostic score, KPI values, and supporting evidence.

![5G Incident Investigation](screenshots/incident-investigation.png)

---

## Cell Risk Ranking

Each cell is ranked using its detected anomaly rate.

An example from the current dataset:

| Cell | Risk Level | Anomaly Rate |
|---|---|---:|
| BUD-004 | HIGH | 32.40% |
| BUD-002 | HIGH | 30.08% |
| BUD-001 | HIGH | 27.08% |
| BUD-003 | HIGH | 25.07% |
| BUD-005 | MEDIUM | 24.07% |

This provides a simple way to identify which cells may require investigation first.

---

## Project Structure

```text
5g-network-intelligence/
│
├── data/
│   └── 5g_network_data.csv
│
├── models/
│   └── anomaly_detector.joblib
│
├── results/
│   ├── anomaly_predictions.csv
│   └── root_cause_analysis.csv
│
├── screenshots/
│   ├── dashboard-overview.png
│   ├── dashboard-overview2.png
│   ├── kpi-trends.png
│   ├── cell-risk-ranking.png
│   ├── incident-explorer.png
│   └── incident-investigation.png
│
├── src/
│   ├── simulator.py
│   ├── anomaly_detector.py
│   ├── root_cause.py
│   └── dashboard.py
│
├── tests/
│
├── .gitignore
├── README.md
└── requirements.txt
```

---

## Technologies

The project uses:

- Python
- Pandas
- scikit-learn
- Isolation Forest
- Streamlit
- Plotly
- Git
- GitHub
- Visual Studio Code

---

## Running the Project

### 1. Create a virtual environment

```bash
python3 -m venv .venv
```

### 2. Activate the environment

On macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install the dependencies

```bash
pip install -r requirements.txt
```

### 4. Generate the simulated network data

```bash
python src/simulator.py
```

This generates:

```text
data/5g_network_data.csv
```

### 5. Run anomaly detection

```bash
python src/anomaly_detector.py
```

This trains the Isolation Forest model and generates anomaly predictions.

### 6. Run root-cause analysis

```bash
python src/root_cause.py
```

This generates:

```text
results/root_cause_analysis.csv
```

### 7. Start the dashboard

```bash
streamlit run src/dashboard.py
```

Then open:

```text
http://localhost:8501
```

---

## Limitations

This project uses simulated network measurements rather than data collected from a real mobile network.

Real telecommunications networks can contain considerably more complex behavior, including:

- overlapping network faults
- handover failures
- cell outages
- hardware failures
- mobility effects
- changing traffic patterns
- transport network failures
- different radio environments

The current implementation focuses on a small set of simplified fault scenarios to demonstrate the monitoring and troubleshooting pipeline.

---

## Future Improvements

Possible extensions include:

- real-time KPI streaming
- additional 5G fault scenarios
- handover failure detection
- cell outage detection
- Prometheus monitoring
- Grafana visualization
- Open5GS integration
- UERANSIM integration
- REST API
- Docker deployment
- cloud deployment
- more advanced time-series anomaly detection

---

## Purpose

I built this project to develop practical experience with telecommunications monitoring and network troubleshooting.

The project combines concepts from:

- mobile networks
- 5G KPIs
- network monitoring
- anomaly detection
- machine learning
- root-cause analysis
- data visualization

The main goal was to combine telecommunications concepts with practical programming and network analysis.