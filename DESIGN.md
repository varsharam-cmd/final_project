1. Overview

Our project, FridgeFinder, is a website that helps anyone in need of a meal find community fridges and food programs in the Boston area.


(We made this flow chart with the help of Claude)
 browser ──request──▶ app.py ──────────▶ templates/*.html ──HTML──▶ browser
                        │  ▲                                          │
             get_db()   │  │ rows                         static/map.js (map, pin picker)
                        ▼  │
                    database.py ──▶ fridgefinder.db  (fridges, suggestions, reviews, users)
                        ▲
     data/directory.csv ┘

Files:
app.py - responsible for every route, form
database.py -
hours.py -
static/map.js -
templates/ -
data/ -

2. Key design decisions

3. A challenge we overcame

4. Looking back

5. AI disclosure
