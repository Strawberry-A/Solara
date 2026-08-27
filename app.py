import sqlite3

from cs50 import SQL
from datetime import date
from flask import Flask, flash, jsonify, redirect, render_template, request, session
from flask_session import Session 
from werkzeug.security import check_password_hash, generate_password_hash

from utils.helpers import apology, login_required, validate_password, validate_fields, parse_data, can_check_in, map_labels, mapping, clean_input, get_max_streak, calculate_single_streak

# Configure application (turn this file into a web application)
app = Flask(__name__)

# Configure session to use filesystem (instead of signed cookies) AKA turn cookies on for this web app
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure sqlite3 library to use SQLite database
db = SQL("sqlite:///planner.db")

# Provided by CS50 distribution code
# Disables caching of responses
@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


# Logic adapted with help from ChatGPT
@app.context_processor
def inject_user():
    """ Inject username into all templates """

    user = None
    gender = None

    if "user_id" in session:
        rows = db.execute(
            "SELECT username, gender FROM users WHERE id = ?",
            session["user_id"]
        )
        if rows:
            user = rows[0]["username"]
            gender = rows[0]["gender"]
        else:
            session.clear()

    return dict(username=user, gender=gender)

# Logic adapted with help from ChatGPT
def get_alerts(user_id):
    """ Return an alert message based on the due date """
    
    # Handle case where there is no user logged in to avoid errors when trying to query the database with a None user_id
    if not user_id:
        return [], 0
    alerts = []
    
    # Get task alerts
    tasks = db.execute(
        "SELECT title, due FROM tasks WHERE user_id = ? AND due <= date('now') AND completed = false",
        user_id
    )
    if not tasks: # Handle case where there are no tasks to avoid errors when iterating over an empty list
        pass

    for task in tasks:
        due_date = task["due"]
        due_date = date.fromisoformat(due_date)
        if due_date < date.today():
            alerts.append({ 
                "type": "Task",
                "text": f"Task '{task['title']}' is overdue!",
                "level": "danger",
                "link": "tasks"
                })
        elif due_date == date.today():
            alerts.append({
                "type": "Task",
                "text": f"Task '{task['title']}' is due today!",
                "level": "warning",
                "link": "tasks"
            })    

    # Get study tasks alerts
    assignments = db.execute(
        "SELECT title, due FROM assignments WHERE user_id = ? AND due <= date('now') AND status = 'Active'",
        user_id
    )
    if not assignments:
        pass

    for assignment in assignments:
        due_date = assignment["due"]
        due_date = date.fromisoformat(due_date)
        if due_date < date.today() :
            alerts.append({ 
                "type": "Study task",
                "text": f"Study task '{assignment['title']}' is overdue!",
                "level": "danger",
                "link": "student"
                })
        elif due_date == date.today():
            alerts.append({
                "type": "Study task",
                "text": f"Study task '{assignment["title"]}' is due today!",
                "level": "warning",
                "link": "student"
            })

    # Handle case where there are no alerts to avoid errors 
    # if len(alerts) == 0:
    #     return [], 0

    # Get alerts count
    alerts_count = len(alerts)
    return alerts, alerts_count

@app.context_processor
def inject_alerts():
    user_id = session.get("user_id")

    if not user_id:
        return dict(alerts=[], alerts_count=0)

    alerts, alerts_count = get_alerts(user_id)
    return dict(alerts=alerts, alerts_count=alerts_count)

        

@app.route("/")
def index():
    """ Render the index page """
    return render_template("index.html")


@app.route("/account_settings", methods=["GET", "POST"])
@login_required
def account_settings():
    """ Display account settings page """

    if request.method == "POST":

        if data.get("action") == "delete_account":

            """ Delete user's account """

            # Execute SQL query to delete user's account
            try: 
                db.execute(
                "DELETE FROM users WHERE id = ?", 
                session["user_id"]
            )
            except Exception:

                # Handle case where user has associated data in other tables
                db.execute(
                    "DELETE FROM tasks WHERE user_id = ?", 
                    session["user_id"]
                )

                habits_ID = db.execute(
                    "SELECT id FROM habits WHERE user_id = ?", 
                    session["user_id"]
                )
                habits_ID = [habit["id"] for habit in habits_ID] # Here I'm creating a list of habit IDs from the query result, which is a list of dictionaries. Each dictionary has an "id" key, and I'm extracting the value of that key for each habit and putting it into a new list called habits_ID.
                db.execute(
                    "DELETE FROM habit_logs WHERE habit_id IN (" + ",".join(["?"] * len(habits_ID)) + ")", # Here I'm constructing a SQL query to delete habit logs for all the habits that belong to the user. The "IN" clause allows me to specify multiple habit IDs, and I'm using a parameterized query to safely insert those IDs into the query. The ", ".join(["?"] * len(habits_ID)) part creates a string of question marks separated by commas, with the same number of question marks as there are habit IDs. This way, I can pass the list of habit IDs as parameters to the query, and it will delete all habit logs that have a habit_id matching any of those IDs.
                    *habits_ID
                )
                db.execute(
                    "DELETE FROM habits WHERE user_id = ?", 
                    session["user_id"]
                )
                db.execute(
                    "DELETE FROM assignments WHERE user_id = ?", 
                    session["user_id"]
                )
                db.execute(
                    "DELETE FROM studies WHERE user_id = ?", 
                    session["user_id"]
                )
                rows_deleted = db.execute(
                    "DELETE FROM users WHERE id = ?", 
                    session["user_id"]
                )
                if rows_deleted != 1:
                    return jsonify({"success": False, "message": "Failed to delete account"}), 400

            # Clear session and redirect to index page
            session.clear()
            flash("Goodbye!")
            return jsonify({"success": True}), 200

        # Parse JSON or form data
        data = parse_data()
        if not data:
            return jsonify({"message": "Missing or invalid data"}), 400

        # Validate inputs
        error = validate_fields(data, ["current_password", "new_password", "new_password_con"])
        if error:
            return jsonify({
                "success": False,
                "message": error
                }), 400

        # Ensure that the current password is correct
        current_password_hash = db.execute(
            "SELECT hash FROM users WHERE id = ?",
            session["user_id"]
        )[0]["hash"]

        if not check_password_hash(current_password_hash, data.get("current_password")):
            return jsonify({
                "success": False,
                "message": "Incorrect current password"
            }), 400

        # Ensure that the new password is valid
        if validate_password(data.get("new_password")) == False:
            return jsonify({
                "success": False,
                "message": "Invalid new password"
            }), 400

        # Ensure that the new passwords match
        if data.get("new_password") != data.get("new_password_con"):
            return jsonify({
                "success": False,
                "message": "New passwords don't match"
            }), 400

        # Generate a hash of the new password 
        new_hash = generate_password_hash(data.get("new_password"))

        # Execute SQL query to update user's password
        rows_updated = db.execute(
            "UPDATE users SET hash = ? WHERE id = ?",
            new_hash,
            session["user_id"]
        )
        if rows_updated != 1:
            return jsonify({"success": False, "message": "Failed to update password"}), 400

        # Return success response
        return jsonify({"success": True}), 200

    else:
        return render_template("account_settings.html")


@app.route("/add", methods=["POST"])
@login_required
def add_item():

    data = parse_data()
    if not data:
        return jsonify({"message": "Missing or invalid data"}), 400

    error = validate_fields(data, ["title", "type"])
    if error:
        return jsonify({"message": error}), 400

    if data.get("type") == "task":
        
        error = validate_fields(data, ["due_date"])
        if error:
            return jsonify({
                "success": False,
                "message": error
            }), 400

        try:
            db.execute(
                "INSERT INTO tasks (user_id, title, description, completed, due, notes) VALUES (?, ?, ?, false, ?, ?)", 
                session["user_id"], 
                clean_input(data.get("title")),
                clean_input(data.get("description")), 
                data.get("due_date"),
                clean_input(data.get("notes"))
            )
        except Exception:
            return jsonify({
                "success": False, 
                "message": "Failed to add task"
            }), 500

        return jsonify({
            "success": True,
            "data":{
                "id": db.execute("SELECT last_insert_rowid() AS id")[0]["id"], # I think this line is vulnerable to race conditions if multiple tasks are added at the same time. Consider using a more robust method to retrieve the ID of the newly inserted task, such as using a RETURNING clause in the SQL query if supported by the database. but for now, this should work fine since it's unlikely that a user will add multiple tasks at the exact same time.
                "title": clean_input(data.get("title")),
                "description": clean_input(data.get("description")),
                "completed": 0,
                "due": data.get("due_date"),
                "notes": clean_input(data.get("notes"))
            }
        }), 200

    elif data.get("type") == "assignment":
        
        error = validate_fields(data, ["due"])
        if error:
            return jsonify({
                "success": False,
                "message": error
                }), 400

        # Execute SQL query to insert a new assignment
        try:
            db.execute(
                "INSERT INTO assignments (user_id, subject, title, description, type, due, status, notes) VALUES (?, ?, ?, ?, ?, ?, 'Active', ?)", 
                session["user_id"],
                clean_input(data.get("subject")),
                clean_input(data.get("title")),
                clean_input(data.get("description")),
                data.get("assignment_type"),
                data.get("due"),
                clean_input(data.get("notes"))
            )
        except Exception:
            return jsonify({
                "success": False, 
                "message": "failed to add assignment"
            }), 500

        # Return success response with new assignment details
        return jsonify({
            "success": True,
            "data":{
                "id": db.execute("SELECT last_insert_rowid() AS id")[0]["id"],
                "title": clean_input(data.get("title")),
                "description": clean_input(data.get("description")),
                "subject": clean_input(data.get("subject")),
                "type": data.get("assignment_type"),
                "due": data.get("due"),
                "status": "active",
                "notes": clean_input(data.get("notes"))
            }
        }), 200
    elif data.get("type") == "habit":

        error = validate_fields(data, ["category", "frequency"])
        if error:
            return jsonify({
                "success": False,
                "message": error
                }), 400

        # Execute SQL query to insert a new habit
        try:
            db.execute(
                "INSERT INTO habits (user_id, title, description, frequency, category, notes) VALUES (?, ?, ?, ?, ?, ?)", 
                session["user_id"], 
                clean_input(data.get("title")),
                clean_input(data.get("description")),
                data.get("frequency"),
                data.get("category"),
                clean_input(data.get("notes"))
            )
        except Exception:
            return jsonify({
                "success": False, 
                "message": "Failed to add habit"
            }), 500

        frequency = data.get("frequency")
        category = data.get("category")

        # Map frequency and category numbers to their corresponding labels
        habit = [{"frequency": int(frequency), "category": int(category)}]
        map_labels(habit) 

        # Return success response with new habit details
        return jsonify({
            "success": True,
            "data":{
                "id": db.execute("SELECT last_insert_rowid() AS id")[0]["id"],
                "title": clean_input(data.get("title")),
                "description": clean_input(data.get("description")),
                "frequency_label": habit[0]["frequency_label"],
                "category_label": habit[0]["category_label"],
                "notes": clean_input(data.get("notes"))
            }
        }), 200
    else:
        return jsonify({"message": "Unknown data type"}), 400


@app.route("/complete", methods=["POST"])
@login_required
def complete():
    """ Mark a task or assignment as completed """

    # parse data
    data = parse_data()
    if not data:
        return jsonify({"message": "Missing or invalid data"}), 400

    # Ensure item ID and type were sent 
    error = validate_fields(data, ["id", "type"])
    if error:
        return jsonify({
            "success": False,
            "message": error
        }), 400

    if data.get("type") == "task":
        # Execute SQL query to update a task IF AND ONLY IF it belongs to the user
        rows_updated = db.execute(
            "UPDATE tasks SET completed = true WHERE id = ? AND user_id = ?", 
            data.get("id"), 
            session["user_id"]
        )
        if rows_updated != 1:
            return jsonify({"success": False, "message": "Failed to complete task"}), 400

    elif data.get("type") == "assignment":
        # Execute SQL query to update assignment status IF AND ONLY IF it belongs to the user
        rows_updated = db.execute(
            "UPDATE assignments SET status = 'Completed' WHERE id = ? AND user_id = ?", 
            data.get("id"), 
            session["user_id"]
        )
        if rows_updated != 1:
            return jsonify({"success": False, "message": "Failed to update assignment"}), 400

    elif data.get("type") == "habit":
        # Check if the habit can be checked in based on its frequency
        allowed, message = can_check_in(db, data.get("id"), session)
        if not allowed:
            return jsonify({"success": False, "message": message}), 400

        db.execute(
            "INSERT INTO habit_logs (habit_id, date, status) VALUES (?, date('now'), 'Done')", 
            data.get("id")
        )
    else:
        return jsonify({"success": False, "message": "Unknown data type"}), 400
    return jsonify({"success": True}), 200


@app.route("/dashboard")
@login_required
def dashboard():
    """ Display user's dashboard with upcoming tasks and habits due today """

    assignments = db.execute(
        "SELECT id, title FROM assignments WHERE user_id = ? AND due = date('now') AND status = 'Active'",
        session["user_id"]
    )
    tasks = db.execute(
        "SELECT id, title FROM tasks WHERE user_id = ? AND due = date('now') AND completed = false", 
        session["user_id"]
    )
    habits = db.execute(
        "SELECT habits.id, title, date FROM habits JOIN habit_logs ON habits.id = habit_logs.habit_id WHERE user_id = ?", 
        session["user_id"]
    )

    # Initialize an empty dictionary to group habits by their unique ID
    habits_dict = {}
    for habit in habits:

        current_habit = habit["id"]
        current_date = habit["date"]

        # Check if this habit hasn't been added to the dictionary yet
        if current_habit not in habits_dict:

            # Create a new grouped block for the habit and initialize the dates list
            habits_dict[current_habit] = {
                "id": habit["id"],
                "title": habit["title"],
                "dates": [current_date]
            }
        else:
            # If the habit already exists, just append the new date to its list
            habits_dict[current_habit]["dates"].append(current_date)

    # Convert the grouped dictionary values into a clean list of habit blocks
    habits_list = list(habits_dict.values())

    # Get best habit streak
    best_streak = get_max_streak(habits_list)

    pending_habits = []
    for habit in habits_list:
        allowed, message = can_check_in(db, habit["id"], session)
        if allowed:
            pending_habits.append((habit["title"], habit["id"]))

    # Get a motivational quote of the day
    quotes = [
        "Knowledge Is Not What Is Memorised Knowledge Is What Benefits.",
        "Stay Afraid But Do It Anyway.",
        "Be Not Afraid Of Growing Slowly; Be Afraid Only Of Standing Still.",
        "What Feels Heavy Today Will One Day Become Your Reason For Gratitude.",
        "Don't Wait For Perfection - Strive For Progress.",
        "It Is Often The Small Steps, Not The Giant Leaps, That Bring About The Most Lasting Change.",
        "Trust The Process, Even When It's Painful."
    ]
    today = date.today().toordinal()
    quote = quotes[today % len(quotes)]

    # Get count of upcoming tasks and assignments due in the next 3 days
    study_tasks = db.execute(
        "SELECT COUNT(*) FROM assignments WHERE user_id = ? AND status = 'Active' AND due BETWEEN date('now') AND date('now', '+3 day')",
        session["user_id"]
    )[0]["COUNT(*)"]

    tasks_count = db.execute(
        "SELECT COUNT(*) FROM tasks WHERE user_id = ? AND completed = false AND due BETWEEN date('now') AND date('now', '+3 day')",
        session["user_id"]
    )[0]["COUNT(*)"]
    upcoming = {
        "study_tasks": study_tasks,
        "tasks": tasks
    }

    # Get a daily reminder
    reminders = [
        "Indeed, With Hardship Comes Ease.",
        "And Allah Is The Best Of Planners.",
        "And He Is With You Wherever You Are.",
        "And He Is The Hearing, The Knowing.",
        "Nothing In This World Is Permanent.",
        "My Success Is Only By Allah.",
        "Success Begins The Moment You Rely On Allah.",
        "Work Hard, But Expect From Allah Alone.",
        "When You Surrender To Allah, Everything Falls Into Place.",
        "The Most Powerful Version Of You Is The One Closest To Allah.",
        "Small Acts Done Consistenly Are Beloved By Allah.",
        "Trust In Allah And Don't Give Up.",
        "The Heart That Says 'Alhamdulilah' Always Receives More.",
        "Gratitude Turns What You Have Into Enough.",
        "Do Good Even When No One Sees - Allah Does.",
        "Smile - It's Sunnah",
        "Nothing In Your Life Is Random, Everything is Written.",
        "Your Destiny Was Written With Love By The One Who Created You.",
        "And Whoever Relies Upon Allah - Then He Is Sufficient For Him.",
        "SubhanAllah Wabi Hamdihi, SubhanAllahil Adheem.",
        "La Hawla Wala Quwwata Illa Billah."
    ]
    today = date.today().toordinal()
    reminder = reminders[today % len(reminders)]

    return render_template(
        "dashboard.html",
        quote=quote, 
        tasks=tasks, 
        habits=pending_habits, 
        assignments=assignments, 
        upcoming=upcoming, 
        best_streak=best_streak,
        reminder=reminder
        )

    
@app.route("/delete", methods=["POST"])
@login_required
def delete_item():

    data = parse_data()
    if not data:
        return jsonify({"message": "Missing or invalid data"}), 400
    print("pass")

    error = validate_fields(data, ["id", "type"])
    if error:
        return jsonify({
            "success": False,
            "message": error
        }), 400
    print("pass")
    if data.get("type") == "task":
        # Execute SQL query to delete a task IF AND ONLY IF it belongs to the user
        rows_deleted = db.execute(
            "DELETE FROM tasks WHERE id = ? AND user_id = ?", 
            data.get("id"), 
            session["user_id"]
        )
        if rows_deleted != 1:
            return jsonify({"success": False, "message": "Failed to delete task"}), 400

    elif data.get("type") == "habit":
        # Execute SQL query to delete a habit IF AND ONLY IF it belongs to the user 
        try: 
            db.execute(
                "DELETE FROM habits WHERE id = ? AND user_id = ?", 
                data.get("id"), 
                session["user_id"]
            )
        # Handle case where habit has associated logs
        except Exception:
            deleted_habit_logs = db.execute(
                "DELETE FROM habit_logs WHERE habit_id = ? AND habit_id IN (SELECT id FROM habits WHERE user_id = ?)", 
                data.get("id"), 
                session["user_id"]
            )
            rows_deleted = db.execute(
                "DELETE FROM habits WHERE id = ? AND user_id = ?", 
                data.get("id"), 
                session["user_id"]
            )
            if rows_deleted != 1:
                return jsonify({"success": False, "message": "Failed to delete habit"}), 400

    elif data.get("type") == "assignment":
        # Execute SQL query to delete assignment IF AND ONLY IF it belongs to the user
        rows_deleted = db.execute(
            "DELETE FROM assignments WHERE id = ? AND user_id = ?", 
            data.get("id"), 
            session["user_id"]
        )
        if rows_deleted != 1:
            return jsonify({"success": False, "message": "Failed to delete assignment"}), 400

    elif data.get("type") == "reflection":
        rows_deleted = db.execute(
            "DELETE FROM reflections WHERE id = ? AND user_id = ?",
            data.get("id"),
            session["user_id"]
            )
    else:
        return jsonify({"success": False, "message": "Unknown data type"}), 400
    return jsonify({"success": True}), 200


@app.route("/edit", methods=["POST"])
@login_required
def edit_item():
    
    data = parse_data()
    if not data:
        return jsonify({"success": False, "message": "Missing or invalid data"}), 400

    error = validate_fields(data, ["id", "type", "title"])
    if error:
        return jsonify({"success": False, "message": error}), 400

    if data.get("type") == "task":
        # Ensure mandatory data were sent
        error = validate_fields(data, ["due"])
        if error:
            return jsonify({
                "success": False,
                "message": error
            }), 400

        # Execute SQL query to update the task If AND ONLY IF it belongs to this user
        rows_updated = db.execute(
            "UPDATE tasks SET title = ?, description = ?, due = ?, notes = ? WHERE id = ? AND user_id = ?", 
            clean_input(data.get("title")),
            clean_input(data.get("description")), 
            data.get("due"),
            clean_input(data.get("notes")), 
            data.get("id"), 
            session["user_id"]
        )
        if rows_updated != 1:
            return jsonify({"success": False, "message": "Failed to update task"}), 400
        return jsonify({
            "success": True,
            "data":{
                "id": data.get("id"),
                "title": clean_input(data.get("title")),
                "description": clean_input(data.get("description")),
                "due": data.get("due"),
                "notes": clean_input(data.get("notes"))
            }
        }), 200

    elif data.get("type") == "habit":
        error = validate_fields(data, ["frequency", "category"])
        if error:
            return jsonify({
                "success": False,
                "message": error
                }), 400
        rows_updated = db.execute(
            "UPDATE habits SET title = ?, description = ? frequency = ?, category = ?, notes = ? WHERE id = ? AND user_id = ?", 
            clean_input(data.get("title")),
            clean_input(data.get("description")), 
            data.get("frequency"),
            data.get("category"),
            clean_input(data.get("notes")),
            data.get("id"), 
            session["user_id"]
        )
        if rows_updated != 1:
            return jsonify({"success": False, "message": "Failed to update habit"}), 400
        return jsonify({
            "success": True,
            "data":{
                "id": db.execute("SELECT last_insert_rowid() AS id")[0]["id"],
                "title": clean_input(data.get("title")),
                "description": clean_input(data.get("description")),
                "frequency_label": habit[0]["frequency_label"],
                "category_label": habit[0]["category_label"],
                "notes": clean_input(data.get("notes"))
            }
        }), 200
    
    elif data.get("type") == "assignment":
        error = validate_fields(data, ["due", "assignment_type"])
        if error:
            return jsonify({
                "success": False,
                "message": error
            }), 400
        rows_updated = db.execute(
            "UPDATE assignments SET title = ?, description = ?, subject = ?, type = ?, due = ?, notes = ? WHERE id = ? AND user_id = ?", 
            clean_input(data.get("title")),
            clean_input(data.get("description")), 
            clean_input(data.get("subject")),
            data.get("assignment_type"),
            data.get("due"),
            clean_input(data.get("notes")),
            data.get("id"), 
            session["user_id"]
        )
        if rows_updated != 1:
            return jsonify({"success": False, "message": "Failed to update assignment"}), 400
        return jsonify({
            "success": True,
            "data":{
                "id": data.get("id"),
                "title": clean_input(data.get("title")),
                "description": clean_input(data.get("description")),
                "subject": clean_input(data.get("subject")),
                "type": data.get("assignment_type"),
                "due": data.get("due"),
                "notes": clean_input(data.get("notes"))
            }
        }), 200
    else:
        return jsonify({"success": False, "message": "Unknown data type"}), 400


# Logic adapted with help from ChatGPT
@app.route("/filter-data")
@login_required
def filter_data():
    filter = request.args.get("filter")
    type = request.args.get("type")

    rows = ""

    if type == "assignments":
        if filter == "completed":
            rows = db.execute(
                "SELECT * FROM assignments WHERE user_id = ? AND status = 'Completed' ORDER BY due",
                session["user_id"]
            )
        elif filter == "due":
            rows = db.execute(
                "SELECT * FROM assignments WHERE user_id = ? AND status = 'Active' AND due BETWEEN date('now') AND date('now', '+3 day') ORDER BY due",
                session["user_id"]
            )
        elif filter == "overdue":
            rows = db.execute(
                "SELECT * FROM assignments WHERE user_id = ? AND status = 'Active' AND due < date('now') ORDER BY due",
                session["user_id"]
            )
        elif filter == "all":
            rows = db.execute(
            "SELECT * FROM assignments WHERE user_id = ? ORDER BY due",
            session["user_id"]
            )

    elif type == "habits":
        if filter == "daily":
            rows = db.execute(
                "SELECT * FROM habits WHERE user_id = ? AND frequency = '1' ORDER BY created_at DESC",
                session["user_id"]
            )
        elif filter == "weekly":
            rows = db.execute(
                "SELECT * FROM habits WHERE user_id = ? AND frequency = '2' ORDER BY created_at DESC",
                session["user_id"]
            )
        elif filter == "monthly":
            rows = db.execute(
                "SELECT * FROM habits WHERE user_id = ? AND frequency = '3' ORDER BY created_at DESC",
                session["user_id"]
            )
        elif filter == "all":
            rows = db.execute(
                "SELECT * FROM habits WHERE user_id = ? ORDER BY created_at DESC",
                session["user_id"]
            )

        map_labels(rows)

        for habit in rows:
            can_check, message = can_check_in(db, habit["id"], session)
            habit["can_check_in"] = can_check

    elif type == "tasks":
        if filter == "all":
            rows = db.execute(
                "SELECT * FROM tasks WHERE user_id = ? ORDER BY due",
                session["user_id"]
            )
        elif filter == "completed":
            rows = db.execute(
                "SELECT * FROM tasks WHERE user_id = ? AND completed = true ORDER BY due",
                session["user_id"]
            )
        elif filter == "due":
            rows = db.execute(
                "SELECT * FROM tasks WHERE user_id = ? AND completed = false AND due BETWEEN date('now') AND date('now', '+3 day') ORDER BY due",
                session["user_id"]
            )
        elif filter == "overdue":
            rows = db.execute(
                "SELECT * FROM tasks WHERE user_id = ? AND completed = false AND due < date('now') ORDER BY due",
                session["user_id"]
            )
    return jsonify(rows)

# Get an item's data from the server to populate edit model
@app.route("/get-item/<string:type>/<int:id>")
@login_required
def get_item(type, id):

    if type == 'task':
        try: 
            rows = db.execute(
                "SELECT * FROM tasks WHERE user_id = ? AND id = ?",
                session["user_id"],
                id
            )[0]
        except IndexError:
            return jsonify({"message": "Unauthorized"}), 400
    elif type == 'habit':
        try: 
            rows = db.execute(
                "SELECT * FROM habits WHERE user_id = ? AND id = ?",
                session["user_id"],
                id
            )[0]
        except IndexError:
            return jsonify({"message": "Unauthorized"}), 400
    elif type == 'assignment':
        try:
            rows = db.execute(
                "SELECT * FROM assignments WHERE user_id = ? AND id = ?",
                session["user_id"],
                id
            )[0]
        except IndexError:
            return jsonify({"message": "Unauthorized"}), 400
    else:
        return jsonify({"message": "Missing or invalid type"}), 400
    return jsonify(rows)


@app.route("/habits", methods=["GET"])
@login_required 
def habits():
    """ Display user's habits """

    habits = db.execute(
        "SELECT * FROM habits WHERE user_id = ? ORDER BY created_at DESC", 
        session["user_id"]
    )

    for_streak = db.execute(
        "SELECT habit_id, date FROM habit_logs"
    )
    habits_dict = {}
    for habit in for_streak:
        current_habit = habit["habit_id"]
        current_date = habit["date"]
        if current_habit not in habits_dict:
            habits_dict[current_habit] = {
                "id": habit["habit_id"],
                "dates": [current_date]
            }
        else:
            habits_dict[current_habit]["dates"].append(current_date)

    habits_list = list(habits_dict.values())

    # Add 'can_check_in' and 'streak' fields to each habit
    for habit in habits:
        can_check, message = can_check_in(db, habit["id"], session)
        habit["can_check_in"] = can_check
    
    # Add streak field to each habit in habits_list
    for i in range(len(habits_list)):
        habits[i]["streak"] = calculate_single_streak(habits_list[i]["dates"])

    # Calculate pending and completed habits
    pending = []
    completed = []
    for habit in habits:
        allowed, message = can_check_in(db, habit["id"], session)
        if allowed == True:
            pending.append(habit)
        else:
            completed.append(habit)

    map_labels(habits)
    return render_template("habits.html", habits=habits, pending=len(pending), completed=len(completed))


# Login, logout, and register routes logic were adapted from CS50 Web Programming course
@app.route("/login", methods=["GET", "POST"])
def login():
    """ Log users in """

    # Forget any user_id
    session.clear()

    if request.method == "POST":

        # Ensure username and password were submitted
        username = request.form.get("username")
        if not username:
            return apology("Missing username")

        elif not request.form.get("password"):
            return apology("Missing password")

        # Query database for username
        rows = db.execute("SELECT * FROM users WHERE username = ?", username)

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("Invalid username and/or password")

        # Remember which user has logged in 
        session["user_id"] = rows[0]["id"]
        flash("Welcome back!")
        return redirect("/dashboard")

    else:
        return render_template("login.html")

@app.route("/logout", methods=["GET", "POST"])
def logout():
    """Log users out"""

    # Forget any user id
    session.clear()

    # Redirect the user to index page
    flash("See you later!")
    return redirect("/")


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    """ Display user's profile """
    print("Entered route")

    if request.method == "POST":
        print("recieved POST request")

        # Parse JSON or form data
        data = parse_data()
        if not data:
            return jsonify({"message": "Missing or invalid data"}), 400
        print("parsed data")

        # Ensure user is logged in and validate inputs
        error = validate_fields(data, ["username", "gender", "password"])
        if error:
            return jsonify({
                "success": False,
                "message": error
                }), 400
        print("received mandatory data")

        # Ensure that the password is equal to the current password
        current_password_hash = db.execute(
            "SELECT hash FROM users WHERE id = ?",
            session["user_id"]
        )[0]["hash"]
        if current_password_hash:
            print("password hash retrieved")

        if not check_password_hash(current_password_hash, data.get("password")):
            return jsonify({
                "success": False,
                "message": "Incorrect password"
            }), 400

        # Excute SQL query to update user's profile
        rows_updated = db.execute(
            "UPDATE users SET username = ?, gender = ? WHERE id = ?",
            data.get("username"),
            data.get("gender"),
            session["user_id"]
        )
        if rows_updated != 1:
            return jsonify({"success": False, "message": "Failed to update profile"}), 400

        flash("Profile updated succssfully")
        return jsonify({"success": True}), 200

    else:
        user_info = db.execute(
            "SELECT gender, member_since, hash FROM users WHERE id = ?",
            session["user_id"]
        )[0]
        password = user_info["hash"]
        return render_template("profile.html", gender=user_info["gender"], member_since=user_info["member_since"])


@app.route("/reflections", methods=["GET", "POST"])
@login_required
def reflections():
    """ Allow users to write and view reflections """

    if request.method == "POST":

        if not request.get_json("reflection"):
            return jsonify({"message": "Missing or invalid data"}), 400

        # Execute SQL query to insert a new reflection
        try:
            db.execute(
                "INSERT INTO reflections (user_id, content) VALUES (?, ?)", 
                session["user_id"], 
                clean_input(request.get_json("reflection"))
            )
        except Exception:
            return jsonify({
                "success": False, 
                "message": "Failed to add reflection"
            }), 500

        # Return success response with new reflection details
        return jsonify({
            "success": True,
            "data":{
                "content": clean_input(request.get_json("reflection"))
            }
        }), 200

    else:
        reflections = db.execute(
            "SELECT * FROM reflections WHERE user_id = ? ORDER BY date DESC",
            session["user_id"]
        )
        return render_template("reflections.html", reflections=reflections)


@app.route("/register", methods=["GET", "POST"])
def register():
    """ Allow users to register """

    if request.method == "POST":

        # Ensure username, password and confirmation were submitted
        if not request.form.get("username"):
            return apology("Missing username")

        if not request.form.get("password"):
            return apology("Missing password")

        if not request.form.get("confirmation"):
            return apology("Must confirm your password")

        # Ensure password is valid
        if validate_password(request.form.get("password")) == False:
            return apology("Invalid password")

        # Ensure that the passwords match
        if request.form.get("password") != request.form.get("confirmation"):
            return apology("Passwords don't match")

        # Generate a hash of the password 
        hash = generate_password_hash(request.form.get("password"))

        # Try to insert the user in users table
        try:
            db.execute(
                "INSERT INTO users (username, hash, gender) VALUES (?, ?, ?)", 
                request.form.get("username"), 
                hash, 
                request.form.get("gender")
            )

        # If unable, inform the user that the username is taken
        except ValueError:
            return apology("Username is already taken")

        # Redirect the user to login page
        flash("Welcome to my program, happy planning!")
        return redirect("/login")

    else:
        # Display registeration form
        return render_template("register.html")

# Logic adapted with help from ChatGPT
@app.route("/search-data")
@login_required
def search_data():
    type = request.args.get("type")
    query = request.args.get("query")
    query = query.lower()

    results = []

    if type == "assignments":
        results = db.execute(
            "SELECT * FROM assignments WHERE user_id = ? AND title LIKE ? ORDER BY created_at DESC",
            session["user_id"],
            f"%{query}%"
        )
    elif type == "tasks":
        results = db.execute(
            "SELECT * FROM tasks WHERE user_id = ? AND title LIKE ? ORDER BY created_at DESC",
            session["user_id"],
            f"%{query}%"
        )
    elif type == "habits":
        results = db.execute(
            "SELECT * FROM habits WHERE user_id = ? AND title LIKE ? ORDER BY created_at DESC",
            session["user_id"],
            f"%{query}%"
        )
        map_labels(results)
        for habit in results:
            can_check, message = can_check_in(db, habit["id"], session)
            habit["can_check_in"] = can_check
    elif type == "reflection":
        results = db.execute(
            "SELECT * FROM reflections WHERE user_id = ? AND content LIKE ?",
            session["user_id"],
            f"%{query}%"
        )
    else:
        return jsonify({"success": False, "message": "Invalid type"}), 400

    return jsonify(results)


@app.route("/student", methods=["GET"]) 
@login_required
def student():
    """ Display user's assignments and studies """

    # Fetch the user's assignments and studies from the database
    assignments = db.execute(
        "SELECT * FROM assignments WHERE user_id = ? ORDER BY created_at DESC", 
        session["user_id"]
    )
    # due_today = [assignment for assignment in assignments if assignment["status"] == "Active"]
    due_today = db.execute(
        "SELECT COUNT(*) FROM assignments WHERE user_id = ? AND due = date('now') AND status = 'Active'",
        session["user_id"]
    )[0]["COUNT(*)"]
    print(due_today)
    completed = db.execute(
        "SELECT COUNT(*) FROM assignments WHERE user_id = ? AND status = 'Completed' AND due = date('now')",
        session["user_id"]
    )[0]["COUNT(*)"]

    return render_template("student.html", assignments=assignments, completed=completed, due_today=due_today)


@app.route("/tasks", methods=["GET"])
@login_required
def tasks(): 
    """Display user's tasks"""

    due = db.execute(
        "SELECT COUNT(*) FROM tasks WHERE user_id = ? AND completed = false AND due BETWEEN date('now') AND date('now', '+3 day')",
        session["user_id"]
    )[0]["COUNT(*)"]

    completed = db.execute(
        "SELECT COUNT(*) FROM tasks WHERE user_id = ? AND completed = true AND due = date('now')",
        session["user_id"]
    )[0]["COUNT(*)"]
    # Fetch the user's tasks from the database
    tasks = db.execute("SELECT * FROM tasks WHERE user_id = ? ORDER BY created_at DESC", session["user_id"])
    return render_template("tasks.html", tasks=tasks, due=due, completed=completed)