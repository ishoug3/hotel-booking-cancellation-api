from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hotel = db.Column(db.String(50), nullable=False)
    lead_time = db.Column(db.Integer, nullable=False)
    stays_in_week_nights = db.Column(db.Integer, nullable=False)
    stays_in_weekend_nights = db.Column(db.Integer, nullable=False)
    previous_cancellations = db.Column(db.Integer, nullable=False)
    total_of_special_requests = db.Column(db.Integer, nullable=False)