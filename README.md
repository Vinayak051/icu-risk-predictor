# 🏥 Real-Time ICU Clinical Risk & Decision Intelligence System

An event-driven backend architecture and machine learning pipeline designed to predict patient deterioration risk in real-time, converting raw vitals telemetry into explainable, actionable clinical decisions.

### 🎯 Mission & Human Impact

In high-stress critical care environments, continuous monitoring leads to severe **alarm fatigue and cognitive overload for hospital staff**. This system directly solves this crisis by filtering out noise and providing clear decision-intelligence. By automating telemetry ingestion and predicting risk early, it decreases staff burnout, optimizes ICU workflow efficiency, and ultimately **increases patient life expectancy**.

### 🚀 Live Production Environment
**https://icu-risk-predictor.onrender.com**

**Demo Credentials:**
* **Username:** `doctor`
* **Password:** `doctor123`

*(Note: Initial load may take 30–50 seconds as the free-tier cloud instances spin up).*
---

## ⚡ Distributed Architecture

To ensure intensive machine learning inference workloads never block user traffic or live UI rendering, the system is completely decoupled into an asynchronous, distributed pipeline.

```text
[Continuous Telemetry Engine] 
       │ (Simulates Vitals & Runs XGBoost Inference)
       ▼
[Redis Pub/Sub Message Broker]
       │ (High-Throughput Channels)
       ▼
[Daphne ASGI Web Server] <─── WebSocket ───> [Live React/HTML Dashboard]
       │
       ▼
[PostgreSQL Cloud DB] (Persistent Clinical Records)

```

* **Web Server (Daphne/Django):** Handles HTTP routing and maintains persistent, asynchronous **WebSocket** connections for real-time streaming data.
* **Message Broker (Redis):** Acts as the high-throughput pub/sub layer, instantly routing telemetry data from the background simulation worker to the correct active WebSocket channels.
* **Background Worker (Simulation & ML Engine):** A concurrent standalone process running on the server that generates patient vitals, processes them through the XGBoost model, and broadcasts live risk scores.
* **Database (PostgreSQL):** Safely handles persistent data storage for historical logs, patient registration profiles, and staff authentication.

---

## 🧠 Machine Learning & Data Pipeline

### Model Performance

* **Core Classifier:** Tuned XGBoost (`XGBClassifier`)
* **ROC-AUC Score:** `~0.80`
* **Recall (High-Risk Class):** `~0.83`
* **Optimization Strategy:** **Strictly optimized for Recall via threshold tuning.** In a clinical setting, a false alarm is manageable, but a missing/unnoticed critical patient (false negative) is catastrophic.

### Data Engineering & Preprocessing

* **Dataset:** Public ICU patient data containing longitudinal clinical vitals, lab measurements, and clinical outcomes (death/discharge).
* **Missing Data Hygiene:** Implemented Median Imputation for missing vitals/labs combined with **Missing-Indicator Flags** to give the model structural awareness of missing data patterns.
* **Imbalance Handling:** Utilized XGBoost's internal `scale_pos_weight` parameter to account for minority high-risk patient events without synthetic overfitting.
* **Feature Engineering:** Generated dynamic **Trend Features** (e.g., Heart Rate trends, Mean Arterial Pressure (MAP) trends) along with clinical rule-based safety threshold flags (e.g., SpO2 < 90%).

### 🏥 The Decision & Explainability Layer

The system moves beyond static predictions to offer **Decision Intelligence**. Using **SHAP (SHapley Additive exPlanations)**, every risk score is broken down into real-time patient-level rationales (e.g., *Risk increased by dropping SpO2, protected by stable Temperature*).

The application maps these explanations to an automated routing layer that recommends clinical actions: **STAY, OBSERVE, or TRANSFER** (incorporating simulated resource availability like ICU bed and ventilator counts).

---

## 🛠️ Tech Stack

* **Backend Framework:** Django & Django Channels (ASGI Architecture)
* **Asynchronous Gateway Server:** Daphne
* **Message Broker:** Redis
* **Data Science Pipeline:** Python 3.12, XGBoost, Scikit-Learn, Pandas, SHAP
* **Database:** PostgreSQL
* **Deployment Infrastructure:** Render Cloud Platform

---

## 📁 Repository Structure

```text
clinical-risk/
├── core/                 # Django ASGI/WSGI project configuration
├── patients/             # Core application logic, WebSockets, and consumers
│   └── services/         # Live inference engine loading model.pkl
├── ml_pipeline/          # 🧠 Data Science Environment (Recruiter Review)
│   ├── model.py          # Feature engineering, preprocessing, and training script
│   └── clean_icu.csv     # Preprocessed dataset (ignored via .gitignore in prod)
├── requirements.txt      # Production dependencies
└── README.md             # Systems documentation

```

---

## ⚙️ Local Development Setup

Ensure you have Python 3.12+ and a local Redis server instance running.

**1. Clone the repository & set up environment**

```bash
git clone https://github.com/yourusername/clinical-risk.git
cd clinical-risk
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

```

**2. Configure Environment Variables**
Create a local `.env` file in the project root:

```text
SECRET_KEY=your_local_secret_key
DATABASE_URL=postgres://user:pass@localhost:5432/dbname
REDIS_URL=redis://127.0.0.1:6379

```

**3. Initialize Database & Superuser**

```bash
python manage.py migrate
python manage.py createsuperuser

```

**4. Run the Architecture Simultaneously**

*Terminal 1 (Web Gateway):*

```bash
python -m daphne -b 127.0.0.1 -p 8000 core.asgi:application

```

*Terminal 2 (Inference & Telemetry Worker):*

```bash
python manage.py simulate_vitals

```

Access the application dashboard locally at `http://127.0.0.1:8000`.

---

## ⚠️ Limitations & Future Iterations

* **Validation:** Currently trained on static public data; requires clinical validation on real-time historical hospital data streams.
* **Deep Learning Sequence Tracking:** Future transitions involve moving from XGBoost feature-snapshots to **Time-Series Deep Learning models (LSTM / Transformers)** to process trends over time more natively.

---

Drop this straight into your repository's root `README.md` and push it up. This will look exceptionally sharp to any engineering lead or recruiter checking out your GitHub profile!
