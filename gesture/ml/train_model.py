import pandas as pd
import joblib
from sklearn.neighbors import KNeighborsClassifier
import os

DATA_PATH = os.path.join("ml", "gesture_data.csv")
MODEL_PATH = os.path.join("ml", "gesture_model.pkl")

if not os.path.exists(DATA_PATH):
    raise FileNotFoundError("❌ gesture_data.csv not found. Run collect_data.py first.")

data = pd.read_csv(DATA_PATH, header=None)

X = data.iloc[:, :-1]
y = data.iloc[:, -1]

model = KNeighborsClassifier(n_neighbors=5)
model.fit(X, y)

joblib.dump(model, MODEL_PATH)
print("✅ Model trained & saved at", MODEL_PATH)
