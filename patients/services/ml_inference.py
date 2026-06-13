import os
import joblib
import pandas as pd
from django.conf import settings

class RiskModelService:
    def __init__(self):
        # Construct absolute paths so Django never loses the files
        model_path = os.path.join(settings.BASE_DIR, 'patients', 'services', 'model.pkl')
        features_path = os.path.join(settings.BASE_DIR, 'patients', 'services', 'features.pkl')
        
        # Safely load the model into memory
        if os.path.exists(model_path) and os.path.exists(features_path):
            self.model = joblib.load(model_path)
            self.feature_columns = joblib.load(features_path)
        else:
            self.model = None
            self.feature_columns = []

    def evaluate_patient(self, patient, vitals_dict):
        """
        Takes Django Patient model and live vitals, pads missing lab features,
        and returns the XGBoost prediction.
        """
        if not self.model:
            return {"risk_category": "UNKNOWN", "risk_score": 0.0}

        # Convert Django text choices to numeric for the model
        gender_val = 1 if patient.gender == 'M' else 0

        # Build the exact 33-feature dictionary the model expects
        input_data = {
            "age": patient.age,
            "gender": gender_val,
            "height": 170,          # Padded
            "weight_first": 70,     # Padded
            "ccu": 0, "csru": 0, "sicu": 1,
            "hr_last": vitals_dict.get('heart_rate', 90),
            "map_last": vitals_dict.get('map', 70),
            "temp_last": vitals_dict.get('temp', 37.0),
            "sao2_lowest": vitals_dict.get('spo2', 95),
            "creatinine_last": 1.0, # Padded healthy baseline
            "lactate_last": 1.5,    # Padded healthy baseline
            "wbc_last": 10000,
            "platelets_last": 200,
            "ph_last": 7.4,
            "mechventduration": 0,
            "mechventlast8hour": 0,
            "urineoutputsum": 800,
            "height_missing": 1,    # Flag missing data so the model knows
            "weight_first_missing": 1,
            "sao2_lowest_missing": 0,
            "lactate_last_missing": 1,
            "hr_trend": vitals_dict.get('heart_rate', 90) - 80,
            "map_trend": vitals_dict.get('map', 70) - 80,
            "temp_trend": vitals_dict.get('temp', 37.0) - 37,
            "creatinine_change": 0,
            "lactate_change": 0,
            "high_hr": int(vitals_dict.get('heart_rate', 90) > 100),
            "low_spo2": int(vitals_dict.get('spo2', 95) < 92),
            "high_creatinine": 0,
            "low_ph": 0,
        }

        # Calculate clinical rule score
        input_data["rule_risk_score"] = sum([
            input_data["high_hr"],
            input_data["low_spo2"],
            input_data["high_creatinine"],
            input_data["low_ph"]
        ])

        # Convert to Pandas DataFrame for inference
        df = pd.DataFrame([input_data])
        
        # Ensure column order matches training exactly
        for col in self.feature_columns:
            if col not in df.columns:
                df[col] = 0
        X = df[self.feature_columns]

        # Execute Prediction
        prob = self.model.predict_proba(X)[:, 1][0]
        
        risk = "LOW"
        if prob >= 0.75:
            risk = "HIGH"
        elif prob >= 0.40:
            risk = "MEDIUM"

        return {
            "risk_score": round(prob, 3),
            "risk_category": risk,
            "raw_inputs": input_data # Pass this along for hospital routing
        }

# We initialize this class once at the bottom of the file (Singleton pattern)
# This prevents the model from reloading on every single data tick.
risk_service = RiskModelService()