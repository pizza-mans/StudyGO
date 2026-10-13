#import database_retrieve as Database
from flask import Flask, render_template, url_for, request
from SGO_queries import *

app = Flask(__name__)



## Page Routes ##

# Current Home Page: PoC placeholder
@app.route('/')
def home():
    sectionID = studentID = teacherID = 1
    return render_template('POC_homePlaceholder.html', sectionID=sectionID, studentID=studentID, teacherID=teacherID)

@app.route('/LessonFeed/<int:sectionID>/<int:studentID>')
def lessonFeed(sectionID, studentID):
    # Get lessons, section, student and course from SGO.db
    lessons = getLessonsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('LessonFeed.html', course=course, section=section, student=student, lessons=lessons)

@app.route('/LessonFeedT/<int:sectionID>/<int:teacherID>')
def lessonFeedT(sectionID, teacherID):
    # Get lessons, section, teacher and course from SGO.db
    lessons = getLessonsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('LessonFeedT.html', course=course, section=section, teacher=teacher, lessons=lessons)

@app.route (("/LessonForm"), methods=["GET", "POST"])
def lessonForm():
    if request.method == "POST":
        fillTile = request.form["title"]
        fillTextContent = request.form["textContent"]
        
        # Now it should be needed to create new lesson in database
    return render_template("LessonForm.html")



if __name__ == '__main__':
    app.run(debug=True)
