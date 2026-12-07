# Project Overview

StudyGO is a simple learning management system aimed at rapidly enabling remote learning at academic institutions. This system will be designed as an online, web-based file sharing platform, where teachers can post lessons and assignments, review and grade student submissions, and provide feedback. Students will be able to access course lessons and materials, submit completed assignments as files, and view their grades and teachers’ feedback as well.



## Installation and Configuration

### Downloading the Project

Simply clone the StudyGO GitHub repository to a directory of your choice:

```git clone <repository-url> <directory-name>```


### Prerequisites

#### accessing the site:
Any modern web browser (Chrome, Edge, etc.)

#### running the server:
Python v3.11 or newer with the following packages installed:

- Flask 3.1.3
- Flask-Login 0.6.3
- Flask-WTF 1.3.0
- SQLAlchemy 2.1.4

*A requirements.txt is included in the project root:* `pip install -r requirements.txt`


### Configuring the secret key

1. create a file in the project's root directory named secret_key.py that contains:

```SECRET_KEY = ""```

2. come up with a string to use as a key (or randomly generate one)

3. paste said string into secret_key.py within the quotes:

```SECRET_KEY = "<your-secret-key-here>"```

4. save secret_key.py


## First-Time Setup and Running the Application

1. Download the project
2. Install prerequisites
3. Configure the secret key
4. Run SGO_init.py (found in \db\SGO) to initialize the database:
	1. a console window should pop up then close
	2. SGO.db should now exist in \db\SGO
5. Run StudyGO.py to start the server
6. Enter 127.0.0.1:5000 or localhost:5000 into the address bar of your web browser to access the site

Testing Logins:

- Student:
	- username: bstudent
	- password: 12345
- Teacher:
	- username: jteacher
	- password: 67890


## Application Architecture and Database Structure

### Overview

StudyGO is a browser-based web application built using Python and Flask. Users interact with StudyGO through a web browser, which sends HTTP requests to the Flask application. Flask processes those requests and returns the appropriate responses, typically rendered HTML pages. 

Flask routes handle user requests, interact with the database through SQLAlchemy, and perform the necessary application logic. StudyGO uses SQLite databases to store application data, while uploaded files are stored separately in the filesystem. 

Flask-Login manages user sessions and authentication, while role-based authorization restricts access to student and teacher functionality.


### Major Components

| Component	| Responsibility |
| --- | --- |
| Main application (StudyGO.py)	| Initializes the Flask application, registers blueprints, configures application settings, and defines application-wide functionality. |
| Authentication | Handles user login, logout, session management, and access control. |
| Student blueprint | Handles student-facing functionality, including course access, viewing lessons and assignments, submitting work, and viewing grades. |
| Teacher blueprint | Handles teacher-facing functionality, including course management, creating lessons and assignments, reviewing submissions, and grading. |
| Downloads blueprint | Handles downloading uploaded lesson, assignment, and submission files while enforcing access restrictions. |
| Database modules | Define database models, initialize databases, and provide database queries and session management. |
| File Storage | Stores attached lesson, assignment, and submission files |
| Helpers | Contain reusable functions for auth and file system operations shared across different application components. |


### Project Directory Structure

A properly configured instance of StudyGO has the following structure after first run (ignoring pycache folders):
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

Integration with StudyGO client school student information systems (SIS) is the planned method of importing course, roster, and user data into StudyGO's internal database. This will require a custom solution that is based on the format of the client school's SIS data, and while there is a folder in the application directory reserved for this, since there currently is no client school this project, some testing data is simply added to StudyGO's database when it is initialized.



## Maintenance and Troubleshooting

### Database Management

All database files are stored within the two subdirectories of the 'db' folder in the project root (db\SGO and db\SIS). 
To initialize StudyGO's internal database, SGO.db, just like during First-Time Setup, simply run SGO_init.py. Remember to regularly backup SGO.db. If you need to reset or reinitialize the database, simply delete or move your existing SGO.db file and run SGO_init.py again.

As noted in Dependencies and Technologies, the actual SIS integration is a nonfunctional placeholder for the purposes of this project, and the planned functionality is instead represented by having SGO.db's initialization script add some testing records to the database as if they were imported. To add more test data, either edit the SGO_init.py file, or run the Add.py file in db/SGO from its location to open a command line interface for adding records to SGO.db (WARNING: ensure the records added are consistent with the relationships shown in the Database Structure above and DO NOT run Add.py before initializing SGO.db).


### Uploaded File Management




### Troubleshooting

