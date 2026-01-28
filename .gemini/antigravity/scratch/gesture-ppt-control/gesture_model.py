import joblib
import numpy as np
import os

MODEL_FILE = os.path.join(os.path.dirname(__file__), "model.joblib")

class GestureModel:
    def __init__(self):
        self.model = None
        self.load_model()

    def load_model(self):
        try:
            self.model = joblib.load(MODEL_FILE)
            print(f"✅ AI Model loaded from {MODEL_FILE}")
        except FileNotFoundError:
            print("❌ Model file not found. Please train model first.")
        except Exception as e:
            print(f"❌ Error loading model: {e}")

    def extract_features(self, window_data):
        """
        Extracts features from window_data (N x 4 array).
        Columns: [EMG, AccelX, AccelY, AccelZ]
        """
        data = np.array(window_data)
        
        # 1. EMG Features (Column 0)
        emg = data[:, 0]
        mav = np.mean(np.abs(emg))
        centered = emg - np.mean(emg)
        zc = np.sum(np.diff(np.sign(centered)) != 0)
        wl = np.sum(np.abs(np.diff(emg)))
        var = np.var(emg)
        
        # 2. Accelerometer Features (Columns 1, 2, 3)
        ax = data[:, 1]
        ay = data[:, 2]
        az = data[:, 3]
        
        ax_mean, ax_var = np.mean(ax), np.var(ax)
        ay_mean, ay_var = np.mean(ay), np.var(ay)
        az_mean, az_var = np.mean(az), np.var(az)
        
        # Feature Vector
        return [mav, zc, wl, var, ax_mean, ax_var, ay_mean, ay_var, az_mean, az_var]

    def predict(self, raw_emg_buffer):
        if not self.model:
            return None, 0.0

        try:
            feats = self.extract_features(raw_emg_buffer)
            feats_reshaped = np.array(feats).reshape(1, -1)
            
            label = self.model.predict(feats_reshaped)[0]
            probs = self.model.predict_proba(feats_reshaped)[0]
            confidence = max(probs)
            
            return label, confidence
        except Exception as e:
            print(f"Prediction Error: {e}")
            return None, 0.0
