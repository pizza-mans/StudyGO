from SGO_db_INIT import SessionSGO, Student, Teacher, Course, CourseSection, Enrollment, SectionTeacher, Lesson, LessonFile, Assignment, AssignmentFile, Submission, SubmissionFile
from flask import Flask, render_template, url_for, request, abort, redirect, send_from_directory, flash
from SGO_queries import *
from SGO_forms import *
import os
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
from sqlalchemy import select, func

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


## Page Routes ##

# Current Home Page: Course Feed
@app.route('/')
def home():
    sectionID = studentID = teacherID = 1

    return render_template('Login.html')



## ------------------------- VIEW PAGES ------------------------- ##
@app.route('/CourseFeed/<int:studentID>')
def courseFeed(studentID):
    # page should have
    # Course Name
    # Course Section
    # Link to that particular section
    student = getStudentByID(studentID)

    # Get all enrollments student is enrolled in
    # enrollmentID    studentID    sectionID
    enrollments = getEnrollmentsByStudentID(studentID)

    # Single course
    # {courseID: ('course name', 'course section', 'sectionID for link to LessonFeed', 'courseDescription')}
    courses = {}
    for eachEnrollment in enrollments:
        # Get course name for particular sectionID
        with SessionSGO.begin() as session:
            # Find courseID with given sectionID
            course = getCourseBySectionID(eachEnrollment.sectionID)
            # Course name
            courseName = getCourseBySectionID(eachEnrollment.sectionID).name
            # Course section
            courseSection = (session.execute(select(CourseSection.sectionNumber).where(CourseSection.courseID == course.courseID))).scalar()
            # Course description
            courseDescription = course.description

            courses.update({course.courseID: (courseName, courseSection, eachEnrollment.sectionID, courseDescription)})
    return render_template('CourseFeed.html', student=student, courses=courses)

@app.route('/CourseFeedT/<int:teacherID>')
def courseFeedT(teacherID):
    # page should have
    # Course Name
    # Course Section
    # Link to that particular section
    teacher = getTeacherByID(teacherID)
    # student = getStudentByID(studentID)

    # Get all section IDs that teacher teaches in
    # teacherID    sectionID
    sectionIDs = getSectionsByTeacherID(teacherID)

    # Single course
    # {courseID: ('course name', 'course section', 'sectionID for link to LessonFeed', 'courseDescription')}
    courses = {}
    for eachSection in sectionIDs:
        # Get course name for particular sectionID
        with SessionSGO.begin() as session:
            # Find courseID with given sectionID
            course = getCourseBySectionID(eachSection)
            # Course name
            courseName = getCourseBySectionID(eachSection).name
            # Course section
            courseSection = (session.execute(select(CourseSection.sectionNumber).where(CourseSection.courseID == course.courseID))).scalar()
            # Course description
            courseDescription = course.description

            courses.update({course.courseID: (courseName, courseSection, eachSection, courseDescription)})
    return render_template('CourseFeedT.html', teacher=teacher, courses=courses)






## ------LESSONS ------------------------------------------------ ##

# Lesson Feed Student View
@app.route('/LessonFeed/<int:sectionID>/<int:studentID>')
def lessonFeed(sectionID, studentID):
    # Get lessons, section, student and course from SGO.db
    lessons = getLessonsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('LessonFeed.html', course=course, section=section, student=student, lessons=lessons)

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
    lessonFiles = getLessonFilesByLessonID(lessonID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('LessonView.html', course=course, section=section, student=student, lesson=lesson, lessonFiles=lessonFiles)

# Lesson View Teacher View
@app.route('/LessonViewT/<int:sectionID>/<int:teacherID>/<int:lessonID>')
def lessonViewT(sectionID, teacherID, lessonID):
    section = getSectionByID(sectionID)
    lesson = getLessonByID(lessonID)
    lessonFiles = getLessonFilesByLessonID(lessonID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('LessonViewT.html', course=course, section=section, teacher=teacher, lesson=lesson, lessonFiles=lessonFiles)





## ------ ASSIGNMENTS --------------------------------------------- ##
# Assignment Feed Student View
@app.route('/AssignmentFeed/<int:sectionID>/<int:studentID>')
def assignmentFeed(sectionID, studentID):
    # Get assignments, section, student and course from SGO.db
    assignments = getAssignmentsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    return render_template('AssignmentFeed.html', course=course, section=section, student=student, assignments=assignments)

# Assignment Feed Teacher View
@app.route('/AssignmentFeedT/<int:sectionID>/<int:teacherID>')
def assignmentFeedT(sectionID, teacherID):
    # Get assignments, section, teacher and course from SGO.db
    assignments = getAssignmentsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('AssignmentFeedT.html', course=course, section=section, teacher=teacher, assignments=assignments)

# Assignment View Student View
@app.route('/AssignmentView/<int:sectionID>/<int:studentID>/<int:assignmentID>')
def assignmentView(sectionID, studentID, assignmentID):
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
def assignmentViewT(sectionID, teacherID, assignmentID):
    section = getSectionByID(sectionID)
    assignment = getAssignmentByID(assignmentID)
    assignmentFiles = getAssignmentFilesByAssignmentID(assignmentID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('AssignmentViewT.html', course=course, section=section, teacher=teacher, assignment=assignment, assignmentFiles=assignmentFiles)



# ------- GRADEBOOK ---------------------------------------------- ##

# Gradebook Feed Student View
@app.route('/GradebookFeed/<int:sectionID>/<int:studentID>')
def gradebookFeed(sectionID, studentID):
    # Get all assignments
    assignments = getAssignmentsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    
    # Get all submissions that student has as objects of class
    submissions = getSubmissionsByStudentID(studentID)
    
    #
    # { assignmentID : (assignment, submission) }
    #
    # newSubmission = Submission(assignmentID=assignmentID, studentID=studentID, dateSubmitted=None, grade=0)
    #
    #
    #



    # 3 cases:
    # 1 - Student didn't submit anything at all for any assignment
    # 2 - Student made submissions for all assignments
    # 3 - Student submit something for one assignment, and nothing for another

    allAssignmentIDs1 = []
    for eachAssignment in assignments:
        allAssignmentIDs1.append(eachAssignment.assignmentID)
    # Get all submission assignment IDs
    allSubmissionAssignmentIDs2 = []
    for eachSubmission in submissions:
        allSubmissionAssignmentIDs2.append(eachSubmission.assignmentID)

    # 1 case:
    # If there are no submissions at all
    if len(submissions) == 0:
        # Create record for each assignment with an empty grade
        gradebook = {}
        for eachAssignment in assignments:
            # If due date passed
            if eachAssignment.dueDate < datetime.now():
                grade = 0
                gradebook.update({eachAssignment.assignmentID: (eachAssignment, Submission(assignmentID=eachAssignment.assignmentID, studentID=studentID, dateSubmitted=None, grade=grade))})
            # If not
            else:
                # Show that it is not submitted but the grade is not 0
                # gradeRecordsNoSubmissions.update({eachAssignment.assignmentID: (eachAssignment, "Not submitted", "Not submitted")})
                gradebook.update({eachAssignment.assignmentID: (eachAssignment, Submission(assignmentID=eachAssignment.assignmentID, studentID=studentID, dateSubmitted=None, grade=None))})

        return render_template('GradebookFeed.html', course=course, section=section, student=student, assignments=assignments, gradebook=gradebook)

    # 2 case:
    # If there are submissions for all assignments
    elif len(assignments) == len(list(set(allSubmissionAssignmentIDs2))):
        #Get all assignment IDs
        allAssignmentIDs = []
        for eachAssignment in assignments:
            allAssignmentIDs.append(eachAssignment.assignmentID)

         # Get all submission IDs
        allSubmissionIDs = []
        for eachSubmission in submissions:
            allSubmissionIDs.append(eachSubmission.submissionID)

        # Create assignment = submission pair, or grade record

        gradebook = {}
        with SessionSGO.begin() as session:
            for eachAssignment in assignments:
                submission = (session.execute(select(Submission).where(Submission.assignmentID == eachAssignment.assignmentID).where(Submission.studentID == studentID).order_by(Submission.dateSubmitted.desc()))).scalars().first()
                if submission is None:
                    pass
                else:
                    gradebook.update({eachAssignment.assignmentID: (eachAssignment, submission)})
        
            session.expunge_all()

        # !!! If  teacher didn't grade anything and didn't leave feedback - there will be None grade and None feedback in column !!!! 
        # Needed to implement clear indication that teacher didn't grade the submission
        return render_template('GradebookFeed.html', course=course, section=section, student=student, assignments=assignments, gradebook=gradebook)

    # 3 case:
    # If student made submission for some assignments, not for all
    else:
        #Get all assignment IDs
        allAssignmentIDs = []
        for eachAssignment in assignments:
            allAssignmentIDs.append(eachAssignment.assignmentID)

         # Get all submission IDs
        allSubmissionIDs = []
        for eachSubmission in submissions:
            allSubmissionIDs.append(eachSubmission.submissionID)


        # One part - gradeRecords
        # Create assignment = submission pair, or grade record
        gradeWithSubmission = {}
        with SessionSGO.begin() as session:
            for eachAssignment in assignments:
                submission = (session.execute(select(Submission).where(Submission.assignmentID == eachAssignment.assignmentID).where(Submission.studentID == studentID).order_by(Submission.dateSubmitted.desc()))).scalars().first()
                if submission is None:
                    pass
                else:
                    gradeWithSubmission.update({eachAssignment.assignmentID: (eachAssignment, submission)})

            session.expunge_all()

        # Another part - gradeRecords where there are no submission
        gradeWithoutSubmission = {}
        for eachAssignment in assignments:
            foundFlag = False
            # Search for submission for assignment
            for eachSubmission in submissions:
                if eachAssignment.assignmentID == eachSubmission.assignmentID:
                    foundFlag = True

            # If didn't find any submission for the assignment
            if foundFlag == False:
                if eachAssignment.dueDate < datetime.now():
                    grade = 0
                    gradeWithoutSubmission.update({eachAssignment.assignmentID: (eachAssignment, Submission(assignmentID=eachAssignment.assignmentID, studentID=studentID, dateSubmitted=None, grade=grade))})
                else:
                    # Show that it is not submitted but the grade is not 0
                    # gradeRecordsWithoutSubmission.update({eachAssignment.assignmentID: (eachAssignment, "Not submitted", "Not submitted")})
                    gradeWithoutSubmission.update({eachAssignment.assignmentID: (eachAssignment, Submission(assignmentID=eachAssignment.assignmentID, studentID=studentID, dateSubmitted=None, grade=None))})
        
        if len(gradeWithoutSubmission) > 0:
            return render_template('GradebookFeed.html', course=course, section=section, student=student, assignments=assignments, gradeWithSubmission=gradeWithSubmission, gradeWithoutSubmission=gradeWithoutSubmission)
        else:
            return render_template('GradebookFeed.html', course=course, section=section, student=student, assignments=assignments, gradeWithSubmission=gradeWithSubmission, gradeWithoutSubmission=gradeWithoutSubmission)

# Gradebook List Teacher View
@app.route('/GradebookList/<int:sectionID>/<int:teacherID>')
def gradebookListT(sectionID, teacherID):
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    # Get all students in section
    students = getStudentsBySectionID(sectionID)



    return render_template('GradebookList.html', course=course, section=section, teacher=teacher, students=students)

# Gradebook Feed Teacher View
@app.route('/GradebookFeedT/<int:sectionID>/<int:teacherID>/<int:studentID>')
def gradebookFeedT(sectionID, teacherID, studentID):
    # Get all assignments
    assignments = getAssignmentsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    student = getStudentByID(studentID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    # Get all submissions that student has as objects of class
    submissions = getSubmissionsByStudentID(studentID)
    
    #
    # { assignmentID : (assignment, submission) }
    #
    # newSubmission = Submission(assignmentID=assignmentID, studentID=studentID, dateSubmitted=None, grade=0)
    #
    #
    #



    # 3 cases:
    # 1 - Student didn't submit anything at all for any assignment
    # 2 - Student made submissions for all assignments
    # 3 - Student submit something for one assignment, and nothing for another

    allAssignmentIDs1 = []
    for eachAssignment in assignments:
        allAssignmentIDs1.append(eachAssignment.assignmentID)
    # Get all submission assignment IDs
    allSubmissionAssignmentIDs2 = []
    for eachSubmission in submissions:
        allSubmissionAssignmentIDs2.append(eachSubmission.assignmentID)

    # 1 case:
    # If there are no submissions at all
    if len(submissions) == 0:
        # Create record for each assignment with an empty grade
        gradebook = {}
        for eachAssignment in assignments:
            # If due date passed
            if eachAssignment.dueDate < datetime.now():
                grade = 0
                gradebook.update({eachAssignment.assignmentID: (eachAssignment, Submission(assignmentID=eachAssignment.assignmentID, studentID=studentID, dateSubmitted=None, grade=grade))})
            # If not
            else:
                # Show that it is not submitted but the grade is not 0
                # gradeRecordsNoSubmissions.update({eachAssignment.assignmentID: (eachAssignment, "Not submitted", "Not submitted")})
                gradebook.update({eachAssignment.assignmentID: (eachAssignment, Submission(assignmentID=eachAssignment.assignmentID, studentID=studentID, dateSubmitted=None, grade=None))})

        return render_template('GradebookFeedT.html', course=course, section=section, teacher=teacher, student=student, assignments=assignments, gradebook=gradebook)

    # 2 case:
    # If there are submissions for all assignments
    elif len(assignments) == len(list(set(allSubmissionAssignmentIDs2))):
        #Get all assignment IDs
        allAssignmentIDs = []
        for eachAssignment in assignments:
            allAssignmentIDs.append(eachAssignment.assignmentID)

         # Get all submission IDs
        allSubmissionIDs = []
        for eachSubmission in submissions:
            allSubmissionIDs.append(eachSubmission.submissionID)

        # Create assignment = submission pair, or grade record

        gradebook = {}
        with SessionSGO.begin() as session:
            for eachAssignment in assignments:
                submission = (session.execute(select(Submission).where(Submission.assignmentID == eachAssignment.assignmentID).where(Submission.studentID == studentID).order_by(Submission.dateSubmitted.desc()))).scalars().first()
                if submission is None:
                    pass
                else:
                    gradebook.update({eachAssignment.assignmentID: (eachAssignment, submission)})
        
            session.expunge_all()

        # !!! If  teacher didn't grade anything and didn't leave feedback - there will be None grade and None feedback in column !!!! 
        # Needed to implement clear indication that teacher didn't grade the submission
        return render_template('GradebookFeedT.html', course=course, section=section, teacher=teacher, assignments=assignments, gradebook=gradebook)

    # 3 case:
    # If student made submission for some assignments, not for all
    else:
        #Get all assignment IDs
        allAssignmentIDs = []
        for eachAssignment in assignments:
            allAssignmentIDs.append(eachAssignment.assignmentID)

         # Get all submission IDs
        allSubmissionIDs = []
        for eachSubmission in submissions:
            allSubmissionIDs.append(eachSubmission.submissionID)


        # One part - gradeRecords
        # Create assignment = submission pair, or grade record
        gradeWithSubmission = {}
        with SessionSGO.begin() as session:
            for eachAssignment in assignments:
                submission = (session.execute(select(Submission).where(Submission.assignmentID == eachAssignment.assignmentID).where(Submission.studentID == studentID).order_by(Submission.dateSubmitted.desc()))).scalars().first()
                if submission is None:
                    pass
                else:
                    gradeWithSubmission.update({eachAssignment.assignmentID: (eachAssignment, submission)})

            session.expunge_all()

        # Another part - gradeRecords where there are no submission
        gradeWithoutSubmission = {}
        for eachAssignment in assignments:
            foundFlag = False
            # Search for submission for assignment
            for eachSubmission in submissions:
                if eachAssignment.assignmentID == eachSubmission.assignmentID:
                    foundFlag = True

            # If didn't find any submission for the assignment
            if foundFlag == False:
                if eachAssignment.dueDate < datetime.now():
                    grade = 0
                    gradeWithoutSubmission.update({eachAssignment.assignmentID: (eachAssignment, Submission(assignmentID=eachAssignment.assignmentID, studentID=studentID, dateSubmitted=None, grade=grade))})
                else:
                    # Show that it is not submitted but the grade is not 0
                    # gradeRecordsWithoutSubmission.update({eachAssignment.assignmentID: (eachAssignment, "Not submitted", "Not submitted")})
                    gradeWithoutSubmission.update({eachAssignment.assignmentID: (eachAssignment, Submission(assignmentID=eachAssignment.assignmentID, studentID=studentID, dateSubmitted=None, grade=None))})
        
        if len(gradeWithoutSubmission) > 0:
            return render_template('GradebookFeedT.html', course=course, section=section, teacher=teacher, student=student, assignments=assignments, gradeWithSubmission=gradeWithSubmission, gradeWithoutSubmission=gradeWithoutSubmission)
        else:
            return render_template('GradebookFeedT.html', course=course, section=section, teacher=teacher, student=student, assignments=assignments, gradeWithSubmission=gradeWithSubmission, gradeWithoutSubmission=gradeWithoutSubmission)






## --- SET GRADES TEACHER ----------------------------------------- ##
# Submission Feed Teacher part 1
# List all assignments
@app.route('/SubmissionFeedT1/<int:sectionID>/<int:teacherID>')
def submissionFeedT1(sectionID, teacherID):
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    assignments = getAssignmentsBySectionID(sectionID)
    course = getCourseBySectionID(sectionID)
    

    return render_template('SubmissionFeedT1.html', course=course, section=section, teacher=teacher, assignments=assignments)

# Submission Feed Teacher part 2
@app.route('/SubmissionFeedT2/<int:sectionID>/<int:teacherID>/<int:assignmentID>')
def submissionFeedT2(sectionID, teacherID, assignmentID):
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
def setGradeT(sectionID, teacherID, assignmentID, studentID, submissionID):
    form = SetGradeForm()
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    student = getStudentByID(studentID)
    submissionFiles = getSubmissionFilesBySubmissionID(submissionID)

    with SessionSGO.begin() as session:
        submission = session.get(Submission, submissionID)
        
        if request.method == 'GET':
            form.grade.data = submission.grade
            form.feedback.data = submission.feedback
        
        if form.validate_on_submit():
            submission.grade = form.grade.data
            submission.feedback = form.feedback.data
        else:
            return render_template('SetGradeT.html', form=form, submission=submission, section=section, teacher=teacher, submissionFiles=submissionFiles)

    return redirect(url_for('submissionFeedT2', sectionID=sectionID, teacherID=teacherID, assignmentID=assignmentID))





## --------------------------- CREATE/EDIT/DELETE Lesson/Assignment/Submission ------------------------- ##

# ----- LESSONS ---------------------------------------------------------------------------------------- ##
# Create lesson 
@app.route('/Lesson/Create/<int:sectionID>/<int:teacherID>', methods=['GET', 'POST'])
def createLesson(sectionID, teacherID):
    form = LessonForm()
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)

    if form.validate_on_submit():
        fileError = validateLessonFiles(form.lessonFiles.data or [])

        if fileError:
            form.lessonFiles.errors.append(fileError)

            return render_template('LessonForm.html', form=form, pageTitle='Create Lesson', section=section, teacher=teacher)
        
        with SessionSGO.begin() as session:
            newLesson = Lesson(sectionID=sectionID, title=form.title.data, textContent=form.textContent.data)

            session.add(newLesson)
            session.flush()  # Generate the new lessonID

            saveLessonFiles(form.lessonFiles.data or [], newLesson.lessonID, sectionID, session)

        return redirect(url_for('lessonFeedT', sectionID=sectionID, teacherID=teacherID))

    return render_template('LessonForm.html', form=form, pageTitle='Create Lesson', section=section, teacher=teacher)

# Edit lesson
@app.route('/Lesson/Edit/<int:lessonID>/<int:teacherID>', methods=['GET', 'POST'])
def editLesson(lessonID, teacherID):
    section = getSectionByLessonID(lessonID)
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
            
            fileError = validateLessonFiles(newFiles)

            if fileError:
                form.lessonFiles.errors.append(fileError)

                return render_template('LessonForm.html', form=form, pageTitle='Edit Lesson', lesson=lesson, section=section, teacher=teacher)
            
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
            return render_template('LessonForm.html', form=form, pageTitle='Edit Lesson', lesson=lesson, section=section, teacher=teacher)
        
    for path in filesToDelete:
        if path and os.path.isfile(path):
            os.remove(path)
    
    return redirect(url_for('lessonFeedT', sectionID=section.sectionID, teacherID=teacherID))

# Delete lesson
@app.route('/Lesson/Delete/<int:lessonID>/<int:teacherID>', methods=['POST'])
def deleteLesson(lessonID, teacherID):
    filesToDelete = []

    with SessionSGO.begin() as session:
        lesson = session.get(Lesson, lessonID)
        sectionID = lesson.sectionID

        if lesson is None:
            abort(404)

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
def createAssignment(sectionID, teacherID):
    form = AssignmentForm()
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)

    if form.validate_on_submit():
        fileError = validateAssignmentFiles(form.assignmentFiles.data or [])

        if fileError:
            form.assignmentFiles.errors.append(fileError)

            return render_template('AssignmentForm.html', form=form, pageTitle='Create Assignment', section=section, teacher=teacher)
        
        with SessionSGO.begin() as session:
            newAssignment = Assignment(sectionID=sectionID, title=form.title.data, textContent=form.textContent.data, pointValue=form.pointValue.data, dueDate=form.dueDate.data)

            session.add(newAssignment)
            session.flush()  # Generate the new assignmentID

            saveAssignmentFiles(form.assignmentFiles.data or [], newAssignment.assignmentID, sectionID, session)

        return redirect(url_for('assignmentFeedT', sectionID=sectionID, teacherID=teacherID))

    return render_template('AssignmentForm.html', form=form, pageTitle='Create Assignment', section=section, teacher=teacher)

# Edit assignment
@app.route('/Assignment/Edit/<int:assignmentID>/<int:teacherID>', methods=['GET', 'POST'])
def editAssignment(assignmentID, teacherID):
    section = getSectionByAssignmentID(assignmentID)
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
            
            fileError = validateAssignmentFiles(newFiles)

            if fileError:
                form.assignmentFiles.errors.append(fileError)

                return render_template('AssignmentForm.html', form=form, pageTitle='Edit Assignment', assignment=assignment, section=section, teacher=teacher)
            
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
            return render_template('AssignmentForm.html', form=form, pageTitle='Edit Assignment', assignment=assignment, section=section, teacher=teacher)
        
    for path in filesToDelete:
        if path and os.path.isfile(path):
            os.remove(path)
    
    return redirect(url_for('assignmentFeedT', sectionID=section.sectionID, teacherID=teacherID))

# Delete assignment
@app.route('/Assignment/Delete/<int:assignmentID>/<int:teacherID>', methods=['POST'])
def deleteAssignment(assignmentID, teacherID):
    filesToDelete = []

    with SessionSGO.begin() as session:
        assignment = session.get(Assignment, assignmentID)
        sectionID = assignment.sectionID

        if assignment is None:
            abort(404)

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
def createSubmission(sectionID, assignmentID, studentID):
    form = SubmissionForm()
    section = getSectionByID(sectionID)
    assignment = getAssignmentByID(assignmentID);
    student = getStudentByID(studentID)

    if form.validate_on_submit():
        fileError = validateSubmissionFiles(form.submissionFiles.data or [])

        if fileError:
            form.submissionFiles.errors.append(fileError)

            return render_template('SubmissionForm.html', form=form, pageTitle='Create Submission', section=section, assignment=assignment, student=student)
        
        with SessionSGO.begin() as session:
            newSubmission = Submission(assignmentID=assignmentID, studentID=studentID, dateSubmitted=datetime.now()) # grade can be null/unassigned initially

            session.add(newSubmission)
            session.flush()  # Generate the new submissionID

            saveSubmissionFiles(form.submissionFiles.data or [], newSubmission.submissionID, sectionID, session)

        return redirect(url_for('assignmentFeed', sectionID=sectionID, studentID=studentID))

    return render_template('SubmissionForm.html', form=form, pageTitle='Create Submission', section=section, assignment=assignment, student=student)







## ---------------------------- FILES ----------------------- ##

# File upload 'too big'
@app.errorhandler(413)
def requestEntityTooLarge(error):
    flash("Upload too large. The total limit is 25 MB.", "error")
    return redirect(request.referrer or url_for('home'))



## ----- DOWNLOADS --------------------------------- ##
# Download Lesson File
@app.route('/LessonFile/<int:lessonFileID>/Download')
def downloadLessonFile(lessonFileID):
    with SessionSGO() as session:
        lessonFile = session.get(LessonFile, lessonFileID)

        if lessonFile is None:
            abort(404)

        lesson = session.get(Lesson, lessonFile.lessonID)

        if lesson is None:
            abort(404)
        
        sectionID = lesson.sectionID
        
        # maybe authentication here when implemented
        
        return send_from_directory(os.path.join(LESSON_FOLDER, str(sectionID)), lessonFile.storedName, as_attachment=True, download_name=lessonFile.originalName)

# Download Assignment File
@app.route('/AssignmentFile/<int:assignmentFileID>/Download')
def downloadAssignmentFile(assignmentFileID):
    with SessionSGO() as session:
        assignmentFile = session.get(AssignmentFile, assignmentFileID)

        if assignmentFile is None:
            abort(404)

        assignment = session.get(Assignment, assignmentFile.assignmentID)

        if assignment is None:
            abort(404)
        
        sectionID = assignment.sectionID
        
        # maybe authentication here when implemented
        
        return send_from_directory(os.path.join(ASSIGNMENT_FOLDER, str(sectionID)), assignmentFile.storedName, as_attachment=True, download_name=assignmentFile.originalName)


# Download Submission File
@app.route('/SubmissionFile/<int:submissionFileID>/Download')
def downloadSubmissionFile(submissionFileID):
    with SessionSGO() as session:
        submissionFile = session.get(SubmissionFile, submissionFileID)

        if submissionFile is None:
            abort(404)

        submission = session.get(Submission, submissionFile.submissionID)

        if submission is None:
            abort(404)
        
        assignmentID = submission.assignmentID
        
        # maybe authentication here when implemented
        
        return send_from_directory(os.path.join(SUBMISSION_FOLDER, str(assignmentID)), submissionFile.storedName, as_attachment=True, download_name=submissionFile.originalName)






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

            filePath = os.path.join(LESSON_FOLDER, str(sectionID), storedName)
            os.makedirs(os.path.join(LESSON_FOLDER, str(sectionID)), exist_ok=True)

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
def validateLessonFiles(files):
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

# Validate assignment file extension
def validateAssignmentFiles(files):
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

            filePath = os.path.join(ASSIGNMENT_FOLDER, str(sectionID), storedName)
            os.makedirs(os.path.join(ASSIGNMENT_FOLDER, str(sectionID)), exist_ok=True)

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
def saveSubmissionFiles(files, submissionID, sectionID, session):
    savedPaths = []
    
    try:
        for file in files:
            if not file or not file.filename:
                continue

            originalName = secure_filename(file.filename)

            if not originalName:
                continue

            storedName = f"{uuid.uuid4().hex}_{originalName}"

            filePath = os.path.join(SUBMISSION_FOLDER, str(sectionID), storedName)
            os.makedirs(os.path.join(SUBMISSION_FOLDER, str(sectionID)), exist_ok=True)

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