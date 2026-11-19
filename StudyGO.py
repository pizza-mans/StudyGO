from flask import Flask, render_template, url_for, request, abort, redirect, flash, send_file
from flask_login import LoginManager, current_user, login_required, logout_user
from SGO_db_INIT import SessionSGO, Student, Teacher, Course, CourseSection, Enrollment, SectionTeacher, Lesson, LessonFile, Assignment, AssignmentFile, Submission, SubmissionFile
from SGO_queries import (
    getLessonsBySectionID, 
    getCourseBySectionID, 
    getStudentsBySectionID, 
    getAssignmentsBySectionID, 
    getSectionByLessonID, 
    getLessonFilesByLessonID, 
    getSectionByAssignmentID, 
    getAssignmentFilesByAssignmentID, 
    getSubmissionFilesBySubmissionID, 
    getSubmissionsByAssignmentID, 
    getSortedSubmissionsByStudentID, 
    getSubmissionsByStudentID, 
    getEnrollmentsByStudentID, 
    getSectionByID, 
    getStudentByID, 
    getTeacherByID, 
    getLessonByID, 
    getAssignmentByID, 
    getSubmissionByID, 
    getLessonFileByID, 
    getAssignmentFileByID, 
    getSubmissionFileByID)
from SGO_forms import (
    LogoutForm,
    LessonForm,
    AssignmentForm,
    SubmissionForm,
    SetGradeForm)
import os
from datetime import datetime
from sqlalchemy import select, func
from helpers.backend import (
    prepareGradebookList, 
    validateFilesAllowNone, 
    validateSubmissionFiles, 
    saveLessonFiles, 
    saveAssignmentFiles, 
    saveSubmissionFiles)
from helpers.auth import (
    StudyGOUser,
    role_required,
    current_user_matches,
    current_user_is_in,
    current_user_can_access,
    verify,
    handleLogin,
    teacherIsAssignedSection,
    studentIsEnrolledInSection,
    lessonBelongsToSection,
    assignmentBelongsToSection,
    submissionBelongsToStudent,
    submissionIsMostRecent,
    teacherCanAccessLesson,
    teacherCanAccessAssignment,
    teacherCanAccessLessonFile,
    teacherCanAccessAssignmentFile,
    teacherCanAccessSubmissionFile,
    studentCanAccessLessonFile,
    studentCanAccessAssignmentFile,
    studentCanAccessSubmissionFile,
    studentHasNoGradeForAssignment)
from routes.login_logout import login_logout_bp
from routes.downloads import downloads_bp
from routes.student import student_bp
from routes.teacher import teacher_bp

app = Flask(__name__)

app.config['SECRET_KEY'] = 'ITSASECRETKEY'

app.config['UPLOAD_FOLDER'] = os.path.join(app.instance_path, 'StudyGO_files')
app.config['LESSON_FOLDER'] = os.path.join(app.config['UPLOAD_FOLDER'], 'lesson_files')
app.config['ASSIGNMENT_FOLDER'] = os.path.join(app.config['UPLOAD_FOLDER'], 'assignment_files')
app.config['SUBMISSION_FOLDER'] = os.path.join(app.config['UPLOAD_FOLDER'], 'submission_files')

app.config['MAX_CONTENT_LENGTH'] = 25 * 1024 * 1024  # 25 MB (request limit)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['LESSON_FOLDER'], exist_ok=True)
os.makedirs(app.config['ASSIGNMENT_FOLDER'], exist_ok=True)
os.makedirs(app.config['SUBMISSION_FOLDER'], exist_ok=True)

login_manager = LoginManager()
login_manager.init_app(app)

# redirects unauthenticated visitors here
login_manager.login_view = "home"
# with the following flash message and category
login_manager.login_message = "Please log in to access this page."
login_manager.login_message_category = "error"

# register blueprints
app.register_blueprint(student_bp)
app.register_blueprint(teacher_bp)
app.register_blueprint(login_logout_bp)
app.register_blueprint(downloads_bp)


## Home Page Route ##
# Current Home Page: index.html
@app.route('/')
def home():
    if current_user.is_authenticated:
        currentID = current_user.get_id()
        role, userID = currentID.split(":", 1)
        
        if role == "student":
            return redirect(url_for('student.courseFeed', studentID=userID))
        else:
            return redirect(url_for('teacher.courseFeedT', teacherID=userID))
    else:
        return render_template('index.html')



## user loader function ##
@login_manager.user_loader
def loadUser(loadedID):
    try:
        role, rawID = loadedID.split(":", 1)
        recordID = int(rawID)
    except (AttributeError, ValueError):
        return None

    if role not in ("student", "teacher"):
        return None

    model = Student if role == "student" else Teacher

    with SessionSGO() as session:
        record = session.get(model, recordID)

        if record is None:
            return None

        return StudyGOUser(role=role, userID=recordID, username=record.username, firstName=record.firstName, lastName=record.lastName)



## logout form injection ##
# makes logout form available to all templates
@app.context_processor
def injectLogoutForm():
    return {"logout_form": LogoutForm()}



## ---------------------------- ERROR HANDLERS ----------------------- ##

# File upload 'too big' redirect to referrer or home
@app.errorhandler(413)
def requestEntityTooLarge(error):
    flash("Upload too large. The total limit is 25 MB.", "error")
    return redirect(request.referrer or url_for('home'))

# not found redirect to home
@app.errorhandler(404)
def pageNotFound(error):
    flash("The requested page or attachment could not be found.", "error")
    return redirect(url_for('home'))

# not authorized redirect to home
@app.errorhandler(403)
def accessForbidden(error):
    flash("You are not authorized to access the requested page or attachment.", "error")
    return redirect(url_for('home'))
    
# bad request redirect to home
@app.errorhandler(400)
def badRequest(error):
    flash("The requested action could not be completed.", "error")
    return redirect(url_for('home'))




if __name__ == '__main__':
    app.run(debug=True)