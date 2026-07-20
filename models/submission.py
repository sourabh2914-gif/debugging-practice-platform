from extensions import db
from datetime import datetime

class Submission(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    problem_id = db.Column(db.Integer, db.ForeignKey("problem.id"), nullable=False)

    status = db.Column(db.String(10))  # passed / failed
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)

    # optional contest association
    contest_id = db.Column(db.Integer, db.ForeignKey("contest.id"), nullable=True)
    contest = db.relationship("Contest", backref="submissions")
