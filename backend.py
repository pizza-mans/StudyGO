# Module used to get data from .db file
import database_retrieve as Database

from flask import Flask, render_template

app = Flask(__name__)

@app.route('/')
def home():
    return render_template("index.html")

@app.route("/lessonsStudent")
def lessonStudent():
    # Retrieve data about lessons
    allLessons = Database.dbListLessonIDtitleTextContent()
    return render_template("studentView.html", allLessons=allLessons)

@app.route("/lessonsTeacher")
def lessonTeacher():
    # Retrieve data about lessons
    allLessons = Database.dbListLessonIDtitleTextContent()
    
    return render_template("teacherView.html", allLessons=allLessons)

if __name__ == "__main__":
    app.run()
