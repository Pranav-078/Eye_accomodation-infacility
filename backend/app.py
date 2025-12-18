import os
import json
import joblib
import numpy as np
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from compute_features import extract_features_from_image_or_video

# -----------------------------
# Paths
# -----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
MODEL_PATH = os.path.join(BASE_DIR, "model.joblib")

os.makedirs(UPLOAD_DIR, exist_ok=True)

# -----------------------------
# Flask app
# -----------------------------
app = Flask(__name__)
CORS(app)

# -----------------------------
# Load trained model
# -----------------------------
model = joblib.load(MODEL_PATH)
FEATURE_NAMES = model.feature_names_in_.tolist()

print("✅ Model loaded")
print("✅ Expected features:", FEATURE_NAMES)

# -----------------------------
# Health check
# -----------------------------
@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "Backend running"}), 200

# -----------------------------
# Upload & predict
# -----------------------------
@app.route("/upload", methods=["POST"])
def upload_and_predict():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    save_path = os.path.join(UPLOAD_DIR, file.filename)
    file.save(save_path)

    try:
        # Feature extraction
        features = extract_features_from_image_or_video(save_path)

        # Align feature order with training
        X = np.array([[features[f] for f in FEATURE_NAMES]])

        # Prediction
        proba = model.predict_proba(X)[0][1]
        label = "YES (Accommodative Infacility)" if proba >= 0.5 else "NO (Normal)"

        response = {
            "label": label,
            "probability": round(float(proba), 4),
            "features": features,
            "url": f"http://127.0.0.1:5000/uploads/{file.filename}"
        }

        # Save last response (optional)
        with open(os.path.join(BASE_DIR, "last_response.json"), "w") as f:
            json.dump(response, f, indent=2)

        return jsonify(response), 200

    except Exception as e:
        print("❌ Server error:", str(e))
        return jsonify({"error": str(e)}), 500

# -----------------------------
# Serve uploaded files
# -----------------------------
@app.route("/uploads/<path:filename>")
def serve_upload(filename):
    return send_from_directory(UPLOAD_DIR, filename)

# -----------------------------
# Run server
# -----------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
