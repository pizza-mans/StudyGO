from SGO_db_INIT import SessionSGO, Student, Teacher, Course, CourseSection, Enrollment, SectionTeacher, Lesson, LessonFile, Assignment, AssignmentFile, Submission, SubmissionFile
from flask import Flask, render_template, url_for, request, abort, redirect, flash, send_file
from SGO_queries import *
from SGO_forms import *
import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash
from sqlalchemy import select, func
from flask_login import LoginManager, UserMixin, current_user, login_user, login_required, logout_user
from functools import wraps

app = Flask(__name__)

app.config['SECRET_KEY'] = 'ITSASECRETKEY'
app.config['UPLOAD_FOLDER'] = os.path.join(app.instance_path, 'StudyGO_files')
app.config['MAX_CONTENT_LENGTH'] = 25 * 1024 * 1024  # 25 MB (request limit)
ALLOWED_EXTENSIONS = {'pdf', 'ppt', 'pptx', 'doc', 'docx', 'txt', 'xls', 'xlsx', 'csv'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

LESSON_FOLDER = os.path.join(app.config['UPLOAD_FOLDER'], 'lesson_files')
os.makedirs(LESSON_FOLDER, exist_ok=True)

ASSIGNMENT_FOLDER = os.path.join(app.config['UPLOAD_FOLDER'], 'assignment_files')
os.makedirs(ASSIGNMENT_FOLDER, exist_ok=True)

SUBMISSION_FOLDER = os.path.join(app.config['UPLOAD_FOLDER'], 'submission_files')
os.makedirs(SUBMISSION_FOLDER, exist_ok=True)

login_manager = LoginManager()
login_manager.init_app(app)

# redirects unauthenticated visitors here
login_manager.login_view = "home"
login_manager.login_message = "Please log in to access this page."


## Page Routes ##

# Current Home Page: Login
@app.route('/')
def home():
    if current_user.is_authenticated:
        currentID = current_user.get_id()
        role, userID = currentID.split(":", 1)
        
        if role == "student":
            return redirect(url_for('courseFeed', studentID=userID))
        else:
            return redirect(url_for('courseFeedT', teacherID=userID))
    else:
        return render_template('Login.html')

## ------------------------- Authentication --------------------- ##

# user wrapper class
class StudyGOUser(UserMixin):
    def __init__(self, role, userID, username, firstName, lastName):
        self.role = role
        self.userID = int(userID)
        self.username = username
        self.firstName = firstName
        self.lastName = lastName

    def get_id(self):
        return f"{self.role}:{self.userID}"

# role_required decorator for auth
def role_required(required_role):
    def decorator(view_function):
        @wraps(view_function)
        @login_required
        def wrapped(*args, **kwargs):
            if current_user.role != required_role:
                abort(403)
            return view_function(*args, **kwargs)
        return wrapped
    return decorator









# teacher/section access check
def teacherIsAssignedSection(teacherID, sectionID):
    with SessionSGO() as session:
        result = session.scalar(select(SectionTeacher.sectionID).where(SectionTeacher.teacherID == teacherID, SectionTeacher.sectionID == sectionID))

    return result is not None


# student/section access check
def studentIsEnrolledInSection(studentID, sectionID):
    with SessionSGO() as session:
        result = session.scalar(select(Enrollment.sectionID).where(Enrollment.studentID == studentID, Enrollment.sectionID == sectionID))

    return result is not None


# lesson belongs to section check
def lessonBelongsToSection(lessonID, sectionID):
    lesson = getLessonByID(lessonID)
    
    if lesson is not None:
        return lesson.sectionID == sectionID
    else:
        return False


# assignment belongs to section check
def assignmentBelongsToSection(assignmentID, sectionID):
    assignment = getAssignmentByID(assignmentID)
    
    if assignment is not None:
        return assignment.sectionID == sectionID
    else:
        return False


# submission belongs to student check
def submissionBelongsToStudent(submissionID, studentID):
    submission = getSubmissionByID(submissionID)
    
    if submission is not None:
        return submission.studentID == studentID
    else:
        return False


# teacher has access to lesson check
def teacherCanAccessLesson(teacherID, lessonID):
    lesson = getLessonByID(lessonID)
    
    if lesson is not None:
        return teacherIsAssignedSection(teacherID, lesson.sectionID)
    else: 
        return False


# teacher has access to assignment check
def teacherCanAccessAssignment(teacherID, assignmentID):
    assignment = getAssignmentByID(assignmentID)
    
    if assignment is not None:
        return teacherIsAssignedSection(teacherID, assignment.sectionID)
    else:
        return False


# student has access to lesson file check
def studentCanAccessLessonFile(studentID, lessonFileID):
    lessonFile = getLessonFileByID(lessonFileID)
    
    if lessonFile is not None:
        lesson = getLessonByID(lessonFile.lessonID)
        
        if lesson is not None:
            return studentIsEnrolledInSection(studentID, lesson.sectionID)
        else: 
            return False
    else:
        return False


# teacher has access to lesson file check
def teacherCanAccessLessonFile(teacherID, lessonFileID):
    lessonFile = getLessonFileByID(lessonFileID)
    
    if lessonFile is not None:
        return teacherCanAccessLesson(teacherID, lessonFile.lessonID)
    else:
        return False


# student has access to assignment file check
def studentCanAccessAssignmentFile(studentID, assignmentFileID):
    assignmentFile = getAssignmentFileByID(assignmentFileID)
    
    if assignmentFile is not None:
        assignment = getAssignmentByID(assignmentFile.assignmentID)
        
        if assignment is not None:
            return studentIsEnrolledInSection(studentID, assignment.sectionID)
        else: 
            return False
    else:
        return False


# teacher has access to assignment file check
def teacherCanAccessAssignmentFile(teacherID, assignmentFileID):
    assignmentFile = getAssignmentFileByID(assignmentFileID)
    
    if assignmentFile is not None:
        return teacherCanAccessAssignment(teacherID, assignmentFile.assignmentID)
    else:
        return False


# student has access to submission file check
def studentCanAccessSubmissionFile(studentID, submissionFileID):
    submissionFile = getSubmissionFileByID(submissionFileID)
    
    if submissionFile is not None:
        return submissionBelongsToStudent(submissionFile.submissionID, studentID)
    else:
        return False


# teacher has access to submission file check
def teacherCanAccessSubmissionFile(teacherID, submissionFileID):
    submissionFile = getSubmissionFileByID(submissionFileID)
    
    if submissionFile is not None:
        submission = getSubmissionByID(submissionFile.submissionID)
        
        if submission is not None:
            return teacherCanAccessAssignment(teacherID, submission.assignmentID)
        else: 
            return False
    else:
        return False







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



@app.route("/student/login", methods=["GET", "POST"])
def studentLogin():
    if current_user.is_authenticated:
        currentID = current_user.get_id()
        role, userID = currentID.split(":", 1)
        
        if role == "student":
            return redirect(url_for('courseFeed', studentID=userID))
        else:
            return redirect(url_for('courseFeedT', teacherID=userID))
    else:
        return handleLogin("student")


@app.route("/teacher/login", methods=["GET", "POST"])
def teacherLogin():
    if current_user.is_authenticated:
        currentID = current_user.get_id()
        role, userID = currentID.split(":", 1)
        
        if role == "student":
            return redirect(url_for('courseFeed', studentID=userID))
        else:
            return redirect(url_for('courseFeedT', teacherID=userID))
    else:
        return handleLogin("teacher")



def handleLogin(role):
    form = LoginForm()

    if form.validate_on_submit():

        model = Student if role == "student" else Teacher

        with SessionSGO() as session:
            account = session.scalar(select(model).where(model.username == form.username.data.strip()))

            if (account is not None and account.passwordHash and check_password_hash(account.passwordHash, form.password.data)):
                userID = (account.studentID if role == "student" else account.teacherID)

                user = StudyGOUser(role, userID, account.username, account.firstName, account.lastName)
            else:
                user = None

        if user is not None:
            login_user(user)
            
            if role == "student":
                return redirect(url_for('courseFeed', studentID=userID))
            else:
                return redirect(url_for('courseFeedT', teacherID=userID))
        
        flash("Invalid username or password.", "error")

    return render_template("LoginForm.html", form=form, role=role)

# make logout form available to all templates
@app.context_processor
def injectLogoutForm():
    return {"logout_form": LogoutForm()}


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    form = LogoutForm()

    if not form.validate_on_submit():
        abort(400)

    role = current_user.role

    logout_user()

    flash("You have been logged out.", "success")

    if role == "student":
        return redirect(url_for("studentLogin"))

    return redirect(url_for("teacherLogin"))



## ------------------------- INTERNAL PAGES ------------------------- ##


## ------------------------- COURSES ------------------------- ##
@app.route('/CourseFeed/<int:studentID>')
@role_required("student")
def courseFeed(studentID):
    # AUTH: confirm logged in studentID matches url studentID, abort with forbidden request if not
    if studentID != current_user.userID:
        abort(403)
    
    # Get student
    student = getStudentByID(studentID)
    
    # Get sections and then render_template within session to access course relationship
    with SessionSGO() as session:
        sections = session.scalars(select(CourseSection).join(Enrollment).where(Enrollment.studentID == studentID)
                                    .order_by(CourseSection.courseID.asc(), CourseSection.sectionID.asc())).all()

        return render_template('CourseFeed.html', student=student, sections=sections)

@app.route('/CourseFeedT/<int:teacherID>')
@role_required("teacher")
def courseFeedT(teacherID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # Get teacher
    teacher = getTeacherByID(teacherID)
    
    # Get sections and then render_template within session to access course relationship
    with SessionSGO() as session:
        sections = session.scalars(select(CourseSection).join(SectionTeacher).where(SectionTeacher.teacherID == teacherID)
                                    .order_by(CourseSection.courseID.asc(), CourseSection.sectionID.asc())).all()
        
        return render_template('CourseFeedT.html', teacher=teacher, sections=sections)






## ------LESSONS ------------------------------------------------ ##

# Lesson Feed Student View
@app.route('/LessonFeed/<int:sectionID>/<int:studentID>')
@role_required("student")
def lessonFeed(sectionID, studentID):
    # AUTH: confirm logged in studentID matches url studentID, abort with forbidden request if not
    if studentID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in studentID has access to this section, abort with forbidden request if not
    if not studentIsEnrolledInSection(current_user.userID, sectionID):
        abort(403)
    
    
    # Get lessons, section, student and course from SGO.db
    lessons = getLessonsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('LessonFeed.html', course=course, section=section, student=student, lessons=lessons)

# Lesson Feed Teacher View
@app.route('/LessonFeedT/<int:sectionID>/<int:teacherID>')
@role_required("teacher")
def lessonFeedT(sectionID, teacherID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacherID has access to this section, abort with forbidden request if not
    if not teacherIsAssignedSection(current_user.userID, sectionID):
        abort(403)
    
    
    # Get lessons, section, teacher and course from SGO.db
    lessons = getLessonsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('LessonFeedT.html', course=course, section=section, teacher=teacher, lessons=lessons)

# Lesson View Student View
@app.route('/LessonView/<int:sectionID>/<int:studentID>/<int:lessonID>')
@role_required("student")
def lessonView(sectionID, studentID, lessonID):
    # AUTH: confirm logged in studentID matches url studentID, abort with forbidden request if not
    if studentID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in studentID has access to this section, abort with forbidden request if not
    if not studentIsEnrolledInSection(current_user.userID, sectionID):
        abort(403)
    
    # AUTH: confirm lesson belongs to section, abort with forbidden request if not
    if not lessonBelongsToSection(lessonID, sectionID):
        abort(403)
    
    
    section = getSectionByID(sectionID)
    lesson = getLessonByID(lessonID)
    lessonFiles = getLessonFilesByLessonID(lessonID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('LessonView.html', course=course, section=section, student=student, lesson=lesson, lessonFiles=lessonFiles)

# Lesson View Teacher View
@app.route('/LessonViewT/<int:sectionID>/<int:teacherID>/<int:lessonID>')
@role_required("teacher")
def lessonViewT(sectionID, teacherID, lessonID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacherID has access to this section, abort with forbidden request if not
    if not teacherIsAssignedSection(current_user.userID, sectionID):
        abort(403)
    
    # AUTH: confirm lesson belongs to section, abort with forbidden request if not
    if not lessonBelongsToSection(lessonID, sectionID):
        abort(403)
    
    
    section = getSectionByID(sectionID)
    lesson = getLessonByID(lessonID)
    lessonFiles = getLessonFilesByLessonID(lessonID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('LessonViewT.html', course=course, section=section, teacher=teacher, lesson=lesson, lessonFiles=lessonFiles)





## ------ ASSIGNMENTS --------------------------------------------- ##
# Assignment Feed Student View
@app.route('/AssignmentFeed/<int:sectionID>/<int:studentID>')
@role_required("student")
def assignmentFeed(sectionID, studentID):
    # AUTH: confirm logged in studentID matches url studentID, abort with forbidden request if not
    if studentID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in studentID has access to this section, abort with forbidden request if not
    if not studentIsEnrolledInSection(current_user.userID, sectionID):
        abort(403)
    
    
    # Get assignments, section, student and course from SGO.db
    assignments = getAssignmentsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    return render_template('AssignmentFeed.html', course=course, section=section, student=student, assignments=assignments)

# Assignment Feed Teacher View
@app.route('/AssignmentFeedT/<int:sectionID>/<int:teacherID>')
@role_required("teacher")
def assignmentFeedT(sectionID, teacherID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacherID has access to this section, abort with forbidden request if not
    if not teacherIsAssignedSection(current_user.userID, sectionID):
        abort(403)
    
    
    # Get assignments, section, teacher and course from SGO.db
    assignments = getAssignmentsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('AssignmentFeedT.html', course=course, section=section, teacher=teacher, assignments=assignments)

# Assignment View Student View
@app.route('/AssignmentView/<int:sectionID>/<int:studentID>/<int:assignmentID>')
@role_required("student")
def assignmentView(sectionID, studentID, assignmentID):
    # AUTH: confirm logged in studentID matches url studentID, abort with forbidden request if not
    if studentID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in studentID has access to this section, abort with forbidden request if not
    if not studentIsEnrolledInSection(current_user.userID, sectionID):
        abort(403)
        
    # AUTH: confirm assignment belongs to section, abort with forbidden request if not
    if not assignmentBelongsToSection(assignmentID, sectionID):
        abort(403)
    
    
    section = getSectionByID(sectionID)
    assignment = getAssignmentByID(assignmentID)
    assignmentFiles = getAssignmentFilesByAssignmentID(assignmentID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    
    with SessionSGO() as session:
        submissions = session.scalars(select(Submission).where(Submission.studentID == studentID, Submission.assignmentID == assignmentID)).all()
        return render_template('AssignmentView.html', course=course, section=section, student=student, assignment=assignment, assignmentFiles=assignmentFiles, submissions=submissions)   

# Assignment View Teacher View
@app.route('/AssignmentViewT/<int:sectionID>/<int:teacherID>/<int:assignmentID>')
@role_required("teacher")
def assignmentViewT(sectionID, teacherID, assignmentID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacherID has access to this section, abort with forbidden request if not
    if not teacherIsAssignedSection(current_user.userID, sectionID):
        abort(403)
    
    # AUTH: confirm assignment belongs to section, abort with forbidden request if not
    if not assignmentBelongsToSection(assignmentID, sectionID):
        abort(403)
    
    
    section = getSectionByID(sectionID)
    assignment = getAssignmentByID(assignmentID)
    assignmentFiles = getAssignmentFilesByAssignmentID(assignmentID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('AssignmentViewT.html', course=course, section=section, teacher=teacher, assignment=assignment, assignmentFiles=assignmentFiles)



# ------- GRADEBOOK ---------------------------------------------- ##

# Gradebook Feed Student View
@app.route('/GradebookFeed/<int:sectionID>/<int:studentID>')
@role_required("student")
def gradebookFeed(sectionID, studentID):
    # AUTH: confirm logged in studentID matches url studentID, abort with forbidden request if not
    if studentID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in studentID has access to this section, abort with forbidden request if not
    if not studentIsEnrolledInSection(current_user.userID, sectionID):
        abort(403)
    
    
    # Get course, section, and student 
    course = getCourseBySectionID(sectionID)
    section = getSectionByID(sectionID)
    student = getStudentByID(studentID)
    
    # create gradebook list with (assignment, latestSub) tuples, sorted by assignmentID (ascending)
    gradebook = prepareGradebookList(studentID, sectionID)
    
    return render_template('GradebookFeed.html', course=course, section=section, student=student, gradebook=gradebook, now=datetime.now())

# Gradebook List Teacher View
@app.route('/GradebookList/<int:sectionID>/<int:teacherID>')
@role_required("teacher")
def gradebookListT(sectionID, teacherID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacherID has access to this section, abort with forbidden request if not
    if not teacherIsAssignedSection(current_user.userID, sectionID):
        abort(403)
    
    
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    # Get all students in section
    students = getStudentsBySectionID(sectionID)
    # sort alphabetically by last name
    students.sort(key=lambda student: student.lastName.lower())
    
    return render_template('GradebookList.html', course=course, section=section, teacher=teacher, students=students)

# Gradebook Feed Teacher View
@app.route('/GradebookFeedT/<int:sectionID>/<int:teacherID>/<int:studentID>')
@role_required("teacher")
def gradebookFeedT(sectionID, teacherID, studentID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacherID has access to this section, abort with forbidden request if not
    if not teacherIsAssignedSection(current_user.userID, sectionID):
        abort(403)
    
    # AUTH: confirm student of studentID is in section of sectionID, abort with forbidden request if not
    if not studentIsEnrolledInSection(studentID, sectionID):
        abort(403)
    
    
    # Get course, section, teacher, and student 
    course = getCourseBySectionID(sectionID)
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    student = getStudentByID(studentID)
    
    # create gradebook list with (assignment, latestSub) tuples, sorted by assignmentID (ascending)
    gradebook = prepareGradebookList(studentID, sectionID)
    
    return render_template('GradebookFeedT.html', course=course, section=section, teacher=teacher, student=student, gradebook=gradebook, now=datetime.now())
    
def prepareGradebookList(studentID, sectionID):
    assignments = getAssignmentsBySectionID(sectionID)
    
    # Get latest submission from each assignment
    latestSubs = []
    latestByAssignID = {}
    
    # gets all submissions of the student -- main reason for refactor
    allSubs = getSortedSubmissionsByStudentID(studentID)
    
    # saves only the latest submissions to dictionary
    for sub in allSubs:
        if sub.assignmentID not in latestByAssignID:
            latestByAssignID[sub.assignmentID] = sub
    
    # fill latestSubs to be parallel to assignments
    for assignment in assignments:
        latestSub = latestByAssignID.get(assignment.assignmentID)
        
        # if no submission found, create 'filler' instance
        if latestSub is None:
            latestSub = Submission(assignmentID=assignment.assignmentID, studentID=studentID, dateSubmitted=None, grade=None)
        
        latestSubs.append(latestSub)
        latestSub = None # reset
    
    # create gradebook list with (assignment, latestSub) tuples, sorted by assignmentID (ascending)
    gradebook = sorted(zip(assignments, latestSubs), key=lambda pair: pair[0].assignmentID)
    return gradebook




## --- SUBMISSIONS --------------------------------------------------- ##
# Submission Feed Teacher part 1
# List all assignments
@app.route('/SubmissionFeedT1/<int:sectionID>/<int:teacherID>')
@role_required("teacher")
def submissionFeedT1(sectionID, teacherID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacherID has access to this section, abort with forbidden request if not
    if not teacherIsAssignedSection(current_user.userID, sectionID):
        abort(403)
    
    
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    assignments = getAssignmentsBySectionID(sectionID)
    course = getCourseBySectionID(sectionID)
    

    return render_template('SubmissionFeedT1.html', course=course, section=section, teacher=teacher, assignments=assignments)

# Submission Feed Teacher part 2
@app.route('/SubmissionFeedT2/<int:sectionID>/<int:teacherID>/<int:assignmentID>')
@role_required("teacher")
def submissionFeedT2(sectionID, teacherID, assignmentID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacherID has access to this section, abort with forbidden request if not
    if not teacherIsAssignedSection(current_user.userID, sectionID):
        abort(403)
    
    # AUTH: confirm assignment belongs to section, abort with forbidden request if not
    if not assignmentBelongsToSection(assignmentID, sectionID):
        abort(403)
    
    
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    assignment = getAssignmentByID(assignmentID)
    
    # Get only the most recent submission from each student
    rankedSubmissions = (select(Submission, func.row_number().over(partition_by=Submission.studentID, order_by=Submission.dateSubmitted.desc()).label("rn"))
        .where(Submission.assignmentID == assignmentID).subquery())

    stmt = (select(Submission).join(rankedSubmissions, Submission.submissionID == rankedSubmissions.c.submissionID)
        .where(rankedSubmissions.c.rn == 1))

    with SessionSGO() as session:
        submissionsList = session.scalars(stmt).all()

    submissions = {sub.studentID: sub for sub in submissionsList}
    studentIDs = list(submissions.keys())
    
    # Get all students in section, that have submissions
    students = [getStudentByID(targetID) for targetID in studentIDs]

    return render_template('SubmissionFeedT2.html', course=course, section=section, teacher=teacher, students=students, assignment=assignment, submissions=submissions)


# Set Grade Page for Teacher
@app.route('/SetGradeT/Create/<int:sectionID>/<int:teacherID>/<int:assignmentID>/<int:studentID>/<int:submissionID>', methods=['GET', 'POST'])
@role_required("teacher")
def setGradeT(sectionID, teacherID, assignmentID, studentID, submissionID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacherID has access to this section, abort with forbidden request if not
    if not teacherIsAssignedSection(current_user.userID, sectionID):
        abort(403)
    
    # AUTH: confirm assignment belongs to section, abort with forbidden request if not
    if not assignmentBelongsToSection(assignmentID, sectionID):
        abort(403)
    
    # AUTH: confirm student of studentID is in section of sectionID, abort with forbidden request if not
    if not studentIsEnrolledInSection(studentID, sectionID):
        abort(403)
    
    # AUTH: confirm submission belongs to student, abort with forbidden request if not
    if not submissionBelongsToStudent(submissionID, studentID):
        abort(403)
    
    
    form = SetGradeForm()
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    student = getStudentByID(studentID)
    submissionFiles = getSubmissionFilesBySubmissionID(submissionID)
    assignment = getAssignmentByID(assignmentID)

    with SessionSGO.begin() as session:
        submission = session.get(Submission, submissionID)
        
        if request.method == 'GET':
            form.grade.data = submission.grade
            form.feedback.data = submission.feedback
        
        if form.validate_on_submit():
            submission.grade = form.grade.data
            submission.feedback = form.feedback.data
        else:
            return render_template('SetGradeT.html', form=form, submission=submission, assignment = assignment, course=course, section=section, teacher=teacher, submissionFiles=submissionFiles)

    return redirect(url_for('submissionFeedT2', sectionID=sectionID, teacherID=teacherID, assignmentID=assignmentID))





## --------------------------- CREATE/EDIT/DELETE Lesson/Assignment/Submission ------------------------- ##

# ----- LESSONS ---------------------------------------------------------------------------------------- ##
# Create lesson 
@app.route('/Lesson/Create/<int:sectionID>/<int:teacherID>', methods=['GET', 'POST'])
@role_required("teacher")
def createLesson(sectionID, teacherID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacherID has access to this section, abort with forbidden request if not
    if not teacherIsAssignedSection(current_user.userID, sectionID):
        abort(403)
    
    
    form = LessonForm()
    course = getCourseBySectionID(sectionID)
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)

    if form.validate_on_submit():
        fileError = validateFilesAllowNone(form.lessonFiles.data or [])

        if fileError:
            form.lessonFiles.errors.append(fileError)

            return render_template('LessonForm.html', form=form, pageTitle='Create Lesson', course=course, section=section, teacher=teacher)
        
        with SessionSGO.begin() as session:
            newLesson = Lesson(sectionID=sectionID, title=form.title.data, textContent=form.textContent.data)

            session.add(newLesson)
            session.flush()  # Generate the new lessonID

            saveLessonFiles(form.lessonFiles.data or [], newLesson.lessonID, sectionID, session)

        return redirect(url_for('lessonFeedT', sectionID=sectionID, teacherID=teacherID))

    return render_template('LessonForm.html', form=form, pageTitle='Create Lesson', course=course, section=section, teacher=teacher)

# Edit lesson
@app.route('/Lesson/Edit/<int:lessonID>/<int:teacherID>', methods=['GET', 'POST'])
@role_required("teacher")
def editLesson(lessonID, teacherID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacher has access to lesson, abort with forbidden request if not
    if not teacherCanAccessLesson(current_user.userID, lessonID):
        abort(403)
    
    
    section = getSectionByLessonID(lessonID)
    course = getCourseBySectionID(section.sectionID)
    teacher = getTeacherByID(teacherID)
    
    filesToDelete = []
    
    with SessionSGO.begin() as session:
        lesson = session.get(Lesson, lessonID)

        if lesson is None:
            abort(404)

        form = LessonForm()

        if request.method == 'GET':
            form.title.data = lesson.title
            form.textContent.data = lesson.textContent

        if form.validate_on_submit():
            newFiles = [f for f in (form.lessonFiles.data or []) if f and f.filename]
            
            fileError = validateFilesAllowNone(newFiles)

            if fileError:
                form.lessonFiles.errors.append(fileError)

                return render_template('LessonForm.html', form=form, pageTitle='Edit Lesson', course=course, lesson=lesson, section=section, teacher=teacher)
            
            lesson.title = form.title.data
            lesson.textContent = form.textContent.data
            
            removeIDs = set()
            for value in request.form.getlist('remove_file_ids'):
                try:
                    removeIDs.add(int(value))
                except ValueError:
                    continue
            
            for file in list(lesson.lessonFiles):
                if file.lessonFileID in removeIDs:
                    filesToDelete.append(file.lessonFilePath)
                    session.delete(file)
            
            saveLessonFiles(newFiles, lesson.lessonID, section.sectionID, session)
        else:
            return render_template('LessonForm.html', form=form, pageTitle='Edit Lesson', course=course, lesson=lesson, section=section, teacher=teacher)
        
    for path in filesToDelete:
        if path and os.path.isfile(path):
            os.remove(path)
    
    return redirect(url_for('lessonFeedT', sectionID=section.sectionID, teacherID=teacherID))

# Delete lesson
@app.route('/Lesson/Delete/<int:lessonID>/<int:teacherID>', methods=['POST'])
@role_required("teacher")
def deleteLesson(lessonID, teacherID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacher has access to lesson, abort with forbidden request if not
    if not teacherCanAccessLesson(current_user.userID, lessonID):
        abort(403)
    
    
    filesToDelete = []

    with SessionSGO.begin() as session:
        lesson = session.get(Lesson, lessonID)

        if lesson is None:
            abort(404)
        
        sectionID = lesson.sectionID
        
        # Collect file paths
        for file in lesson.lessonFiles:
            filesToDelete.append(file.lessonFilePath)

        # Delete the lesson record (cascade handles file records)
        session.delete(lesson)

    # Delete the files
    for path in filesToDelete:
        if path and os.path.isfile(path):
            try:
                os.remove(path)
            except OSError:
                app.logger.exception("Could not delete lesson attachment: %s", path)

    return redirect(url_for('lessonFeedT', sectionID=sectionID, teacherID=teacherID))


# ----- ASSIGNMENTS ------------------------------------------------------------------------------------- ##
# Create assignment
@app.route('/Assignment/Create/<int:sectionID>/<int:teacherID>', methods=['GET', 'POST'])
@role_required("teacher")
def createAssignment(sectionID, teacherID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacherID has access to this section, abort with forbidden request if not
    if not teacherIsAssignedSection(current_user.userID, sectionID):
        abort(403)
    
    
    form = AssignmentForm()
    course = getCourseBySectionID(sectionID)
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)

    if form.validate_on_submit():
        fileError = validateFilesAllowNone(form.assignmentFiles.data or [])

        if fileError:
            form.assignmentFiles.errors.append(fileError)

            return render_template('AssignmentForm.html', form=form, pageTitle='Create Assignment', course=course, section=section, teacher=teacher)
        
        with SessionSGO.begin() as session:
            newAssignment = Assignment(sectionID=sectionID, title=form.title.data, textContent=form.textContent.data, pointValue=form.pointValue.data, dueDate=form.dueDate.data)

            session.add(newAssignment)
            session.flush()  # Generate the new assignmentID

            saveAssignmentFiles(form.assignmentFiles.data or [], newAssignment.assignmentID, sectionID, session)

        return redirect(url_for('assignmentFeedT', sectionID=sectionID, teacherID=teacherID))

    return render_template('AssignmentForm.html', form=form, pageTitle='Create Assignment', course=course, section=section, teacher=teacher)

# Edit assignment
@app.route('/Assignment/Edit/<int:assignmentID>/<int:teacherID>', methods=['GET', 'POST'])
@role_required("teacher")
def editAssignment(assignmentID, teacherID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacher has access to assignment, abort with forbidden request if not
    if not teacherCanAccessAssignment(current_user.userID, assignmentID):
        abort(403)
    
    
    section = getSectionByAssignmentID(assignmentID)
    course = getCourseBySectionID(section.sectionID)
    teacher = getTeacherByID(teacherID)
    
    filesToDelete = []
    
    with SessionSGO.begin() as session:
        assignment = session.get(Assignment, assignmentID)

        if assignment is None:
            abort(404)

        form = AssignmentForm()

        if request.method == 'GET':
            form.title.data = assignment.title
            form.textContent.data = assignment.textContent
            form.pointValue.data = assignment.pointValue
            form.dueDate.data = assignment.dueDate

        if form.validate_on_submit():
            newFiles = [f for f in (form.assignmentFiles.data or []) if f and f.filename]
            
            fileError = validateFilesAllowNone(newFiles)

            if fileError:
                form.assignmentFiles.errors.append(fileError)

                return render_template('AssignmentForm.html', form=form, pageTitle='Edit Assignment', course=course, assignment=assignment, section=section, teacher=teacher)
            
            assignment.title = form.title.data
            assignment.textContent = form.textContent.data
            assignment.pointValue = form.pointValue.data
            assignment.dueDate = form.dueDate.data
            
            removeIDs = set()
            for value in request.form.getlist('remove_file_ids'):
                try:
                    removeIDs.add(int(value))
                except ValueError:
                    continue
            
            for file in list(assignment.assignmentFiles):
                if file.assignmentFileID in removeIDs:
                    filesToDelete.append(file.assignmentFilePath)
                    session.delete(file)
            
            saveAssignmentFiles(newFiles, assignment.assignmentID, section.sectionID, session)
        else:
            return render_template('AssignmentForm.html', form=form, pageTitle='Edit Assignment', course=course, assignment=assignment, section=section, teacher=teacher)
        
    for path in filesToDelete:
        if path and os.path.isfile(path):
            os.remove(path)
    
    return redirect(url_for('assignmentFeedT', sectionID=section.sectionID, teacherID=teacherID))

# Delete assignment
@app.route('/Assignment/Delete/<int:assignmentID>/<int:teacherID>', methods=['POST'])
@role_required("teacher")
def deleteAssignment(assignmentID, teacherID):
    # AUTH: confirm logged in teacherID matches url teacherID, abort with forbidden request if not
    if teacherID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in teacher has access to assignment, abort with forbidden request if not
    if not teacherCanAccessAssignment(current_user.userID, assignmentID):
        abort(403)
    
    
    filesToDelete = []

    with SessionSGO.begin() as session:
        assignment = session.get(Assignment, assignmentID)

        if assignment is None:
            abort(404)

        sectionID = assignment.sectionID

        # Collect file paths
        for file in assignment.assignmentFiles:
            filesToDelete.append(file.assignmentFilePath)
        
        for submission in assignment.submissions:
            for file in submission.submissionFiles:
                filesToDelete.append(file.submissionFilePath)

        # Delete the assignment record (cascade handles file records)
        session.delete(assignment)

    # Delete the files
    for path in filesToDelete:
        if path and os.path.isfile(path):
            try:
                os.remove(path)
            except OSError:
                app.logger.exception("Could not delete assignment attachment: %s", path)

    return redirect(url_for('assignmentFeedT', sectionID=sectionID, teacherID=teacherID))



# ----- SUBMISSION --------------------------------------------------------------------------------------- ##
# Create submission
@app.route('/Submission/Create/<int:sectionID>/<int:assignmentID>/<int:studentID>', methods=['GET', 'POST'])
@role_required("student")
def createSubmission(sectionID, assignmentID, studentID):
    # AUTH: confirm logged in studentID matches url studentID, abort with forbidden request if not
    if studentID != current_user.userID:
        abort(403)
    
    # AUTH: confirm logged in studentID has access to this section, abort with forbidden request if not
    if not studentIsEnrolledInSection(current_user.userID, sectionID):
        abort(403)
    
    # AUTH: confirm assignment belongs to section, abort with forbidden request if not
    if not assignmentBelongsToSection(assignmentID, sectionID):
        abort(403)
    
    
    form = SubmissionForm()
    section = getSectionByID(sectionID)
    assignment = getAssignmentByID(assignmentID);
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)

    if form.validate_on_submit():
        fileError = validateSubmissionFiles(form.submissionFiles.data or [])

        if fileError:
            form.submissionFiles.errors.append(fileError)

            return render_template('SubmissionForm.html', form=form, course=course, section=section, assignment=assignment, student=student)
        
        with SessionSGO.begin() as session:
            newSubmission = Submission(assignmentID=assignmentID, studentID=studentID, dateSubmitted=datetime.now()) # grade can be null/unassigned initially

            session.add(newSubmission)
            session.flush()  # Generate the new submissionID

            saveSubmissionFiles(form.submissionFiles.data or [], newSubmission.submissionID, assignmentID, session)

        return redirect(url_for('assignmentFeed', sectionID=sectionID, studentID=studentID))

    return render_template('SubmissionForm.html', form=form, course=course, section=section, assignment=assignment, student=student)







## ---------------------------- FILES ----------------------- ##

# File upload 'too big'
@app.errorhandler(413)
def requestEntityTooLarge(error):
    flash("Upload too large. The total limit is 25 MB.", "error")
    return redirect(request.referrer or url_for('home'))

# not found redirect to referrer or home
@app.errorhandler(404)
def pageNotFound(error):
    flash("The requested page or attachment could not be found.", "error")
    return redirect(request.referrer or url_for('home'))

# not authorized redirect to home
@app.errorhandler(403)
def accessForbidden(error):
    flash("You are not authorized to access the requested page or attachment.", "error")
    return redirect(url_for('home'))



## ----- DOWNLOADS --------------------------------- ##
# Download Lesson File
@app.route('/LessonFile/<int:lessonFileID>/Download')
@login_required
def downloadLessonFile(lessonFileID):
    # AUTH: confirm logged in user has access to the lesson that this file is attached to, abort with forbidden request if not
    if current_user.role == "student":
        if not studentCanAccessLessonFile(current_user.userID, lessonFileID):
            abort(403)
    else:
        if not teacherCanAccessLessonFile(current_user.userID, lessonFileID):
            abort(403)
    
    
    lessonFile = getLessonFileByID(lessonFileID)

    if lessonFile is None:
        abort(404)
    
    return send_file(lessonFile.lessonFilePath, as_attachment=True, download_name=lessonFile.originalName)

# Download Assignment File
@app.route('/AssignmentFile/<int:assignmentFileID>/Download')
@login_required
def downloadAssignmentFile(assignmentFileID):
    # AUTH: confirm logged in user has access to the assignment that this file is attached to, abort with forbidden request if not
    if current_user.role == "student":
        if not studentCanAccessAssignmentFile(current_user.userID, assignmentFileID):
            abort(403)
    else:
        if not teacherCanAccessAssignmentFile(current_user.userID, assignmentFileID):
            abort(403)
    
    
    assignmentFile = getAssignmentFileByID(assignmentFileID)

    if assignmentFile is None:
        abort(404)
    
    return send_file(assignmentFile.assignmentFilePath, as_attachment=True, download_name=assignmentFile.originalName)


# Download Submission File
@app.route('/SubmissionFile/<int:submissionFileID>/Download')
@login_required
def downloadSubmissionFile(submissionFileID):
    # AUTH: confirm logged in user has access to the submission that this file is attached to, abort with forbidden request if not
    if current_user.role == "student":
        if not studentCanAccessSubmissionFile(current_user.userID, submissionFileID):
            abort(403)
    else:
        if not teacherCanAccessSubmissionFile(current_user.userID, submissionFileID):
            abort(403)
    
    
    submissionFile = getSubmissionFileByID(submissionFileID)

    if submissionFile is None:
        abort(404)
    
    return send_file(submissionFile.submissionFilePath, as_attachment=True, download_name=submissionFile.originalName)






## ----- File System Functions -----------------------##

# Save LessonFiles
def saveLessonFiles(files, lessonID, sectionID, session):
    savedPaths = []
    
    try:
        for file in files:
            if not file or not file.filename:
                continue

            originalName = secure_filename(file.filename)

            if not originalName:
                continue

            storedName = f"{uuid.uuid4().hex}_{originalName}"

            filePath = os.path.join(LESSON_FOLDER, str(sectionID), str(lessonID), storedName)
            os.makedirs(os.path.join(LESSON_FOLDER, str(sectionID), str(lessonID)), exist_ok=True)

            file.save(filePath)
            savedPaths.append(filePath)

            session.add(LessonFile(lessonID=lessonID, originalName=originalName, storedName=storedName, lessonFilePath=filePath))
        
        return savedPaths
    
    except Exception:
        for filePath in savedPaths:
            if os.path.exists(filePath):
                os.remove(filePath)
        
        raise

# Validate file extension
def validateFilesAllowNone(files):
    for file in files:
        if not file or not file.filename:
            continue

        filename = secure_filename(file.filename)
        if not filename or '.' not in filename:
            return f"'{file.filename}' has an invalid filename."
        
        
        file.seek(0, 2)
        fileSize = file.tell()
        file.seek(0)

        if fileSize > MAX_FILE_SIZE:
            return f"'{filename}' exceeds the 10 MB per-file limit."
        
        
        extension = filename.rsplit('.', 1)[1].lower()
        if extension not in ALLOWED_EXTENSIONS:
            return (f"'{filename}' is not an allowed file type. Please upload a supported document.")

    return None



# Validate submission file extension
def validateSubmissionFiles(files):
    for file in files:
        if not file or not file.filename:
            return "Please upload at least 1 supported file."

        filename = secure_filename(file.filename)
        if not filename or '.' not in filename:
            return f"'{file.filename}' has an invalid filename."
        
        
        file.seek(0, 2)
        fileSize = file.tell()
        file.seek(0)

        if fileSize > MAX_FILE_SIZE:
            return f"'{filename}' exceeds the 10 MB per-file limit."
        
        
        extension = filename.rsplit('.', 1)[1].lower()
        if extension not in ALLOWED_EXTENSIONS:
            return (f"'{filename}' is not an allowed file type. Please upload a supported document.")

    return None

# Save AssignmentFiles
def saveAssignmentFiles(files, assignmentID, sectionID, session):
    savedPaths = []
    
    try:
        for file in files:
            if not file or not file.filename:
                continue

            originalName = secure_filename(file.filename)

            if not originalName:
                continue

            storedName = f"{uuid.uuid4().hex}_{originalName}"

            filePath = os.path.join(ASSIGNMENT_FOLDER, str(sectionID), str(assignmentID), storedName)
            os.makedirs(os.path.join(ASSIGNMENT_FOLDER, str(sectionID), str(assignmentID)), exist_ok=True)

            file.save(filePath)
            savedPaths.append(filePath)

            session.add(AssignmentFile(assignmentID=assignmentID, originalName=originalName, storedName=storedName, assignmentFilePath=filePath))
        
        return savedPaths
    
    except Exception:
        for filePath in savedPaths:
            if os.path.exists(filePath):
                os.remove(filePath)
        
        raise

# Save SubmissionFiles
def saveSubmissionFiles(files, submissionID, assignmentID, session):
    savedPaths = []
    
    try:
        for file in files:
            if not file or not file.filename:
                continue

            originalName = secure_filename(file.filename)

            if not originalName:
                continue

            storedName = f"{uuid.uuid4().hex}_{originalName}"

            filePath = os.path.join(SUBMISSION_FOLDER, str(assignmentID), str(submissionID), storedName)
            os.makedirs(os.path.join(SUBMISSION_FOLDER, str(assignmentID), str(submissionID)), exist_ok=True)

            file.save(filePath)
            savedPaths.append(filePath)

            session.add(SubmissionFile(submissionID=submissionID, originalName=originalName, storedName=storedName, submissionFilePath=filePath))
        return savedPaths
    
    except Exception:
        for filePath in savedPaths:
            if os.path.exists(filePath):
                os.remove(filePath)
        
        raise

if __name__ == '__main__':
    app.run(debug=True)