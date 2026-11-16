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
from backend_helpers import (
    prepareGradebookList, 
    validateFilesAllowNone, 
    validateSubmissionFiles, 
    saveLessonFiles, 
    saveAssignmentFiles, 
    saveSubmissionFiles)
from auth_helpers import (
    StudyGOUser,
    role_required,
    handleLogin,
    teacherIsAssignedSection,
    studentIsEnrolledInSection,
    lessonBelongsToSection,
    assignmentBelongsToSection,
    submissionBelongsToStudent,
    teacherCanAccessLesson,
    teacherCanAccessAssignment,
    teacherCanAccessLessonFile,
    teacherCanAccessAssignmentFile,
    teacherCanAccessSubmissionFile,
    studentCanAccessLessonFile,
    studentCanAccessAssignmentFile,
    studentCanAccessSubmissionFile,
    studentHasGradeForAssignment)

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
login_manager.login_message = "Please log in to access this page."
login_manager.login_message_category = "error"


## Page Routes ##

# Current Home Page: index.html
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
        return render_template('index.html')

## ------------------------- Authentication --------------------- ##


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


# make logout form available to all templates
@app.context_processor
def injectLogoutForm():
    return {"logout_form": LogoutForm()}


@app.route("/logout", methods=["GET", "POST"])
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
        # Get sections where student is enrolled in, sorted by courseID and sectionID
        sections = session.scalars(select(CourseSection).join(Enrollment).where(Enrollment.studentID == studentID)
                                    .order_by(CourseSection.courseID.asc(), CourseSection.sectionID.asc())).all()

        # Render Course feed template for student
        return render_template('student/CourseFeed.html', student=student, sections=sections)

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
        # Get sections in which teacher teaches, sorted by courseID and sectionID
        sections = session.scalars(select(CourseSection).join(SectionTeacher).where(SectionTeacher.teacherID == teacherID)
                                    .order_by(CourseSection.courseID.asc(), CourseSection.sectionID.asc())).all()

        # Render Course feed template for teacher
        return render_template('teacher/CourseFeedT.html', teacher=teacher, sections=sections)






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
    
    return render_template('student/LessonFeed.html', course=course, section=section, student=student, lessons=lessons)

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
    
    return render_template('teacher/LessonFeedT.html', course=course, section=section, teacher=teacher, lessons=lessons)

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
    
    # Get corresponding section, lesson, lesson files, student, and course
    section = getSectionByID(sectionID)
    lesson = getLessonByID(lessonID)
    lessonFiles = getLessonFilesByLessonID(lessonID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('student/LessonView.html', course=course, section=section, student=student, lesson=lesson, lessonFiles=lessonFiles)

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
    
    # Get corresponding section, lesson, lesson files, teacher, and course
    section = getSectionByID(sectionID)
    lesson = getLessonByID(lessonID)
    lessonFiles = getLessonFilesByLessonID(lessonID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('teacher/LessonViewT.html', course=course, section=section, teacher=teacher, lesson=lesson, lessonFiles=lessonFiles)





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
    return render_template('student/AssignmentFeed.html', course=course, section=section, student=student, assignments=assignments)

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
    
    return render_template('teacher/AssignmentFeedT.html', course=course, section=section, teacher=teacher, assignments=assignments)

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
        # get gradedSubmission if it exists
        gradedSubmission = session.scalars(select(Submission).where(Submission.studentID == studentID, Submission.assignmentID == assignmentID, 
                                                                    Submission.grade != None)).one_or_none()
        
        # get submissions except for gradedSubmission (if it exists)
        if gradedSubmission:
            submissions = session.scalars(select(Submission).where(Submission.studentID == studentID, Submission.assignmentID == assignmentID, 
                                                                    Submission.submissionID != gradedSubmission.submissionID).order_by(Submission.dateSubmitted.desc())).all()
        else:
            submissions = session.scalars(select(Submission).where(Submission.studentID == studentID, Submission.assignmentID == assignmentID,).order_by(Submission.dateSubmitted.desc())).all()
            
        return render_template('student/AssignmentView.html', course=course, section=section, student=student, assignment=assignment, assignmentFiles=assignmentFiles, gradedSubmission=gradedSubmission, submissions=submissions)   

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
    
    return render_template('teacher/AssignmentViewT.html', course=course, section=section, teacher=teacher, assignment=assignment, assignmentFiles=assignmentFiles)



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
    
    return render_template('student/GradebookFeed.html', course=course, section=section, student=student, gradebook=gradebook, now=datetime.now())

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
    
    return render_template('teacher/GradebookList.html', course=course, section=section, teacher=teacher, students=students)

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
    
    return render_template('teacher/GradebookFeedT.html', course=course, section=section, teacher=teacher, student=student, gradebook=gradebook, now=datetime.now())
    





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
    

    return render_template('teacher/SubmissionFeedT1.html', course=course, section=section, teacher=teacher, assignments=assignments)

# Submission Feed Teacher part 2
# List all students who made submission for assignment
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
    
    # Get all submissions from each student sorted by date submitted in descending order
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

    return render_template('teacher/SubmissionFeedT2.html', course=course, section=section, teacher=teacher, students=students, assignment=assignment, submissions=submissions)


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
        
        # Fill in text boxes on the page with data if the submission has grade and or feedback
        if request.method == 'GET':
            form.grade.data = submission.grade
            form.feedback.data = submission.feedback
        
        # When valid form is submitted
        if form.validate_on_submit():
            submission.grade = form.grade.data
            submission.feedback = form.feedback.data
        else:
            return render_template('forms/SetGradeT.html', form=form, submission=submission, assignment = assignment, course=course, section=section, teacher=teacher, submissionFiles=submissionFiles)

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

    # When valid form is submitted
    if form.validate_on_submit():
        # Validate file name, size, extension
        fileError = validateFilesAllowNone(form.lessonFiles.data or [])

        if fileError:
            form.lessonFiles.errors.append(fileError)

            return render_template('forms/LessonForm.html', form=form, pageTitle='Create Lesson', course=course, section=section, teacher=teacher)
        
        with SessionSGO.begin() as session:
            newLesson = Lesson(sectionID=sectionID, title=form.title.data, textContent=form.textContent.data)

            session.add(newLesson)
            session.flush()  # Generate the new lessonID

            saveLessonFiles(form.lessonFiles.data or [], newLesson.lessonID, sectionID, session)

        return redirect(url_for('lessonFeedT', sectionID=sectionID, teacherID=teacherID))

    return render_template('forms/LessonForm.html', form=form, pageTitle='Create Lesson', course=course, section=section, teacher=teacher)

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

        # Fill in text boxes with pre-existing data about lesson
        if request.method == 'GET':
            form.title.data = lesson.title
            form.textContent.data = lesson.textContent

        # When valid form is submitted
        if form.validate_on_submit():
            newFiles = [f for f in (form.lessonFiles.data or []) if f and f.filename]
            
            # Validate file name, size, extension
            fileError = validateFilesAllowNone(newFiles)

            if fileError:
                form.lessonFiles.errors.append(fileError)

                return render_template('forms/LessonForm.html', form=form, pageTitle='Edit Lesson', course=course, lesson=lesson, section=section, teacher=teacher)
            
            lesson.title = form.title.data
            lesson.textContent = form.textContent.data
            
            # Gather IDs of attachment files marked to be removed in the form
            removeIDs = set()
            for value in request.form.getlist('remove_file_ids'):
                try:
                    removeIDs.add(int(value))
                except ValueError:
                    continue
            
            # Gather paths of attachment files to be deleted
            for file in list(lesson.lessonFiles):
                if file.lessonFileID in removeIDs:
                    filesToDelete.append(file.lessonFilePath)
                    session.delete(file)
            
            # Save attached files
            saveLessonFiles(newFiles, lesson.lessonID, section.sectionID, session)
        else:
            return render_template('forms/LessonForm.html', form=form, pageTitle='Edit Lesson', course=course, lesson=lesson, section=section, teacher=teacher)
       
    # Delete paths of attachment files that needs to be deleted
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

    # Delete lesson attached files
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

    # When valid form is submitted
    if form.validate_on_submit():
        # Validate file name, size, extension
        fileError = validateFilesAllowNone(form.assignmentFiles.data or [])

        if fileError:
            form.assignmentFiles.errors.append(fileError)

            return render_template('forms/AssignmentForm.html', form=form, pageTitle='Create Assignment', course=course, section=section, teacher=teacher)
        
        with SessionSGO.begin() as session:
            newAssignment = Assignment(sectionID=sectionID, title=form.title.data, textContent=form.textContent.data, pointValue=form.pointValue.data, dueDate=form.dueDate.data)

            session.add(newAssignment)
            session.flush()  # Generate the new assignmentID

            saveAssignmentFiles(form.assignmentFiles.data or [], newAssignment.assignmentID, sectionID, session)

        return redirect(url_for('assignmentFeedT', sectionID=sectionID, teacherID=teacherID))

    return render_template('forms/AssignmentForm.html', form=form, pageTitle='Create Assignment', course=course, section=section, teacher=teacher)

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

        # Fill form text boxes with pre-existing assignment data
        if request.method == 'GET':
            form.title.data = assignment.title
            form.textContent.data = assignment.textContent
            form.pointValue.data = assignment.pointValue
            form.dueDate.data = assignment.dueDate

        # When valid form is submitted
        if form.validate_on_submit():
            newFiles = [f for f in (form.assignmentFiles.data or []) if f and f.filename]
            
            # Validate file name, size, extension
            fileError = validateFilesAllowNone(newFiles)

            if fileError:
                form.assignmentFiles.errors.append(fileError)

                return render_template('forms/AssignmentForm.html', form=form, pageTitle='Edit Assignment', course=course, assignment=assignment, section=section, teacher=teacher)
            
            # Set assignment fields from form
            assignment.title = form.title.data
            assignment.textContent = form.textContent.data
            assignment.pointValue = form.pointValue.data
            assignment.dueDate = form.dueDate.data
            
            # Gather IDs of attachment files marked to be removed in the form
            removeIDs = set()
            for value in request.form.getlist('remove_file_ids'):
                try:
                    removeIDs.add(int(value))
                except ValueError:
                    continue
            
            # Gather paths of attachment files to be deleted
            for file in list(assignment.assignmentFiles):
                if file.assignmentFileID in removeIDs:
                    filesToDelete.append(file.assignmentFilePath)
                    session.delete(file)
            
            saveAssignmentFiles(newFiles, assignment.assignmentID, section.sectionID, session)
        else:
            return render_template('forms/AssignmentForm.html', form=form, pageTitle='Edit Assignment', course=course, assignment=assignment, section=section, teacher=teacher)
       
    # Delete paths of attachment files that needs to be deleted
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

    # Delete assignment attached files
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
    
    # AUTH: confirm logged in studentID doesn't already have graded submission for assignment, force them back to assignmentView if so
    if studentHasGradeForAssignment(studentID, assignmentID):
        flash("A submission for this assignment has already been graded.", "error")
        return redirect(url_for('assignmentView', sectionID=sectionID, studentID=studentID, assignmentID=assignmentID))
    
    form = SubmissionForm()
    section = getSectionByID(sectionID)
    assignment = getAssignmentByID(assignmentID);
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)

    # When valid form is submitted
    if form.validate_on_submit():
        fileError = validateSubmissionFiles(form.submissionFiles.data or [])

        if fileError:
            form.submissionFiles.errors.append(fileError)

            return render_template('forms/SubmissionForm.html', form=form, course=course, section=section, assignment=assignment, student=student)
        
        with SessionSGO.begin() as session:
            newSubmission = Submission(assignmentID=assignmentID, studentID=studentID, dateSubmitted=datetime.now()) # grade can be null/unassigned initially

            session.add(newSubmission)
            session.flush()  # Generate the new submissionID

            saveSubmissionFiles(form.submissionFiles.data or [], newSubmission.submissionID, assignmentID, session)

        return redirect(url_for('assignmentFeed', sectionID=sectionID, studentID=studentID))

    return render_template('forms/SubmissionForm.html', form=form, course=course, section=section, assignment=assignment, student=student)







## ---------------------------- ERRORS ----------------------- ##

# File upload 'too big' redirect to referrer or home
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
    
# bad request redirect to home
@app.errorhandler(400)
def badRequest(error):
    flash("The requested action could not be completed.", "error")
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

if __name__ == '__main__':
    app.run(debug=True)