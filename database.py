import sqlite3
import os
from pathlib import Path
DB_PATH = Path(os.environ.get('FITPREDICT_DB_PATH', Path(__file__).with_name('fitness_tracker.db')))
def connect(): return sqlite3.connect(DB_PATH)
def initialize():
    with connect() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS profile (id INTEGER PRIMARY KEY CHECK(id=1), height REAL NOT NULL, weight REAL NOT NULL, age INTEGER NOT NULL, gender TEXT NOT NULL, activity_level TEXT NOT NULL, goal TEXT NOT NULL, target_weight REAL NOT NULL, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)''')
        db.execute('CREATE TABLE IF NOT EXISTS weight_log (date TEXT PRIMARY KEY, weight REAL NOT NULL, is_demo INTEGER NOT NULL DEFAULT 0)')
        db.execute('CREATE TABLE IF NOT EXISTS measurements (date TEXT PRIMARY KEY, waist REAL, chest REAL, arms REAL, is_demo INTEGER NOT NULL DEFAULT 0)')
        db.execute('''CREATE TABLE IF NOT EXISTS food_log (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT NOT NULL, food TEXT NOT NULL, grams REAL NOT NULL, calories REAL NOT NULL, protein REAL NOT NULL, carbs REAL NOT NULL, fat REAL NOT NULL, is_demo INTEGER NOT NULL DEFAULT 0)''')
        db.execute('''CREATE TABLE IF NOT EXISTS workout_log (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT NOT NULL, exercise TEXT NOT NULL, sets INTEGER NOT NULL, reps INTEGER NOT NULL, minutes REAL NOT NULL, calories_burned REAL NOT NULL, is_demo INTEGER NOT NULL DEFAULT 0)''')
def save_profile(v):
    with connect() as db: db.execute('''INSERT INTO profile(id,height,weight,age,gender,activity_level,goal,target_weight) VALUES(1,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET height=excluded.height,weight=excluded.weight,age=excluded.age,gender=excluded.gender,activity_level=excluded.activity_level,goal=excluded.goal,target_weight=excluded.target_weight,updated_at=CURRENT_TIMESTAMP''',v)
def get_profile():
    with connect() as db: return db.execute('SELECT height,weight,age,gender,activity_level,goal,target_weight FROM profile WHERE id=1').fetchone()
def record_weight(day,weight):
    with connect() as db: db.execute('INSERT INTO weight_log(date,weight) VALUES(?,?) ON CONFLICT(date) DO UPDATE SET weight=excluded.weight,is_demo=0',(day,weight))
