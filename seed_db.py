from app import app
from extensions import db
from models.problem import Problem
from models.user import User   # 👈 THIS IS THE KEY LINE
from datetime import datetime, timedelta

with app.app_context():
    # Recreate schema to pick up model changes (development convenience)
    db.drop_all()
    db.create_all()   # creates ALL tables (problem + user)

    from models.contest import Contest

    now = datetime.utcnow()

    # Load problems from data file and seed them
    from data.problems import problems as data_problems

    problem_objs = []
    for pd in data_problems:
        problem_objs.append(Problem(
            title=pd.get("title"),
            description=pd.get("description"),
            buggy_code=pd.get("buggy_code"),
            expected_output=pd.get("expected_output"),
            difficulty=pd.get("difficulty", "Easy"),
            tags=pd.get("tags", "")
        ))

    # Add a sample contest as well
    contest = Contest(
        title="Sample Contest",
        start_time=now - timedelta(hours=1),
        end_time=now + timedelta(hours=2)
    )

    db.session.add_all(problem_objs + [contest])
    db.session.commit()
    print(f"Database reseeded successfully with {len(problem_objs)} problems")
