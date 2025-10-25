from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import numpy as np

app = Flask(__name__, static_folder="../frontend/dist", static_url_path="/")
CORS(app)

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.joblib")
model = None
try:
    from joblib import load
    model = load(MODEL_PATH)
    print("Loaded ML model.")
except Exception as e:
    print("Model not loaded, fallback will be used.", e)
    model = None

TRANSPORT_MAP = {"bike":0, "train":1, "bus":2, "car":3, "flight":4}
HOTEL_MAP = {"eco":0, "budget":1, "luxury":2}
ACTIVITY_MAP = {"nature":0, "culture":1, "adventure":2}

def fallback_score(distance, transport, hotel, activity, user_pref):
    base = 100 - (distance / 50)
    transport_factor = {"bike":20, "train":10, "bus":5, "car":-10, "flight":-30}.get(transport, 0)
    hotel_factor = {"eco":10, "budget":0, "luxury":-10}.get(hotel, 0)
    activity_factor = {"nature":5, "culture":0, "adventure":-5}.get(activity, 0)
    score = base + transport_factor + hotel_factor + activity_factor + (user_pref * 10)
    return max(0, min(100, score))

@app.route("/api/plan", methods=["POST"])
def plan():
    data = request.json or {}
    try:
        distance = float(data.get("distance", 0))
        transport = data.get("transport", "car")
        hotel = data.get("hotel", "budget")
        activity = data.get("activity", "culture")
        user_pref = float(data.get("user_pref", 0.5))
    except Exception as e:
        return jsonify({"error":"invalid input", "details":str(e)}), 400

    t_code = TRANSPORT_MAP.get(transport, 3)
    h_code = HOTEL_MAP.get(hotel, 1)
    a_code = ACTIVITY_MAP.get(activity, 1)
    X = np.array([[distance, t_code, h_code, a_code, user_pref]])

    if model is not None:
        eco_score = float(model.predict(X)[0])
    else:
        eco_score = fallback_score(distance, transport, hotel, activity, user_pref)

    EMISSION_FACTORS = {"bike":0.0, "train":0.041, "bus":0.1, "car":0.21, "flight":0.25}
    emission = distance * EMISSION_FACTORS.get(transport, 0.2)
    if hotel == "eco":
        emission *= 0.85
    elif hotel == "luxury":
        emission *= 1.15
    if activity == "nature":
        emission *= 0.95
    elif activity == "adventure":
        emission *= 1.1

    if eco_score >= 70:
        badge = "🌱 Green Traveler"
    elif eco_score >= 45:
        badge = "🌿 Eco Explorer"
    else:
        badge = "🚗 Regular Traveler"

    return jsonify({
        "eco_score": round(eco_score,2),
        "estimated_emission_kg": round(float(emission),2),
        "badge": badge,
        "recommendation": "Prefer train or bike + eco stays to improve score."
    })

@app.route("/", defaults={"path":""})
@app.route("/<path:path>")
def serve(path):
    if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    else:
        index = os.path.join(app.static_folder, "index.html")
        if os.path.exists(index):
            return send_from_directory(app.static_folder, "index.html")
        return jsonify({"status":"API running"})

if __name__ == "__main__":
    app.run(debug=True)