from flask import redirect, render_template, session
from functools import wraps

# Validate password
def validate_password(p):

    # Ensure that the password is at least 8 chars long
    if not len(p)>= 8:
        return False

    # Ensure that the password contains at least one uppercase letter    
    elif not any(char.isupper() for char in p):
        return False

    # Ensure that the password contains at least one lowercase letter
    elif not any(char.islower() for char in p):
        return False

    # Ensure that the password contains at least one number
    elif not any(char.isdigit() for char in p):
        return False

    return True

# Render apology message to user (adapted from CS50 Web Programming course)
def apology(message, code=400):
    """Render message as an apology to user."""

    def escape(s):
        """
        Escape special characters.

        https://github.com/jacebrowning/memegen#special-characters
        """
        for old, new in [
            ("-", "--"),
            (" ", "-"),
            ("_", "__"),
            ("?", "~q"),
            ("%", "~p"),
            ("#", "~h"),
            ("/", "~s"),
            ('"', "''"),
        ]:
            s = s.replace(old, new)
        return s

    return render_template("apology.html", top=code, bottom=escape(message)), code

# Decorator to require login for certain routes (adapted from CS50 Web Programming course)
def login_required(f):
    """
    Decorate routes to require login.

    https://flask.palletsprojects.com/en/latest/patterns/viewdecorators/
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function

# Validate required fields in data
def validate_fields(data, required_fields):
    for field in required_fields:
        value = data.get(field)
        if not value:
            return f"Missing {field}"
    return None

# Parse JSON or form data from request
def parse_data():
    """Parse JSON or form data from request"""
    from flask import request
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form
    return data

# Check if user can check in for a habit based on its frequency and last log date (logic adapted with help from ChatGPT)
def can_check_in(db, id, session):
    """ Check if user can check in for a habit based on its frequency and last log date"""

    from datetime import datetime, date, timedelta

    frequency = db.execute(
        "SELECT frequency FROM habits WHERE id = ? AND user_id = ?", 
        id, 
        session["user_id"]
    )[0]["frequency"]

    last_inserted_log = db.execute(
        "SELECT date FROM habit_logs WHERE habit_id = ? ORDER BY date DESC LIMIT 1",
        id
    )

    if last_inserted_log:

        last_inserted_log = datetime.strptime(last_inserted_log[0]["date"], "%Y-%m-%d").date()

        if frequency == 1 and last_inserted_log == date.today():
            return False, "Already completed today"
        elif frequency == 2 and last_inserted_log >= date.today() - timedelta(days=7):
            return False, "Already completed this week"
        elif frequency == 3 and last_inserted_log >= date.today() - timedelta(days=30):
            return False, "Already completed this month"
    return True, "Check-in allowed"

# Mapping numeric values to labels adapted with help from ChatGPT
def mapping():
    frequency_mapping = {
        1: "Daily",
        2: "Weekly",
        3: "Monthly"
    }

    category_mapping = {
        1: "Personal",
        2: "Deen(Islamic)",
        3: "Work",
        4: "Health"
    }
    return frequency_mapping, category_mapping


# Map category and frequency numbers to their corresponding labels
def map_labels(habits):
    frequency_mapping, category_mapping = mapping()
    for habit in habits:
        habit["frequency_label"] = frequency_mapping.get(habit["frequency"], "Unknown") # Unknown is default value if frequency number is not found in mapping
        habit["category_label"] = category_mapping.get(habit["category"], "Unknown")
    return habits

def clean_input(input):
    return input.strip().capitalize() 

def calculate_single_streak(streak_dates):

    from datetime import date, timedelta

    streak = 0
    current_date = date.today()
    today = date.today()
    yesterday = date.today() - timedelta(days=1)

    # Check edge case: If habit wasn't done today but was done yesterday, 
    # start checking from yesterday to keep the streak alive.
    if today.strftime("%Y-%m-%d") not in streak_dates and yesterday.strftime("%Y-%m-%d") in streak_dates:
        current_date = yesterday

    # Loop backwards day by day to count the continuous streak
    while True:
        # Check if the current date exists in the completed dates list
        if current_date.strftime("%Y-%m-%d") in streak_dates:
            streak +=1
            # Move back to the previous day for the next check
            current_date = current_date - timedelta(days=1)
        else:
            # The chain is broken, stop the loop
            break
    return streak

def get_max_streak(habits):
    max_streak_value = 0
    best_habit_title = ""
    
    for habit in habits:
        # Calculate the streak for the current habit using the single streak function
        current_habit_streak = calculate_single_streak(habit["dates"])

        # If the current habit's streak is higher than our maximum recorded streak, update it
        if current_habit_streak > max_streak_value:
            max_streak_value = current_habit_streak
            best_habit_title = habit["title"]

    # Return a dictionary containing the name and value of the highest streak for the dashboard
    return {"title": best_habit_title, "value": max_streak_value}
