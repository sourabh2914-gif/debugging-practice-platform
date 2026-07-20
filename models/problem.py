from extensions import db

class Problem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    description = db.Column(db.Text)
    buggy_code = db.Column(db.Text)
    expected_output = db.Column(db.Text)
    difficulty = db.Column(db.String(10))
    tags = db.Column(db.String(200))  # Example: "array,loop,off-by-one"
