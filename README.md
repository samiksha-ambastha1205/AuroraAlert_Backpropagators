Here’s a cleaner, more natural **README.md** with minimal emojis and a more human tone:

---

# AuroraAlert – Solar Flare Prediction System

AuroraAlert is a machine learning–based system for predicting solar flare activity using real-time solar data. It combines ensemble learning with an interactive dashboard to provide predictions, visualizations, and alerts for potential solar storms.

---

## Features

* Ensemble machine learning model (stacking-based)
* Real-time solar data visualization
* Risk classification (Low / Medium / High)
* Email alerts for elevated risk levels
* Interactive dashboard using Streamlit
* Live prediction and manual simulation modes

---

## Model Overview

* **Best Model:** Stacking Ensemble
* **F1 Score:** 0.8568
* **Balanced Accuracy:** 0.9048
* **PR AUC:** 0.8944
* **Number of Features:** 17

### Models Used

* Random Forest
* XGBoost
* Logistic Regression
* Voting Ensemble
* Bagging Ensemble
* Stacking Ensemble (best performing)

---

## Risk Classification

| Probability | Risk Level | Flare Class |
| ----------- | ---------- | ----------- |
| < 0.1       | Low        | A / B       |
| 0.1 – 0.3   | Medium     | C           |
| ≥ 0.3       | High       | M / X       |

---

## Project Structure

```
AuroraAlert/
│
├── ensemble_solar_flare_model/
│   ├── ensemble_model.joblib
│   ├── scaler.joblib
│   ├── feature_columns.csv
│   ├── model_info.txt
│   └── make_prediction.py
│
├── app.py
├── backend/
├── static/
├── mails.csv
├── pakka_final_label_imputed.csv
└── README.md
```

---

## Installation

### Clone the repository

```
git clone https://github.com/your-username/AuroraAlert.git
cd AuroraAlert
```

### Install dependencies

```
pip install -r requirements.txt
```

---

## Running the Project

### Start backend

```
python backend/app.py
```

### Run Streamlit app

```
streamlit run app.py
```

---

## How It Works

1. **Data Collection**
   Solar wind, X-ray flux, and magnetic field data are collected.

2. **Feature Engineering**
   Derived features include ratios, moving averages, and temporal changes.

3. **Model Prediction**
   The ensemble model outputs a probability score.

4. **Risk Classification**
   Probability thresholds determine the risk level and flare class.

5. **Alert System**
   Alerts are shown in the dashboard and sent via email when risk is elevated.

---

## Example Prediction

```
cd ensemble_solar_flare_model
python make_prediction.py example_input.csv
```

---

## API Endpoints

| Endpoint           | Description                |
| ------------------ | -------------------------- |
| `/api/solar-data`  | Fetch real-time solar data |
| `/api/predictions` | Get model predictions      |
| `/api/summary`     | Get risk summary           |

---

## Email Alerts

* Users can subscribe through the interface
* Alerts are triggered for medium and high risk predictions
* Uses SMTP (Gmail App Password)

---

## Frontend Highlights

* Fullscreen landing section
* Live updating graphs (Plotly)
* Auto-refresh support
* Risk visualization (charts and indicators)
* Manual input for simulation

---

## Tech Stack

* Machine Learning: scikit-learn, XGBoost
* Frontend: Streamlit
* Backend: FastAPI / Flask
* Visualization: Plotly
* Data Processing: Pandas, NumPy

---

## Future Improvements

* Cloud deployment (AWS/GCP)
* Mobile-friendly interface
* Time-series deep learning models (LSTM)
* Direct integration with NOAA/NASA APIs
* Push notification system

---

## Contributors

* Samiksha Ambastha
* Tanseer Ahmad

