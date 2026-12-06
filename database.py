import csv
import os
import re
import sqlite3

from flask import g
from werkzeug.security import generate_password_hash

# File locations. __file__ is the path of this file, so HERE is the project
# folder, wherever it's been copied to. os.path.join puts folder and file names
# together with the right separator for the computer ("/" or "\").
HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(HERE, "fridgefinder.db")
DIRECTORY_CSV = os.path.join(HERE, "data", "directory.csv")

# A default administrator username and password, which is used to
# add, delete, or edit the details of fridges
DEFAULT_ADMIN = ("administrator", "Password123")

# The code is SQL, and run only once by init_db()

# "CREATE TABLE IF NOT EXISTS" creates the table only if it hasn't been created already

# "id INTEGER PRIMARY KEY AUTOINCREMENT" means that every fridge gets a unique id
# number, and other tables and page addresses use it to refer to the row.

# In reviews, "fridge_id ... REFERENCES fridges(id)" says each review
# belongs to one fridge, and "ON DELETE CASCADE"
# means when that fridge is deleted, delete its reviews as well

SCHEMA = """
-- The main database of fridges
CREATE TABLE IF NOT EXISTS fridges (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    name              TEXT NOT NULL,
    address           TEXT NOT NULL,
    neighborhood      TEXT,
    city              TEXT NOT NULL,
    hours_json        TEXT,             -- weekly hours; see hours.py (NULL = not known)
    cost              TEXT NOT NULL,    -- free / pay_what_you_can / low_cost / unknown
    id_requirement    TEXT NOT NULL,    -- none / id_required / unknown
    immigration_check TEXT NOT NULL,    -- no / yes / unknown
    notes             TEXT,
    contact           TEXT,
    latitude          REAL,             -- map pin; NULL = not on the map
    longitude         REAL,             -- map pin; NULL = not on the map
    last_verified     TEXT              -- YYYY-MM-DD format
);

-- Suggestions for new fridges to be added, waiting for the admin to approve or deny.
-- Has the same data as fridges, but without last_verified, and with a new data point: when it was sent (created_at).
CREATE TABLE IF NOT EXISTS suggestions (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    name              TEXT NOT NULL,
    address           TEXT NOT NULL,
    neighborhood      TEXT,
    city              TEXT NOT NULL,
    hours_json        TEXT,
    cost              TEXT NOT NULL,
    id_requirement    TEXT NOT NULL,
    immigration_check TEXT NOT NULL,
    notes             TEXT,
    contact           TEXT,
    latitude          REAL,
    longitude         REAL,
    created_at        TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- The table of reviews, and is deleted if the fridge it references is deleted
CREATE TABLE IF NOT EXISTS reviews (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    fridge_id   INTEGER NOT NULL REFERENCES fridges(id) ON DELETE CASCADE,
    author_name TEXT,
    rating      INTEGER,                -- 1 to 5, or NULL for no rating
    body        TEXT NOT NULL,
    created_at  TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- The table of administrators that can edit the actual fridges
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL         -- never the password itself
);
"""


def connect():
    """Open the database (sqlite3 creates the file if it doesn't exist yet).

    By default each row comes back as a tuple, so you'd write row[1] and have
    to remember which column is number 1. Setting row_factory to sqlite3.Row
    lets us write row["name"] instead, like a dictionary."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # SQLite only enforces REFERENCES and ON DELETE CASCADE (see the reviews
    # table) when this setting is on, and it has to be turned on for every
    # new connection.
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db():
    """The database connection for the current request.

    A page might call get_db() several times. Instead of opening a new
    connection each time, we open one per request and reuse it. Flask's `g`
    object is a place to keep things for the length of one request: the first
    call stores the connection in g.db, and later calls in the same request
    find it there and return it."""
    if "db" not in g:
        g.db = connect()
    return g.db


def close_db(error=None):
    """Called by Flask at the end of every request (see app.py). g.pop takes
    the connection out of `g` (or gives None if this request never opened one)
    and closes it."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the tables. On the very first run (no fridges yet), load the
    directory spreadsheet and create the admin account.

    This runs when the app starts, before any request, so it opens its own
    connection with connect() instead of get_db() (there's no request yet for
    `g` to belong to), and closes it at the end."""
    conn = connect()
    conn.executescript(SCHEMA)   # executescript runs several SQL statements in a row

    # COUNT(*) gives the number of rows. Zero fridges means this is a brand-new
    # database, so fill it from the spreadsheet. Checking first means
    # restarting the app never loads the spreadsheet twice.
    if conn.execute("SELECT COUNT(*) FROM fridges").fetchone()[0] == 0:
        load_directory(conn)

    # Same idea for the admin account: create it only if there are no users.
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        # DEFAULT_ADMIN is a tuple of two strings; this "unpacks" it into two
        # variables at once. Only the password's hash is stored (see login()
        # in app.py for why).
        username, password = DEFAULT_ADMIN
        conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                     (username, generate_password_hash(password)))
    conn.commit()   # save everything above to the file
    conn.close()


def load_directory(conn):
    """Add every row of data/directory.csv as a fridge.

    The spreadsheet's "requirements" column is empty when a place asks for
    nothing. If it mentions ID, the place needs ID. Anything else (proof of
    residency, registration, ...) goes in the notes and ID is "not sure".
    Places with "fridge" in the name are community fridges, which are free.
    """
    # `with open(...) as f:` opens the file and closes it again automatically
    # when the indented block ends, even if something goes wrong inside it.
    # encoding="utf-8" reads accented letters correctly; newline="" is what the
    # csv module asks for.
    with open(DIRECTORY_CSV, encoding="utf-8", newline="") as f:
        # csv.DictReader uses the first line of the file (the column headings)
        # as keys, and gives back each following line as a dictionary, e.g.
        #   {"name": "Watertown Community Fridge", "address": "123 Main St.",
        #    "city": "Watertown", "requirements": "", "latitude": "42.36", ...}
        # The loop runs once per line, so once per place in the directory.
        # Note that every value arrives as text, even the numbers.
        for row in csv.DictReader(f):
            requirements = row["requirements"].strip()

            # Decide the ID rule from the requirements text:
            #   - empty text means the place asks for nothing
            #   - otherwise, look for the word "ID". re.search returns a match
            #     (which counts as True) or None (False). In the pattern
            #     r"\bID\b", \b means "edge of a word", so it finds "ID" on its
            #     own ("ID, proof of income") but not inside another word.
            #   - anything else (proof of residency, registration, ...) isn't
            #     an ID rule we can classify, so it's "not sure"; the
            #     requirement text itself goes into the notes below.
            if not requirements:
                id_requirement = "none"
            elif re.search(r"\bID\b", requirements):
                id_requirement = "id_required"
            else:
                id_requirement = "unknown"

            # Community fridges are free by definition, so anything with
            # "fridge" (or "freedge", as Newton spells it) in its name is
            # marked free. Lowercasing first makes the check ignore capitals.
            # `"fridge" in name` checks whether one string appears inside another.
            name = row["name"].lower()
            cost = "free" if "fridge" in name or "freedge" in name else "unknown"
            notes = f"Requirements: {requirements}" if requirements else None

            # Every value goes in through a ? placeholder, never pasted into
            # the SQL text. This is what prevents SQL injection. The values in
            # the tuple fill the ?s in order: the first value goes into the
            # first ?, which is the first column listed (name), and so on.
            # `x or None` stores NULL for blank cells, and float() turns the
            # coordinate text ("42.3601") into a number.
            conn.execute(
                "INSERT INTO fridges (name, address, neighborhood, city, cost, id_requirement,"
                " immigration_check, notes, contact, latitude, longitude)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (row["name"], row["address"], row["neighborhood"] or None, row["city"],
                 cost, id_requirement, "unknown", notes, row["contact"] or None,
                 float(row["latitude"]), float(row["longitude"])),
            )
