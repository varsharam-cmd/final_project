# some of the libraries below were identified through previous PSets; others were
# sourced with the help/suggestions of Claude

import functools   # used to build the @admin_required "decorator" further down
import os          # to read environment variables (settings from outside the code)
import re          # "regular expressions": patterns for finding words in text

from flask import (Flask, abort, flash, redirect, render_template, request,
                   session, url_for)

from werkzeug.security import check_password_hash, generate_password_hash

import hours                                       # our own file: hours.py
from database import close_db, get_db, init_db     # our own file: database.py

# for creating web application: __name__ tells Flask where this file is, so it
# can find the templates/ and static/ folders next to it.
app = Flask(__name__)

# stores sessions in cookies in the user's browser––Flask signs cookies with
# "keys" to protect against tampering, where anyone could go into DevTools and
# bypass admin gates by altering their cookie
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")

# want Flask to automatically close_db() at the end of requests
app.teardown_appcontext(close_db)

# create db tables and load fridge directory if this is the first time the app runs
init_db()

# create dictionary that maps values in db to text shown on site
# storing fixed codes instead of display text = easier to change later on without
# altering data

COSTS = {"free": "Free", "pay_what_you_can": "Pay what you can",
         "low_cost": "Low cost", "unknown": "Not sure"}
ID_RULES = {"none": "No ID needed", "id_required": "ID required", "unknown": "Not sure"}
IMMIGRATION = {"no": "No immigration status questions",
               "yes": "Asks about immigration status", "unknown": "Not sure"}

# banned words
BANNED_WORDS = {"fuck", "fucking", "shit", "bitch", "asshole", "bastard", "cunt", "dick", "slut", "whore"}


@app.context_processor
def template_helpers():
    """Including this was suggested by Claude. makes these names available in every
    template, so templates can write {{ COSTS[...] }} or {% if logged_in %} without each
    page function passing them in. Flask calls this automatically before showing any page.

    "logged_in" True when the visitor's session has a user_id in it,
    which only happens after a successful admin login (see login())."""
    return {"COSTS": COSTS, "ID_RULES": ID_RULES, "IMMIGRATION": IMMIGRATION,
            "DAYS": hours.DAYS, "DAY_NAMES": hours.DAY_NAMES,
            "logged_in": "user_id" in session}

# visitor page functions below

@app.route("/")
def home():
    """The home page: a search box, a city dropdown, and a count of places."""
    db = get_db()

    # SELECT DISTINCT returns each city only once so we have a consolidated list of
    # unique fridges. db.execute(...) gives back the matching rows one at a
    # time; the "list comprehension" below loops over them and keeps just the
    # city from each row. Essentially:
    #     cities = []
    #     for row in db.execute(...):
    #         cities.append(row["city"])
    # the code below was optimized/shortened by Claude
    cities = [row["city"] for row in db.execute("SELECT DISTINCT city FROM fridges ORDER BY city")]

    # COUNT(*) returns one row with one number in it. fetchone() gets that row,
    # and [0] takes its first (only) value.
    count = db.execute("SELECT COUNT(*) FROM fridges").fetchone()[0]

    # Fill in templates/index.html. Each name=value pair becomes a variable
    # the template can use, e.g. {{ count }}.
    return render_template("index.html", cities=cities, count=count)

@app.route("/fridges")
def fridge_list():
    """The list and map, with search and filters.

    The filters arrive in the address after a "?", for example
        /fridges?city=Cambridge&no_id=1
    request.args is like a dictionary holding those pairs:
        request.args.get("city")  -> "Cambridge"
        request.args.get("no_id") -> "1"
    .get(name, default) returns the default when the filter wasn't used.
    """
    # The following was debugged by Claude
    search = request.args.get("q", "").strip()     # .strip() removes spaces at both ends
    city = request.args.get("city", "")
    cost = request.args.get("cost", "")
    # A ticked checkbox sends "1"; an unticked one sends nothing at all.
    # Comparing with == "1" turns that into True or False.
    open_now = request.args.get("open_now") == "1"
    no_id = request.args.get("no_id") == "1"
    no_immigration = request.args.get("no_immigration") == "1"

    # designing fixed sql requests in response to user input
    sql = "SELECT * FROM fridges WHERE 1=1"
    params = []
    if search:
        # LIKE does pattern matching; "%bread%" will return any value containing "bread".
        # We check three columns, so we need the pattern three times, once for each ?.
        # [x] * 3 makes a list with x repeated three times: [x, x, x].
        sql += " AND (name LIKE ? OR address LIKE ? OR neighborhood LIKE ?)"
        params += [f"%{search}%"] * 3
    if city:
        sql += " AND city = ?"
        params.append(city)
    if cost:
        sql += " AND cost = ?"
        params.append(cost)
    if no_id:
        sql += " AND id_requirement = 'none'"        # fixed text, nothing from the visitor
    if no_immigration:
        sql += " AND immigration_check = 'no'"
    sql += " ORDER BY city, name"                    # sort by city, then by name within a city

    db = get_db()
    fridges = db.execute(sql, params).fetchall()
