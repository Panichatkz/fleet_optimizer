# fleet-optimizer
**Constrained Multi-Vehicle Routing & Simulated Annealing Metaheuristic Engine**

### Overview
`fleet-optimizer` solves the **Capacitated Vehicle Routing Problem (CVRP)** across multi-stop commercial logistics networks. Built with **FastAPI, Pandas, and Folium**, the engine optimizes route assignments under hard operational constraints (vehicle capacity, distance thresholds, and delivery windows) using a custom **Simulated Annealing** solver.

### Optimization & Alignment Relevance
* **Explicit Objective & Constraint Modeling:** Balances competing cost terms (total distance, fleet utilization, penalty weights for constraint violations)—directly illustrating how subtle objective misspecifications shift solver behavior.
* **Stochastic Search & Cooling Schedules:** Implements configurable temperature decay and neighborhood perturbation operators to escape local optima without violating hard feasibility bounds.
* **Interactive Geospatial Verification:** Generates Folium route visualizations alongside summary convergence metrics so human operators can inspect and validate solver outputs before deployment.

### Quickstart
```bash
git clone https://github.com
cd fleet-optimizer
pip install -r requirements.txt
uvicorn main:app --reload
```

# Commercial Fleet Routing & Optimization SaaS Engine (PoC)

An enterprise-grade capacity-constrained logistics engine built with **FastAPI**, **Pandas**, and **Folium** that solves multi-vehicle routing problems using **Simulated Annealing** metaheuristic optimization models.

## 🛠️ System Prerequisites

Ensure you have the following components installed locally:
- Python 3.11+
- MongoDB Core Engine (Running locally on default port `27017`)
- Docker Desktop or Docker-CE inside a WSL Ubuntu Subsystem

## 📁 System Core Directory Map

```text
fleet_optimizer_project/
├── app/
│   ├── core/
│   │   └── optimizer.py        # Simulated Annealing Core Engine Matrix
│   ├── database/
│   │   ├── mongo_db.py         # Persistent historical JSON document log outputs
│   │   └── mongo_analytics.py  # KPI extraction parsing tools
│   ├── schemas/
│   │   └── fleet.py            # Pydantic schema constraints validation 
│   ├── services/
│   │   └── visualizer.py       # Map builder with interactive scorecards
│   └── main.py                 # Core API Server Gateway Orchestrator
├── requirements.txt            # Python library management manifest
└── Dockerfile                  # Container virtualization deployment parameters
```

## 🚀 Step-by-Step Execution Sequence

### 1. Traditional System Launch
Activate your local virtual environment context space, install requirements, and boot your service instance:
```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. WSL Subsystem / Docker Container Compilation
To host inside an isolated sandboxed Linux container container layer environment:
```bash
docker build -t fleet-dispatch-engine:v4 .
docker run -d -p 8000:8000 --name logistics_app fleet-dispatch-engine:v4
```

## 📊 End-User Ingestion Workflow Template

Navigate directly to `http://127.0.0` via your host browser interface. Trigger the `/api/v1/optimize/upload-excel` route by uploading a structured `.xlsx` workbook containing three specific sheets:

### Tab 1: `Deliveries`

| Name | Address | Weight_KG | Window_Start | Window_End | Fallback_Lon | Fallback_Lat |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Central Base Hub | Moi Ave, Nairobi | 0 | 0 | 1440 | 36.8219 | -1.2921 |
| Drop-off Retailer A | Tom Mboya St | 45 | 480 | 720 | 36.8260 | -1.2845 |

### Tab 2: `Drivers`

| Driver_ID | Driver_Name |
| :--- | :--- |
| 101 | John Mwangi |
| 102 | Mary Otieno |

### Tab 3: `Trucks`

| Truck_ID | Registration_Number | Max_Capacity_KG |
| :--- | :--- | :--- |
| 501 | KCA 123A | 150.00 |
| 502 | KCB 456B | 150.00 |
