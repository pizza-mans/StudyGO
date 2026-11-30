from flask import Blueprint, render_template, url_for, redirect
from sqlalchemy import select
from datetime import datetime
from db.SGO.SGO_init import SessionSGO, Student, Teacher, Course, CourseSection, Enrollment, SectionTeacher, Lesson, LessonFile, Assignment, AssignmentFile, Submission, SubmissionFile
from db.SGO.queries import (
    getStudentByID,
    getLessonByID,
    getLessonsBySectionID,
    getLessonFilesByLessonID,
    getAssignmentByID,
    getAssignmentsBySectionID,
    getAssignmentFilesByAssignmentID,
    getSectionByID,
    getCourseBySectionID)
from db.SGO.forms import SubmissionForm
from helpers.backend import (
    prepareGradebookList,
    validateSubmissionFiles,
    saveSubmissionFiles)
from helpers.auth import (
    role_required,
    current_user_matches,
    current_user_is_in,
    verify,
    lessonBelongsToSection,
    assignmentBelongsToSection,
    studentHasNoGradeForAssignment)


student_bp = Blueprint("student", __name__)


## ------------------------- COURSES ------------------------- ##

# Course Feed Student View
@student_bp.route('/CourseFeed/<int:studentID>')
@role_required("student")
@current_user_matches("studentID")
def courseFeed(studentID):
    # Get student
    student = getStudentByID(studentID)
    
    # Get sections and then render_template within session to access course relationship
    with SessionSGO() as session:
        # Get sections where student is enrolled in, sorted by courseID and sectionID
        sections = session.scalars(select(CourseSection).join(Enrollment).where(Enrollment.studentID == studentID)
                                    .order_by(CourseSection.courseID.asc(), CourseSection.sectionID.asc())).all()

        # Render Course feed template for student
        return render_template('student/CourseFeed.html', student=student, sections=sections)



## ----------------------- LESSONS ----------------------------- ##

# Lesson Feed Student View
@student_bp.route('/LessonFeed/<int:sectionID>/<int:studentID>')
@role_required("student")
@current_user_matches("studentID")
@current_user_is_in("sectionID")
def lessonFeed(sectionID, studentID):
    # Get lessons, section, student and course from SGO.db
    lessons = getLessonsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('student/LessonFeed.html', course=course, section=section, student=student, lessons=lessons)


# Lesson View Student View
@student_bp.route('/LessonView/<int:sectionID>/<int:studentID>/<int:lessonID>')
@role_required("student")
@current_user_matches("studentID")
@current_user_is_in("sectionID")
@verify(lessonBelongsToSection, "lessonID", "sectionID")
def lessonView(sectionID, studentID, lessonID):
    # Get corresponding section, lesson, lesson files, student, and course
    section = getSectionByID(sectionID)
    lesson = getLessonByID(lessonID)
    lessonFiles = getLessonFilesByLessonID(lessonID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('student/LessonView.html', course=course, section=section, student=student, lesson=lesson, lessonFiles=lessonFiles)



## ------------------------ ASSIGNMENTS --------------------------- ##

# Assignment Feed Student View
@student_bp.route('/AssignmentFeed/<int:sectionID>/<int:studentID>')
@role_required("student")
@current_user_matches("studentID")
@current_user_is_in("sectionID")
def assignmentFeed(sectionID, studentID):
    # Get assignments, section, student and course from SGO.db
    assignments = getAssignmentsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    student = getStudentByID(studentID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('student/AssignmentFeed.html', course=course, section=section, student=student, assignments=assignments)


# Assignment View Student View
@student_bp.route('/AssignmentView/<int:sectionID>/<int:studentID>/<int:assignmentID>')
@role_required("student")
@current_user_matches("studentID")
@current_user_is_in("sectionID")
@verify(assignmentBelongsToSection, "assignmentID", "sectionID")
def assignmentView(sectionID, studentID, assignmentID):
    # Get section, assignment and its files, student, and course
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
            
        return render_template('student/AssignmentView.html', course=course, section=section, student=student, assignment=assignment, assignmentFiles=assignmentFiles, gradedSubmission=gradedSubmission, submissions=submissions, now=datetime.now())   



## ------------------------ GRADEBOOK ----------------------------- ##

# Gradebook Feed Student View
@student_bp.route('/GradebookFeed/<int:sectionID>/<int:studentID>')
@role_required("student")
@current_user_matches("studentID")
@current_user_is_in("sectionID")
def gradebookFeed(sectionID, studentID):
    # Get course, section, and student 
    course = getCourseBySectionID(sectionID)
    section = getSectionByID(sectionID)
    student = getStudentByID(studentID)
    
    # create gradebook list with (assignment, latestSub) tuples, sorted by assignmentID (ascending)
    gradebook = prepareGradebookList(studentID, sectionID)
    
    return render_template('student/GradebookFeed.html', course=course, section=section, student=student, gradebook=gradebook, now=datetime.now())



## ------------------------------ SUBMISSION ----------------------------- ##

# Create submission
@student_bp.route('/Submission/Create/<int:sectionID>/<int:assignmentID>/<int:studentID>', methods=['GET', 'POST'])
@role_required("student")
@current_user_matches("studentID")
@current_user_is_in("sectionID")
@verify(assignmentBelongsToSection, "assignmentID", "sectionID")
@verify(studentHasNoGradeForAssignment, "studentID", "assignmentID")
def createSubmission(sectionID, assignmentID, studentID):
    form = SubmissionForm()
    
    # Get section, assignment, student, and course
    section = getSectionByID(sectionID)
    assignment = getAssignmentByID(assignmentID)
    assignmentFiles = getAssignmentFilesByAssignmentID(assignmentID)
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

        return redirect(url_for('student.assignmentFeed', sectionID=sectionID, studentID=studentID))

    return render_template('forms/SubmissionForm.html', form=form, course=course, section=section, assignment=assignment, assignmentFiles=assignmentFiles, student=student)