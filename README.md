Title: FridgeFinder
By Varsha Ram, Ansh More, and Andrew Chun

Summary: FridgeFinder is an accessible database which allows people experiencing homelessness or food insecurity to determine the community fridge or affordable meal program in their area which best fits their needs. FridgeFinder is the first available website which filters fridges not only by location, but also by ID requirements, increasing accessibility for individuals without a valid ID or immigration status. Additionally, the website allows filtering for meal programs open at any given time and offers google maps links to consolidate and streamline information access.

FridgeFinder is also a collaborative database with built-in features for users to review fridges and add new community fridges. Using an administrator login, website administrators can accept fridges and delete inappropriate comments, ensuring accountability.

Video: https://youtu.be/-o8vDRAYnQI

Requirements: Python 3.10 or newer, pip (to install Flask 3.1 or newer), and a web browser. The code runs in cs50.dev.

Setup:
For a MacOS/Linux:
open terminal
cd "/path/to/fridgefinder"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex))')"
python -m flaks --app app set-password
python -m flask --app app run

For a Windows:
open terminal
cd "C:\path\to\fridgefinder"
py -3 -m venv .venv
.\. venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
python -m flask --app app set-password
python -m flask --app app run

Configuration:
SECRET_KEY Environment Variable: python -c "import secrets; print(secrets.token_hex(32))"
Admin Password: username: administrator, password: Password123

Running:
Open the GitHub repository of final_project attached here: https://github.com/varsharam-cmd
Click the green "Code" button in the repository and click "Create codespace on main". Then, in terminal, type "flask run". This should open a port, and if you click this link, you should be able to open the website. 

Using:
Finding a fridge: Type in a neighborhood or enter an address. You will see on the map the fridges that are close by.
Filtering: Filter by checks for IDs and whether or not fridges are open. You will see the fridges that match your needs.
Add a fridge or a review: Fill out the form to interact with the website.
Login: Using the username "Administrator" and password "Password123" login. You will be able to add a fridge and delete review.
