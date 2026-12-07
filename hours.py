""" This file defines opening hours by reading them from the original data.
We used AI to help us understand the JSON format (which is similar to a python dictionary)
which stores the hours as a single piece of tet. This is then converted back into a dictionary.
"""
import json #Load in JSON. Format for sharing data.
from datetime import datetime
from zoneinfo import ZoneInfo

# The days go in order from 0 to 6 (Monday through Sunday, 0 inclusive)
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
DAY_NAMES = {"mon": "Monday", "tue": "Tuesday", "wed": "Wednesday", "thu": "Thursday",
             "fri": "Friday", "sat": "Saturday", "sun": "Sunday"}

# Standardizing the timezone to Boston local.
BOSTON = ZoneInfo("America/New_York")


def from_form(form):
    # Used AI for assistance in formatting this section. This function reads the hour field
    # using JSON then uses the mode variable to define the hours.
    mode = form.get("hours_mode", "unknown")
    if mode == "always":
        return json.dumps({"always": True}), []
    if mode != "weekly":
        return None, []  # If hours are not known.

    # Using a for loop to build out the schedule. We have an empty dictionary and empty
    # list which the use fills with the appropriate information.
    schedule, errors = {}, []
    for day in DAYS:
        opens, closes = form.get(f"{day}_open", ""), form.get(f"{day}_close", "")
        if not opens and not closes:
            schedule[day] = None
        elif not opens or not closes:
            errors.append(f"{DAY_NAMES[day]}: enter both an opening and a closing time.")
        elif closes <= opens:
            # Requirements are that both fields are filled and times are entered as _ _ : _ _
            # For example, 8:35 must be 08:35.
            errors.append(f"{DAY_NAMES[day]}: the closing time must be after the opening time.")
        else:
            schedule[day] = [opens, closes]

    # Converts the schedule dictionary to JSON unless errors were found.
    return (None if errors else json.dumps(schedule)), errors


def load(hours_json):
    return json.loads(hours_json) if hours_json else None
#Read the JSON text and turn it back into a dictionary.


def is_open(hours_json):
    # Returns true, false, or none depending on if the location is opened, closed, or no hours founds.
    # It checks for none (no hours entered), then true (if its 24/7). Then it searches today's day
    # in the week in Boston's time and looks up the hours for today. If the current time is between the
    # opening and closing time it returns true.

    schedule = load(hours_json)
    if schedule is None:
        return None
    if schedule.get("always"):
        return True
    now = datetime.now(BOSTON)
    today = schedule.get(DAYS[now.weekday()])
    if today is None:
        return False
    opens, closes = today          #Unpacks and formats the list to makethe comparison work.
    return opens <= now.strftime("%H:%M") < closes


def weekly(hours_json):
    # Defines a list for when each fridge is open per day.
    # schedule[day][0] is the opening time and schedule[day][1]
    schedule = load(hours_json)
    if not schedule or schedule.get("always"):
        return []
    return [(DAY_NAMES[day], f"{schedule[day][0]} – {schedule[day][1]}" if schedule.get(day) else "Closed")
            for day in DAYS]
