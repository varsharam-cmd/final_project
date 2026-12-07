1. Overview

Our project, FridgeFinder, is a website that helps anyone in need of a meal find community fridges and food programs in the Boston area.

 browser ──request──▶ app.py ──────────▶ templates/*.html ──HTML──▶ browser
                        │  ▲                                          │
             get_db()   │  │ rows                         static/map.js (map, pin picker)
                        ▼  │
                    database.py ──▶ fridgefinder.db  (fridges, suggestions, reviews, users)
                        ▲
     data/directory.csv ┘

Files:
app.py - responsible for every route, formvalidation, the login check
database.py - responsible for the schema and setting up tables from the CSV, as well as per-request connections
hours.py - responsible for storing the hours from the hours form and deciding whether a fridge is open/closed now
static/map.js - responsible for the Leaflet map on Find a Fridge
templates/ - responsible for the different pages, with one template per route, as well as fridge_form.html, which is shared by four routes
data/ - holds the original CSV file from our research on fridges, as well as a cleaned and formatted new CSV that is used by the code


2. Key design decisions

- We used Python and HTML to create the website
We used Flask, SQLite, and Jinja templates, the same setup as the Finance pset. SQLite stores everything in one file, so there's no database server to
run. The only JavaScript is map.js, which draws the Leaflet map.

- We put suggestions in their own table, not in the fridges table with a status column
Suggestions are unverified, so we kept them separate. Anything in the fridges table is already approved, so no public page can show an unchecked
listing by mistake. Approving a suggestion reuses insert_fridge() and then deletes the suggestion. The downside is that the two tables share most columns, soa new field has to be added to both.

- We stored weekly hours as JSON in one column, and computed open/closed status in Python
Hours vary a lot: 24/7, different times each day, closed some days, or unknown. One JSON column handles all of these, where separate columns would
need 14. Open/closed depends on the current time, so hours.is_open() works it out on each page load using Boston time. This means the "Open now" filter
runs in Python, not SQL, which is fine at our size. Hours can't run past midnight.

- We pre-cleaned and pre-geocoded our directory, loading it once
We cleaned our original spreadsheet into directory.csv: city and neighborhood got their own columns, and we looked up each place's coordinates ahead
of time. That means the app needs no geocoding API. load_directory() turns the requirements text into ID codes and marks community fridges as free. The
CSV only loads when the fridges table is empty, so restarts don't duplicate entries or overwrite admin edits.


3. A challenge we overcame

While doing research, we found it hard to create a file that we could input directly into our code and then use the data about the fridges from. It was a
spreadsheet that people could read, but for practical purposes it wasn't very useful. It also didn't have any coordinates, so nothing could go onto the map
that we created. We used AI to help reorganize the data into a new CSV file, called directory.csv. It had newly created columns that were separated into the fields we wanted to sort by and use.


4. Looking back

If we could go back and redo the project, we would want to expand on the fields we could filter by, and structure some of the data differently, like the requirements. Somerequirements, such as "proof of residency" only appear as text, so they are much harder to filter for. A requirements field with fixed choices would be much easier to use and expand upon.

If we had more time, we would want t


5. AI disclosure
