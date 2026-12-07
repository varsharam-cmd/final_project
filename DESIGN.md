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
app.py - responsible for every route, form validation, the login check
database.py - responsible for the schema and setting up tables from the CSV, as well as per-request connections
hours.py - responsible for converting the hours from the hours form to JSON and deciding whether a fridge is open/closed now
static/map.js - responsible for the Leaflet map on Find a Fridge
templates/ - responsible for the different pages, with one template per page, as well as fridge_form.html, which is shared by four routes
data/ - holds the original CSV file from our research on fridges, as well as a cleaned and formatted new CSV that is used by the code


2. Key design decisions

- We used Python and SQLite to create the website
We used Flask, SQLite, and Jinja templates, the same setup as the Finance pset. SQLite stores everything in one file, so there's no database server to run. The only JavaScript is map.js, which draws the Leaflet map. We considered a JavaScript framework, but we already knew Flask from the Finance pset and wanted to spend our time on features, not a new framework. The tradeoff is that every filter change reloads the whole page instead of updating in just one place.

- We put suggestions in their own table, not in the fridges table with a status column
Suggestions are unverified, so we kept them separate. Anything in the fridges table is already approved, so no public page can show an unchecked listing by mistake. Approving a suggestion reuses insert_fridge() and then deletes the suggestion. The downside is that the two tables share most columns, so a new field has to be added to both.

- We stored weekly hours as JSON in one column, and computed open/closed status in Python
Hours vary a lot: 24/7, different times each day, closed some days, or unknown. One JSON column handles all of these, where separate columns would need 14. Open/closed depends on the current time, so hours.is_open() works it out on each page load using Boston time. This means the "Open now" filter runs in Python, not SQL, which is fine at our size. Hours can't run past midnight.

- We pre-cleaned and pre-geocoded our directory, loading it once
We cleaned our original spreadsheet into directory.csv: city and neighborhood got their own columns, and we looked up each place's coordinates ahead of time. That means the app needs no geocoding API. load_directory() turns the requirements text into ID codes and marks community fridges as free. The CSV only loads when the fridges table is empty, so restarts don't duplicate entries or overwrite admin edits. The downside is that editing the CSV later does nothing to an existing database, and you have to delete fridgefinder.db to reload it.


3. A challenge we overcame

While doing research, we found it hard to create a file that we could input directly into our code and then use the data about the fridges from. It was a spreadsheet that people could read, but for practical purposes it wasn't very useful. It also didn't have any coordinates, so nothing could go onto the map that we created. We used AI to help reorganize the data into a new CSV file, called directory.csv. It had newly created columns that were separated into the fields we wanted to sort by and use.

The original file had a few problems. Some addresses included the city and others didn't, so it was hard to find specifically the city. Neighborhoods were sometimes hidden inside names, like "Harvard Square, Cambridge". And places without any requirements said "None" instead of being left blank, which our code would have read as an actual requirement. In directory.csv, each address holds only the street, city and neighborhood have their own columns, "None" became a blank cell, and every place has a latitude and longitude. The requirements column was still free text, so our code searches for the word "ID" to decide whether an ID is required at any given fridge, and copies the original wording into the notes so no detail is lost.


4. Looking back

If we could go back and redo the project, we would want to expand on the fields we could filter by, and structure some of the data differently, like the requirements. Somerequirements, such as "proof of residency" only appear as text, so they are much harder to filter for. A requirements field with fixed choices would be much easier to use and expand upon.

If we had more time, we would want to add more security measures for the administrator function, expand on the hours feature so that it could extend past midnight, add a way for users to see how stocked a fridge is, a way to sort by distance from the user, and add a translation function so that not only English speakers could use the website.


5. AI disclosure

We used AI for certain parts of the coding process. The map feature, for example, was one that we used AI to create and understand. It was almost entirely made with Claude, which we prompted and then reprompted a couple of times to fit our needs. We wanted it to be able to integrate with our database of fridges, and to show each fridge using the latitude and longitude from the database. It also needed to be able to show the selected fridge if a user clicked on it, taking them to the page of that fridge.

We also used AI for some of the front-end design of the website. AI is much better at making websites look good than any of us are, and none of us had any extensive experience designing a website as complex as this. We prompted Claude for designs, and would test them with our project, and give it things to tweak in the design, and repeat until we arrived at the design we have currently.

We also used AI to create a cleaner CSV file to use as the preliminary database for Boston fridges after we had done our research, as previously mentioned. This was fairly straightforward, we prompted a couple times based on what details we wanted and then copied it into our project.
