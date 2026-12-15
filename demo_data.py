import random
from datetime import date, timedelta
from database import connect

PROFILES = {
    "Weak": {"workout_days": (), "meal_days": (0, 3, 6), "weight_delta": 0.10,
             "foods": [("Pizza", 266, 11, 33, 10), ("Burger", 295, 17, 30, 13), ("Soda", 42, 0, 11, 0)]},
    "Moderate": {"workout_days": (0, 3), "meal_days": (0, 1, 2, 4, 5), "weight_delta": 0.02,
                 "foods": [("Oats", 150, 5, 27, 3), ("Chicken breast", 165, 31, 0, 4), ("Rice", 130, 2.7, 28, 0.3), ("Banana", 89, 1.1, 23, 0.3)]},
    "Beast": {"workout_days": (0, 1, 3, 4, 5), "meal_days": tuple(range(7)), "weight_delta": -0.05,
              "foods": [("Oats", 150, 5, 27, 3), ("Chicken breast", 165, 31, 0, 4), ("Rice", 130, 2.7, 28, 0.3), ("Greek yogurt", 90, 10, 4, 2), ("Broccoli", 34, 2.8, 7, 0.4)]},
}

def load_demo(level="Moderate"):
    """Load one week of clearly labeled demo records for the selected habit level."""
    random.seed(42)
    today = date.today()
    spec = PROFILES.get(level, PROFILES["Moderate"])
    with connect() as db:
        if db.execute("SELECT COUNT(*) FROM food_log WHERE is_demo=1").fetchone()[0] or db.execute("SELECT COUNT(*) FROM workout_log WHERE is_demo=1").fetchone()[0]:
            return False
        weight = 72.0
        for back in range(6, -1, -1):
            day = today - timedelta(days=back)
            weight += spec["weight_delta"]
            db.execute("INSERT OR REPLACE INTO weight_log(date,weight,is_demo) VALUES(?,?,1)", (day.isoformat(), weight))
            if back in spec["meal_days"]:
                for _ in range(3 if level == "Beast" else (2 if level == "Moderate" else 1)):
                    name, kcal, protein, carbs, fat = random.choice(spec["foods"])
                    grams = random.randint(100, 220)
                    scale = grams / 100
                    db.execute("INSERT INTO food_log(date,food,grams,calories,protein,carbs,fat,is_demo) VALUES(?,?,?,?,?,?,?,1)",
                               (day.isoformat(), name, grams, kcal*scale, protein*scale, carbs*scale, fat*scale))
            if back in spec["workout_days"]:
                minutes = 35 if level == "Moderate" else 60
                sets = 3 if level == "Moderate" else 5
                db.execute("INSERT INTO workout_log(date,exercise,sets,reps,minutes,calories_burned,is_demo) VALUES(?,?,?,?,?,?,1)",
                           (day.isoformat(), "Strength training", sets, 10, minutes, 5.0*72*(minutes/60)))
    return True

def clear_demo():
    """Remove demo records only, preserving all records entered by the user."""
    with connect() as db:
        for table in ("food_log", "workout_log", "weight_log", "measurements"):
            db.execute(f"DELETE FROM {table} WHERE is_demo=1")
