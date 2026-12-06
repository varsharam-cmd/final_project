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
