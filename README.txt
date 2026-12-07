===================================================================================================
======== Installation/Setup Instructions ==========================================================
===================================================================================================

Python packages (pip install):
	Flask
	Flask-Login
	Flask-WTF
	SQLAlchemy


Setup:
	1. download or clone the repo to a directory of your choice
	2. run SGO_init.py (found in \db\SGO)
		a. a console window should pop up then close
		b. SGO.db should now exist in \db\SGO
	3. configure a secret key
		a. create a file in the project's root directory called secret_key.py that contains:
			SECRET_KEY = ""
		b. come up with a string to use as a key (or randomly generate one)
		c. paste said string into secret_key.py within the quotes:
			SECRET_KEY = "<your-secret-key-here>"
		d. save secret_key.py

Running:
	1. install Python packages above 
	2. follow 'Setup' steps
	3. run StudyGO.py to start the server
	4. enter 127.0.0.1:5000 or localhost:5000 into a web browser of your choice to access the site!