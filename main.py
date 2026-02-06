from fastapi import FastAPI
import requests
import pandas as pd
import joblib

app = FastAPI()

# Load your trained ML model (saved earlier with joblib)
model = joblib.load("eye_model.pkl")

# ThingSpeak channel details
READ_URL = "https://api.thingspeak.com/channels/3234257/feeds.json?api_key=A20C25NUO16FW245&results=1"
WRITE_API_KEY = "YOUR_WRITE_API_KEY"  # replace with your ThingSpeak write key
WRITE_URL = "https://api.thingspeak.com/update"

@app.get("/predict")
def predict_latest():
    # Step 1: Fetch latest data
    response = requests.get(READ_URL)
    data = response.json()
    latest = data['feeds'][-1]

    # Step 2: Extract field2–field8
    fields = [float(latest[f'field{i}']) for i in range(2,9)]
    X_new = pd.DataFrame([fields], columns=[f'field{i}' for i in range(2,9)])

    # Step 3: Run prediction
    prediction = model.predict(X_new)[0]  # "Normal" or "Abnormal"

    # Step 4: Write prediction back to ThingSpeak (field9)
    update_params = {
        "api_key": WRITE_API_KEY,
        "field9": prediction
    }
    update_response = requests.get(WRITE_URL, params=update_params)

    return {
        "latest_values": fields,
        "prediction": prediction
        
    }