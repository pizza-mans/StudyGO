#import database_retrieve as Database
from flask import Flask, render_template, url_for, request, redirect, flash
from werkzeug.utils import secure_filename
from SGO_queries import *

app = Flask(__name__)

app.config['SECRET_KEY'] = 'ITSASECRETKEY'


# Folder where all uploaded files will be stored
UPLOAD_FOLDER = "files"
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'doc', 'png', 'jpg', 'jpeg', 'zip'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

## Page Routes ##

# Current Home Page: PoC placeholder
@app.route('/')
def home():
    sectionID = studentID = teacherID = 1
    return render_template('POC_homePlaceholder.html', sectionID=sectionID, studentID=studentID, teacherID=teacherID)

# Lesson Feed Student View
@app.route('/LessonFeed/<int:sectionID>/<int:studentID>')
def lessonFeed(sectionID, studentID):
    # Get lessons, section, student and course from SGO.db
    lessons = getLessonsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('LessonFeed.html', course=course, section=section, student=student, lessons=lessons)


# Check is file format allowed
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Lesson Feed Teacher View
@app.route('/LessonFeedT/<int:sectionID>/<int:teacherID>')
def lessonFeedT(sectionID, teacherID):
    # Get lessons, section, teacher and course from SGO.db
    lessons = getLessonsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('LessonFeedT.html', course=course, section=section, teacher=teacher, lessons=lessons)

# Lesson View Student View
@app.route('/LessonView/<int:sectionID>/<int:studentID>/<int:lessonID>')
def lessonView(sectionID, studentID, lessonID):
    section = getSectionByID(sectionID)
    lesson = getLessonByID(lessonID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('LessonView.html', course=course, section=section, student=student, lesson=lesson)

# Lesson View Teacher View
@app.route('/LessonViewT/<int:sectionID>/<int:teacherID>/<int:lessonID>', methods=['GET', 'POST'])
def lessonViewT(sectionID, teacherID, lessonID):
    section = getSectionByID(sectionID)
    lesson = getLessonByID(lessonID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    if request.method == 'POST':
        # check if the post request has the file part
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        file = request.files['file']
        # If the user does not select a file, the browser submits an
        # empty file without a filename.
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            return redirect(url_for('download_file', name=filename))

    return render_template('LessonViewT.html', course=course, section=section, teacher=teacher, lesson=lesson)


@app.route (("/LessonForm"), methods=["GET", "POST"])
def lessonForm():
    if request.method == "POST":
        fillTile = request.form["title"]
        fillTextContent = request.form["textContent"]
        
        # Now it should be needed to create new lesson in database
    return render_template("LessonForm.html")



if __name__ == '__main__':
    app.run(debug=True)
