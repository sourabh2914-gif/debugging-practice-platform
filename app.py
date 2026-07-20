from flask import Flask, render_template, jsonify, request, redirect, flash, url_for
from flask_login import (
    LoginManager, login_user, logout_user,
    login_required, current_user
)

from extensions import db
from models.problem import Problem
from models.user import User
from models.submission import Submission
from models.contest import Contest
from services.executor import run_python_code
from sqlalchemy import func
from utils.validator import is_correct
from datetime import date, timedelta, datetime
from collections import Counter

app = Flask(__name__)
app.secret_key = "super-secret-key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///debugcode.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route("/")
def home():
    return render_template("index.html")


from sqlalchemy.exc import IntegrityError


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            username = (request.form.get("username") or "").strip()
            email = (request.form.get("email") or "").strip()
            password = request.form.get("password")

            # Basic validation: required fields
            if not username or not password:
                flash("Username and password are required.")
                return redirect(url_for('register'))

            # Prevent duplicate usernames/emails with friendly message
            if User.query.filter_by(username=username).first():
                flash("Username already exists. Please choose another.")
                return redirect(url_for('register'))
            if email and User.query.filter_by(email=email).first():
                flash("Email already registered. Try logging in.")
                return redirect(url_for('register'))

            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()

            flash("Account created — welcome!")
            login_user(user)
            return redirect(url_for('problems'))
        except IntegrityError:
            db.session.rollback()
            flash("An account with that information already exists.")
            return redirect(url_for('register'))
        except Exception as e:
            db.session.rollback()
            app.logger.exception("Unexpected error during registration")
            flash("Unexpected error. Please try again later.")
            return redirect(url_for('register'))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(
            username=request.form["username"]
        ).first()
        if user and user.check_password(request.form["password"]):
            login_user(user)
            return redirect("/problems")
        flash("Invalid credentials")
        return redirect(url_for('login'))
    return render_template("login.html")





@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect("/login")


def calculate_streak(submissions):
    days = {
        s.submitted_at.date()
        for s in submissions
        if s.status == "passed" and s.submitted_at is not None
    }

    streak = 0
    today = date.today()

    while today in days:
        streak += 1
        today -= timedelta(days=1)

    return streak


@app.route("/profile")
@login_required
def profile():
    submissions = Submission.query.filter_by(user_id=current_user.id).all()

    solved_ids = {
        s.problem_id for s in submissions if s.status == "passed"
    }

    solved_problems = Problem.query.filter(
        Problem.id.in_(solved_ids)
    ).all() if solved_ids else []

    total = len(submissions)
    passed_submissions = sum(1 for s in submissions if s.status == "passed")
    solved = len(solved_ids)

    accuracy = round((passed_submissions / total) * 100, 2) if total else 0

    streak = calculate_streak(submissions)

    return render_template(
        "profile.html",
        solved_problems=solved_problems,
        solved_count=solved,
        total_submissions=total,
        accuracy=accuracy,
        streak=streak
    )


@app.route("/problems")
@login_required
def problems():
    difficulty = request.args.get("difficulty")
    tag = request.args.get("tag")

    query = Problem.query

    if difficulty:
        query = query.filter_by(difficulty=difficulty)

    if tag:
        query = query.filter(Problem.tags.contains(tag))

    problems = query.all()

    solved = {
        s.problem_id
        for s in Submission.query.filter_by(
            user_id=current_user.id, status="passed"
        ).all()
    }

    # Compute tag counts for tag cloud (aggregate all problems' tags)
    tag_counter = Counter()
    for (tags,) in db.session.query(Problem.tags).all():
        if not tags:
            continue
        for t in tags.split(","):
            tt = t.strip()
            if tt:
                tag_counter[tt] += 1

    # Order tags in a predictable way: prefer this sequence, then append remaining alphabetically
    preferred_order = ["math", "string", "loop", "recursion", "arrays", "io", "types"]
    tag_counts_dict = dict(tag_counter)
    tag_counts = []
    for tg in preferred_order:
        if tg in tag_counts_dict:
            tag_counts.append((tg, tag_counts_dict.pop(tg)))
    # append remaining tags sorted alphabetically
    for tg in sorted(tag_counts_dict.keys()):
        tag_counts.append((tg, tag_counts_dict[tg]))

    return render_template(
        "problems.html",
        problems=problems,
        solved=solved,
        tag_counts=tag_counts,
        active_tag=tag,
    )


@app.route("/problem/<int:pid>")
@login_required
def problem(pid):
    problem = Problem.query.get(pid)
    return render_template("problem.html", problem=problem)


@app.route("/leaderboard")
@login_required
def leaderboard():
    data = (
        db.session.query(
            User.username,
            func.count(Submission.id).label("solved")
        )
        .join(Submission, Submission.user_id == User.id)
        .filter(Submission.status == "passed")
        .group_by(User.id)
        .order_by(func.count(Submission.id).desc())
        .all()
    )

    return render_template("leaderboard.html", data=data)


@app.route("/contests")
@login_required
def contests():
    now = datetime.utcnow()
    # Only show active contests (visible while running)
    active = Contest.query.filter(Contest.start_time <= now, Contest.end_time >= now).all()
    return render_template("contests.html", contests=active, now=now)


@app.route("/api/run", methods=["POST"])
@login_required
def run_code():
    code = request.json["code"]
    output, error = run_python_code(code)
    return jsonify({"output": output, "error": error})


@app.route("/api/submit", methods=["POST"])
@login_required
def submit_code():
    pid = request.json["problem_id"]
    code = request.json["code"]
    contest_id = request.json.get("contest_id")  # optional

    problem = Problem.query.get(pid)
    output, error = run_python_code(code)

    if error:
        status = "failed"
    else:
        status = "passed" if is_correct(output, problem.expected_output) else "failed"

    submission = Submission(
        user_id=current_user.id,
        problem_id=pid,
        status=status,
        contest_id=contest_id
    )

    db.session.add(submission)
    db.session.commit()

    return jsonify({
        "status": status,
        "output": output,
        "expected": problem.expected_output
    })


if __name__ == "__main__":
    app.run(debug=True)
