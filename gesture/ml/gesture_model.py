import joblib

model = joblib.load("ml/gesture_model.pkl")

def predict_gesture(landmarks):
    features = []
    for p in landmarks.landmark:
        features.extend([p.x, p.y, p.z])
    return int(model.predict([features])[0])
