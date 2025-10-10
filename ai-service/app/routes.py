from flask import Blueprint, jsonify, request
import os
import joblib
import numpy as np

bp = Blueprint("api", __name__)

MODEL_PATH = os.environ.get("MODEL_PATH", "/workspace/ai-service/models/model.joblib")
MODEL_VERSION = os.environ.get("MODEL_VERSION", "v1")

_model = None


def load_model():
    global _model
    if _model is None:
        if os.path.exists(MODEL_PATH):
            _model = joblib.load(MODEL_PATH)
        else:
            _model = None
    return _model


@bp.route("/health", methods=["GET"]) 
def health():
    model_loaded = os.path.exists(MODEL_PATH)
    return jsonify({"status": "ok", "model_loaded": model_loaded, "model_version": MODEL_VERSION})


@bp.route("/predict-risk", methods=["POST"]) 
def predict_risk():
    payload = request.get_json(silent=True) or {}
    student_id = payload.get("student_id")
    features = payload.get("features") or {}

    expected = [
        "attendance_rate",
        "avg_grade",
        "late_assignments",
        "course_load",
        "extracurricular_hours",
    ]
    if not all(k in features for k in expected):
        return jsonify({"error": f"Missing features. Expected keys: {expected}"}), 400

    model = load_model()
    if model is None:
        # Simple heuristic baseline when no model exists
        avg_grade = float(features["avg_grade"]) or 0.0
        attendance = float(features["attendance_rate"]) or 0.0
        late = float(features["late_assignments"]) or 0.0
        # Risk heuristic: lower grade/attendance and higher late work → higher risk
        heuristic = 1.0 - 0.5 * (avg_grade / 100.0) - 0.4 * attendance + 0.1 * min(late / 10.0, 1.0)
        risk_score = max(0.0, min(1.0, heuristic))
    else:
        x = np.array([[
            float(features["attendance_rate"]),
            float(features["avg_grade"]),
            float(features["late_assignments"]),
            float(features["course_load"]),
            float(features["extracurricular_hours"]),
        ]])
        # model is assumed to output probability for positive class via predict_proba
        if hasattr(model, "predict_proba"):
            risk_score = float(model.predict_proba(x)[0][1])
        else:
            pred = model.predict(x)[0]
            risk_score = float(pred) if isinstance(pred, (int, float)) else float(pred)

    risk_label = "high" if risk_score >= 0.66 else ("medium" if risk_score >= 0.33 else "low")
    return jsonify({
        "student_id": student_id,
        "risk_score": round(risk_score, 4),
        "risk_label": risk_label,
        "explanations": {"top_features": ["avg_grade", "attendance_rate"]},
        "model_version": MODEL_VERSION,
    })


@bp.route("/recommend-resources", methods=["POST"]) 
def recommend_resources():
    payload = request.get_json(silent=True) or {}
    course_id = payload.get("course_id", "")
    topics = payload.get("topics") or []
    limit = int(payload.get("limit", 5))

    base = [
        {"id": "R1", "title": "Algebra Basics", "url": "https://www.khanacademy.org/math/algebra"},
        {"id": "R2", "title": "Functions Intro", "url": "https://www.khanacademy.org/math/algebra2"},
        {"id": "R3", "title": "Study Skills", "url": "https://www.coursera.org/learn/learning-how-to-learn"},
        {"id": "R4", "title": "Time Management", "url": "https://www.mindtools.com/"},
        {"id": "R5", "title": "Exam Strategies", "url": "https://www.edx.org/"},
    ]
    # naive filter by keywords in topics
    filtered = [r for r in base if not topics or any(t.lower() in r["title"].lower() for t in topics)]
    return jsonify({"resources": filtered[:limit], "model_version": MODEL_VERSION})
