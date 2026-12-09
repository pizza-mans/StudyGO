# Project Overview

StudyGO is a simple learning management system aimed at rapidly enabling remote learning at academic institutions. This system will be designed as an online, web-based file sharing platform, where teachers can post lessons and assignments, review and grade student submissions, and provide feedback. Students will be able to access course lessons and materials, submit completed assignments as files, and view their grades and teachers’ feedback as well.



## Installation and Configuration

### Downloading the Project:

Simply clone the StudyGO GitHub repository to a directory of your choice:

```git clone <repository-url> <directory-name>```


### Prerequisites:

#### To access the site:
- Any modern web browser (Chrome, Edge, etc.)

#### To run the server:
- Python v3.11 or newer with the following packages installed:
	- Flask 3.1.3
	- Flask-Login 0.6.3
	- Flask-WTF 1.3.0
	- SQLAlchemy 2.1.4

*A *"requirements.txt"* is included in the project root:* 

```pip install -r requirements.txt```


### Configuring the secret key:

1. Create a file in the project's root directory named secret_key.py that contains:

```SECRET_KEY = ""```

2. Come up with a string to use as a key (or randomly generate one)

3. Paste said string into secret_key.py within the quotes:

```SECRET_KEY = "<your-secret-key-here>"```

4. Save secret_key.py


## First-Time Setup and Running the Application

1. Download the project
2. Install all prerequisites
3. Configure the secret key
4. Run SGO_init.py (found in \db\SGO) to initialize the database:
	1. a console window should pop up then close
	2. SGO.db should now exist in \db\SGO
5. Run StudyGO.py to start the server
6. Enter 127.0.0.1:5000 or localhost:5000 into the address bar of your web browser to access the site


### Test Logins:

- Students:
	1. Bob Student
		- username: bstudent
		- password: 12345
	2. Travis Weldone
		- username: tweldone
		- password: 12345
- Teachers:
	1. John Teacher
		- username: jteacher
		- password: 67890
	2. Peter Vernard
		- username: pvernard
		- password: 67890


## Application Architecture and Database Structure

### Overview

StudyGO is a browser-based web application built using Python and Flask. Users interact with StudyGO through a web browser, which sends HTTP requests to the Flask application. Flask processes those requests and returns the appropriate responses, typically rendered HTML pages. 

Flask routes handle user requests, interact with the database through SQLAlchemy, and perform the necessary application logic. StudyGO uses a SQLite database to store application data, while uploaded files are stored separately in the filesystem. 

Flask-Login manages user sessions and authentication, while role-based authorization restricts access to student and teacher functionality.


### Major Components

| Component	| Relevant Files | Responsibility |
| --- | --- | --- |
| Main application | StudyGO.py | Initializes the Flask application, registers blueprints, configures application settings, and defines application-wide functionality. |
| Authentication | routes\login_logout.py, helpers\auth.py, templates\forms\LoginForm.html, templates\index.html | Handles user login, logout, session management, and access control. |
| Student View | routes\student.py, templates\student, templates\baseStudent.html, templates\reports\GradebookReport.html, templates\forms\SubmissionForm.html  | Handles student-facing functionality, including course access, viewing lessons and assignments, submitting work, and viewing grades. |
| Teacher View | routes\teacher.py, templates\teacher, templates\baseTeacher.html, templates\reports\GradebookReport.html, templates\forms (except LoginForm.html and SubmissionForm.html) | Handles teacher-facing functionality, including course management, creating lessons and assignments, reviewing submissions, and grading. |
| Downloads blueprint | routes\downloads.py | Handles downloading uploaded lesson, assignment, and submission files while enforcing access restrictions. |
| Database modules | db\SGO | Define database models, initialize databases, and provide database queries and session management. |
| File Storage | instance\StudyGO_files  | Stores attached lesson, assignment, and submission files |
| Backend Helpers | helpers\backend.py | Contains reusable functions for operations shared across different application components. |


### Project Directory Structure

A properly configured instance of StudyGO has the following structure after first run (ignoring the docs/ and pycache/ directories):
```text
StudyGO/
├── db/
│   ├── SGO/
│   │	├── SGO.db
│   │	├── Add.py
│   │	├── forms.py
│   │	├── queries.py
│   │	└── SGO_init.py
│   └── SIS/
│   	└── SIS_db_INIT.py
├── helpers/
│   ├── auth.py
│   └── backend.py
├── instance/
│   └── StudyGO_files/
│   	├── assignment_files/
│   	├── lesson_files/
│   	└── submission_files/
├── routes/
│   ├── downloads.py
│   ├── login_logout.py
│   ├── student.py
│   └── teacher.py
├── static/
│   ├── base.css
│   └── logo.svg
├── templates/
│   ├── forms/
│   │	├── AssignmentForm.html
│   │	├── LessonForm.html
│   │	├── LoginForm.html
│   │	├── SetGradeT.html
│   │	└── SubmissionForm.html
│   ├── reports/
│   │	└── GradebookReport.html
│   ├── student/
│   │	├── AssignmentFeed.html
│   │	├── AssignmentView.html
│   │	├── CourseFeed.html
│   │	├── GradebookFeed.html
│   │	├── LessonFeed.html
│   │	└── LessonView.html
│   ├── teacher/
│   │	├── AssignmentFeedT.html
│   │	├── AssignmentViewT.html
│   │	├── CourseFeedT.html
│   │	├── GradebookFeedT.html
│   │	├── GradebookList.html
│   │	├── LessonFeedT.html
│   │	├── LessonViewT.html
│   │	├── SubmissionFeedT1.html
│   │	└── SubmissionFeedT2.html
│   ├── base.html
│   ├── baseStudent.html
│   ├── baseTeacher.html
│   ├── index.html
│   └── README.txt
├── README.md
├── secret_key.py
├── StudyGO.py
├── requirements.txt
└── .gitignore
```


### Database Structure

The following ERD illustrates the database structure of StudyGO, including its entities, attributes, and relationships:
<img width="3128" height="3568" alt="image" src="https://github.com/user-attachments/assets/c13e8392-2bef-4864-aed5-46e29d5160a1" />

The associated Data Dictionary spreadsheet is present in the docs\data\ directory of the repository.

## Dependencies and Technologies

StudyGO is written in Python and uses the following packages:
| Package | Purpose | Dependency of? |
| --- | --- | --- |
| Flask | Web application, routing, templates, requests, sessions | n/a |
| Flask-Login | User authentication and login sessions | n/a |
| Flask-WTF | Forms, CSRF protection, and file uploads | n/a |
| SQLAlchemy | Database models, queries, and SQLite interaction | n/a |
| Werkzeug | Password hashing and reading, dependency | Flask |
| Jinja2 | Template engine, dependency | Flask |
| MarkupSafe | dependency | Jinja2 |
| itsdangerous | dependency | Flask |
| click | dependency | Flask |
| blinker | dependency | Flask |
| WTForms | dependency | Flask-WTF |

Integration with StudyGO client school student information systems (SIS) is the planned method of importing course, roster, and user data into StudyGO's internal database. This will require a custom solution that is based on the format of the client school's SIS data, and while there is a folder with an example init file in the db/ directory reserved for this, since there currently is no client school for this project, some testing data is simply added to StudyGO's database when it is initialized.



## Maintenance and Troubleshooting

### Database Management

All database files are stored within the two subdirectories of the 'db' folder in the project root (db\SGO and db\SIS). 
To initialize StudyGO's internal database, SGO.db, as described in *First-Time Setup*, simply run SGO_init.py. Remember to regularly backup SGO.db. If you need to reset or reinitialize the database, simply delete or move your existing SGO.db file and run SGO_init.py again.

As noted in *Dependencies and Technologies*, the actual SIS integration is a nonfunctional placeholder for the purposes of this project, and the planned functionality is instead represented by having SGO.db's initialization script add some testing records to the database as if they were imported. To add more test data, either edit the SGO_init.py file, or run the Add.py file in db\SGO from its location to open a command line interface for adding records to SGO.db (WARNING: ensure the records added are consistent with the relationships shown in the *Database Structure* above and DO NOT run Add.py before initializing SGO.db).


### Uploaded File Management

Files attached to lessons, assignments, and submissions are all stored in subdirectories of the instance folder in the project root, of the following structure:
```text
instance/
└── StudyGO_files/
   	├── assignment_files/
	│	└── <sectionID of section assignment belongs to>/
	│		└── <assignmentID of assignment>/
	│			└── <storedName(s) of assignmentFile(s)>
   	├── lesson_files/
	│	└── <sectionID of section lesson belongs to>/
	│		└── <lessonID of lesson>/
	│			└── <storedName(s) of lessonFile(s)>
   	└── submission_files/
		└── <assignmentID of submission's associated assignment>/
			└── <submissionID of submission>/
				└── <storedName(s) of submissionFile(s)>
```

Remember to back up the entire instance folder whenever the database is backed up.

Please note that any external modification to these directories or files can result in broken database records and/or orphaned attachments, and outside of restoring backups, it should be avoided. Also keep in mind that restoring to desynchronized SGO.db file and instance folder backups can cause similar issues.


### Troubleshooting

| Known Issues | Work-arounds/Solutions |
| --- | --- |
| Add.py validates menu choices but not input for new records. | Ensure entered data is valid and correct according to database relationships and constraints. |
| Adding test data by editing SGO_init.py has no safeguards. | Ensure any new records added this way are valid and correct according to database relationships and constraints, or use Add.py instead. |

Error messages can either be found in the server's terminal output (if they are **NOT** already handled by the StudyGO) or displayed on the next page rendered when they occur, like in the following image (if they **ARE** already handled by StudyGO).
<img width="1920" height="901" alt="error" src="https://github.com/user-attachments/assets/9b8a2d45-2d83-4eed-9b15-a37882814207" />

#### Failure to launch server:

- Verify the project was downloaded correctly and completely
- Verify Python version 3.11 or newer is installed
- Verify all required Python packages listed in the *Prerequisites* section are installed
- Verfiy the secret key is properly configured
- Verify SGO.db is properly initialized and present in the db\SGO directory

#### Failure to access any part of the site:

- Verify the server is running (terminal open)
- Verify the URL in the address bar is correct (this project runs a locally hosted server, so 127.0.0.1:5000 or localhost:5000, verify the rest of the URL by finding its route in the files in the routes/ directory)

#### Failure to access certain page(s):

- Check whether the page(s) requires a log in or not
	- Whether the page(s) is a Student or Teacher view or both tells you which .py file(s) in the routes/ directory to check
	- Find the route(s) for the page(s) and look at its(their) decorators
- Check whether the currently logged in user is allowed access to the page(s) or not
	- Follow the previous sub-points