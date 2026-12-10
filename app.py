from pathlib import Path
import joblib
import pandas as pd
from flask import Flask, jsonify, redirect, render_template, request, url_for
from models import Booking, db

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///bookings.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()

MODEL_PATH = Path(__file__).resolve().parent / "model.joblib"
model = joblib.load(MODEL_PATH)

VALID_HOTELS = ["City Hotel", "Resort Hotel"]
NUMERIC_FIELDS = [
    "lead_time",
    "stays_in_week_nights",
    "stays_in_weekend_nights",
    "previous_cancellations",
    "total_of_special_requests",
]


def validate_and_parse(data):
    if not isinstance(data, dict):
        return None, "Request body must be a JSON object."

    hotel = data.get("hotel")
    if hotel not in VALID_HOTELS:
        return None, "Please select a valid hotel type ('City Hotel' or 'Resort Hotel')."

    parsed = {"hotel": hotel}
    for field in NUMERIC_FIELDS:
        raw_val = data.get(field)
        if raw_val is None or raw_val == "" or isinstance(raw_val, bool):
            return None, f"Field '{field}' is required."
        try:
            num = int(raw_val)
            if isinstance(raw_val, float) and not raw_val.is_integer():
                return None, f"Field '{field}' must be a whole number."
            if isinstance(raw_val, str) and raw_val.strip() != str(num):
                return None, f"Field '{field}' must be a non-negative whole number."
        except (ValueError, TypeError):
            return None, f"Field '{field}' must be a valid whole number."

        if num < 0:
            return None, "Only non-negative whole numbers are allowed."

        parsed[field] = num

    return parsed, None


def predict_cancellation(parsed_data):
    input_df = pd.DataFrame([parsed_data])
    return int(model.predict(input_df)[0])


@app.route("/")
def home():
    success = request.args.get("success")
    prediction = request.args.get("prediction")
    return render_template("index.html", success=success, prediction=prediction)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/save", methods=["POST"])
def save():
    raw_form = {
        "hotel": request.form.get("hotel"),
        "lead_time": request.form.get("lead_time"),
        "stays_in_week_nights": request.form.get("stays_in_week_nights"),
        "stays_in_weekend_nights": request.form.get("stays_in_weekend_nights"),
        "previous_cancellations": request.form.get("previous_cancellations"),
        "total_of_special_requests": request.form.get("total_of_special_requests"),
    }

    parsed, err = validate_and_parse(raw_form)
    if err:
        return render_template("index.html", error=err), 400

    pred = predict_cancellation(parsed)

    booking = Booking(
        hotel=parsed["hotel"],
        lead_time=parsed["lead_time"],
        stays_in_week_nights=parsed["stays_in_week_nights"],
        stays_in_weekend_nights=parsed["stays_in_weekend_nights"],
        previous_cancellations=parsed["previous_cancellations"],
        total_of_special_requests=parsed["total_of_special_requests"],
    )

    db.session.add(booking)
    db.session.commit()

    label = "Expected to Be Canceled (1)" if pred == 1 else "Not Expected to Be Canceled (0)"
    return redirect(
        url_for("home", success="Booking saved successfully.", prediction=label)
    )


@app.route("/records")
def records():
    bookings = Booking.query.all()
    return render_template("records.html", bookings=bookings)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model_loaded": True}), 200


@app.route("/predict", methods=["POST"])
def predict_api():
    data = request.get_json(silent=True)
    parsed, err = validate_and_parse(data)
    if err:
        return jsonify({"error": err}), 400

    pred = predict_cancellation(parsed)
    return jsonify(
        {
            "is_canceled": pred,
            "prediction_label": "Expected to Be Canceled (1)"
            if pred == 1
            else "Not Expected to Be Canceled (0)",
            "inputs": parsed,
        }
    ), 200


if __name__ == "__main__":
    app.run(debug=True)