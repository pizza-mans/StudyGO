from flask import Blueprint, render_template, url_for, redirect, abort, current_app, request
from sqlalchemy import select, func
from datetime import datetime
import os
import stat
from db.SGO.SGO_init import SessionSGO, Student, Teacher, Course, CourseSection, Enrollment, SectionTeacher, Lesson, LessonFile, Assignment, AssignmentFile, Submission, SubmissionFile
from db.SGO.queries import (
    getTeacherByID,
    getLessonByID,
    getLessonsBySectionID,
    getLessonFilesByLessonID,
    getAssignmentByID,
    getAssignmentsBySectionID,
    getAssignmentFilesByAssignmentID,
    getSubmissionFilesBySubmissionID,
    getSectionByID,
    getSectionByLessonID,
    getSectionByAssignmentID,
    getCourseBySectionID,
    getStudentByID,
    getStudentsBySectionID)
from db.SGO.forms import LessonForm, AssignmentForm, SetGradeForm
from helpers.backend import (
    prepareGradebookList,
    validateFilesAllowNone,
    saveLessonFiles,
    saveAssignmentFiles)
from helpers.auth import (
    role_required,
    current_user_matches,
    current_user_is_in,
    current_user_can_access,
    verify,
    lessonBelongsToSection,
    teacherCanAccessLesson,
    assignmentBelongsToSection,
    teacherCanAccessAssignment,
    studentIsEnrolledInSection,
    submissionBelongsToStudent,
    submissionIsMostRecent)
from pathlib import Path


teacher_bp = Blueprint("teacher", __name__)


## ------------------------- COURSES ------------------------- ##

# Course Feed Teacher View
@teacher_bp.route('/CourseFeedT/<int:teacherID>')
@role_required("teacher")
@current_user_matches("teacherID")
def courseFeedT(teacherID):
    # Get teacher
    teacher = getTeacherByID(teacherID)
    
    # Get sections and then render_template within session to access course relationship
    with SessionSGO() as session:
        # Get sections in which teacher teaches, sorted by courseID and sectionID
        sections = session.scalars(select(CourseSection).join(SectionTeacher).where(SectionTeacher.teacherID == teacherID)
                                    .order_by(CourseSection.courseID.asc(), CourseSection.sectionID.asc())).all()

        # Render Course feed template for teacher
        return render_template('teacher/CourseFeedT.html', teacher=teacher, sections=sections)



## ----------------------- LESSONS ----------------------------- ##

# Lesson Feed Teacher View
@teacher_bp.route('/LessonFeedT/<int:sectionID>/<int:teacherID>')
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_is_in("sectionID")
def lessonFeedT(sectionID, teacherID):
    # Get lessons, section, teacher and course from SGO.db
    lessons = getLessonsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('teacher/LessonFeedT.html', course=course, section=section, teacher=teacher, lessons=lessons)


# Lesson View Teacher View
@teacher_bp.route('/LessonViewT/<int:sectionID>/<int:teacherID>/<int:lessonID>')
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_is_in("sectionID")
@verify(lessonBelongsToSection, "lessonID", "sectionID")
def lessonViewT(sectionID, teacherID, lessonID):
    # Get corresponding section, lesson, lesson files, teacher, and course
    section = getSectionByID(sectionID)
    lesson = getLessonByID(lessonID)
    lessonFiles = getLessonFilesByLessonID(lessonID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('teacher/LessonViewT.html', course=course, section=section, teacher=teacher, lesson=lesson, lessonFiles=lessonFiles)


# Create lesson 
@teacher_bp.route('/Lesson/Create/<int:sectionID>/<int:teacherID>', methods=['GET', 'POST'])
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_is_in("sectionID")
def createLesson(sectionID, teacherID):
    form = LessonForm()
    
    # Get course, section, and teacher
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

        return redirect(url_for('teacher.lessonFeedT', sectionID=sectionID, teacherID=teacherID))

    return render_template('forms/LessonForm.html', form=form, pageTitle='Create Lesson', course=course, section=section, teacher=teacher)


# Edit lesson
@teacher_bp.route('/Lesson/Edit/<int:lessonID>/<int:teacherID>', methods=['GET', 'POST'])
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_can_access("lessonID", teacherCanAccessLesson)
def editLesson(lessonID, teacherID):
    form = LessonForm()
    
    # Get section, course, and teacher
    section = getSectionByLessonID(lessonID)
    course = getCourseBySectionID(section.sectionID)
    teacher = getTeacherByID(teacherID)
    
    filesToDelete = []
    
    with SessionSGO.begin() as session:
        lesson = session.get(Lesson, lessonID)

        if lesson is None:
            abort(404)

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
            try:
                os.remove(path)
            except OSError:
                current_app.logger.exception("Could not delete lesson attachment: %s", path)
    
    # Cleanup any empty folders left, check lesson's folder then section's
    lessonDir = Path(current_app.config['LESSON_FOLDER']) / str(section.sectionID) / str(lessonID)
    sectionDir = lessonDir.parent
    
    try:
        if lessonDir.is_dir() and not any(lessonDir.iterdir()):
            lessonDir.chmod(stat.S_IWRITE)
            lessonDir.rmdir()

        if sectionDir.is_dir() and not any(sectionDir.iterdir()):
            sectionDir.chmod(stat.S_IWRITE)
            sectionDir.rmdir()

    except OSError:
        current_app.logger.exception("Could not remove directory")
    
    
    return redirect(url_for('teacher.lessonFeedT', sectionID=section.sectionID, teacherID=teacherID))


# Delete lesson
@teacher_bp.route('/Lesson/Delete/<int:lessonID>/<int:teacherID>', methods=['POST'])
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_can_access("lessonID", teacherCanAccessLesson)
def deleteLesson(lessonID, teacherID):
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
                current_app.logger.exception("Could not delete lesson attachment: %s", path)

    # Cleanup any empty folders left, check lesson's folder then section's
    lessonDir = Path(current_app.config['LESSON_FOLDER']) / str(section.sectionID) / str(lessonID)
    sectionDir = lessonDir.parent
    
    try:
        if lessonDir.is_dir() and not any(lessonDir.iterdir()):
            lessonDir.chmod(stat.S_IWRITE)
            lessonDir.rmdir()

        if sectionDir.is_dir() and not any(sectionDir.iterdir()):
            sectionDir.chmod(stat.S_IWRITE)
            sectionDir.rmdir()

    except OSError:
        current_app.logger.exception("Could not remove directory")

    return redirect(url_for('teacher.lessonFeedT', sectionID=sectionID, teacherID=teacherID))



## ------------------------ ASSIGNMENTS --------------------------- ##

# Assignment Feed Teacher View
@teacher_bp.route('/AssignmentFeedT/<int:sectionID>/<int:teacherID>')
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_is_in("sectionID")
def assignmentFeedT(sectionID, teacherID):
    # Get assignments, section, teacher and course from SGO.db
    assignments = getAssignmentsBySectionID(sectionID)
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('teacher/AssignmentFeedT.html', course=course, section=section, teacher=teacher, assignments=assignments)


# Assignment View Teacher View
@teacher_bp.route('/AssignmentViewT/<int:sectionID>/<int:teacherID>/<int:assignmentID>')
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_is_in("sectionID")
@verify(assignmentBelongsToSection, "assignmentID", "sectionID")
def assignmentViewT(sectionID, teacherID, assignmentID):
    # Get section, assignment and its files, teacher, and course
    section = getSectionByID(sectionID)
    assignment = getAssignmentByID(assignmentID)
    assignmentFiles = getAssignmentFilesByAssignmentID(assignmentID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    
    return render_template('teacher/AssignmentViewT.html', course=course, section=section, teacher=teacher, assignment=assignment, assignmentFiles=assignmentFiles)


# Create assignment
@teacher_bp.route('/Assignment/Create/<int:sectionID>/<int:teacherID>', methods=['GET', 'POST'])
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_is_in("sectionID")
def createAssignment(sectionID, teacherID):
    form = AssignmentForm()
    
    # Get course, section, and teacher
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

        return redirect(url_for('teacher.assignmentFeedT', sectionID=sectionID, teacherID=teacherID))

    return render_template('forms/AssignmentForm.html', form=form, pageTitle='Create Assignment', course=course, section=section, teacher=teacher)

# Edit assignment
@teacher_bp.route('/Assignment/Edit/<int:assignmentID>/<int:teacherID>', methods=['GET', 'POST'])
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_can_access("assignmentID", teacherCanAccessAssignment)
def editAssignment(assignmentID, teacherID):
    form = AssignmentForm()
    
    # Get section, course, and teacher
    section = getSectionByAssignmentID(assignmentID)
    course = getCourseBySectionID(section.sectionID)
    teacher = getTeacherByID(teacherID)
    
    filesToDelete = []
    
    with SessionSGO.begin() as session:
        assignment = session.get(Assignment, assignmentID)

        if assignment is None:
            abort(404)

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
            try:
                os.remove(path)
            except OSError:
                current_app.logger.exception("Could not delete assignment attachment: %s", path)
    
    # Cleanup any empty folders left, check assignment's folder then section's
    assignDir = Path(current_app.config['ASSIGNMENT_FOLDER']) / str(section.sectionID) / str(assignmentID)
    sectionDir = assignDir.parent

    try:
        if assignDir.is_dir() and not any(assignDir.iterdir()):
            assignDir.chmod(stat.S_IWRITE)
            assignDir.rmdir()

        if sectionDir.is_dir() and not any(sectionDir.iterdir()):
            sectionDir.chmod(stat.S_IWRITE)
            sectionDir.rmdir()

    except OSError:
        current_app.logger.exception("Could not remove directory")
    
    return redirect(url_for('teacher.assignmentFeedT', sectionID=section.sectionID, teacherID=teacherID))

# Delete assignment
@teacher_bp.route('/Assignment/Delete/<int:assignmentID>/<int:teacherID>', methods=['POST'])
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_can_access("assignmentID", teacherCanAccessAssignment)
def deleteAssignment(assignmentID, teacherID):
    filesToDelete = []
    
    section = getSectionByAssignmentID(assignmentID)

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
                current_app.logger.exception("Could not delete assignment attachment: %s", path)
    
    # Cleanup any empty folders left, check assignment's folder then section's, then assignment's submission folder
    assignDir = Path(current_app.config['ASSIGNMENT_FOLDER']) / str(section.sectionID) / str(assignmentID)
    sectionDir = assignDir.parent
    submissionDir = Path(current_app.config['SUBMISSION_FOLDER']) / str(assignmentID)

    try:
        if assignDir.is_dir() and not any(assignDir.iterdir()):
            assignDir.chmod(stat.S_IWRITE)
            assignDir.rmdir()

        if sectionDir.is_dir() and not any(sectionDir.iterdir()):
            sectionDir.chmod(stat.S_IWRITE)
            sectionDir.rmdir()
        
        if submissionDir.is_dir():
            # Remove empty submission folders
            for directory in submissionDir.iterdir():
                if directory.is_dir() and not any(directory.iterdir()):
                    directory.chmod(stat.S_IWRITE)
                    directory.rmdir()

            # Remove assignment's submission folder if empty
            if not any(submissionDir.iterdir()):
                submissionDir.chmod(stat.S_IWRITE)
                submissionDir.rmdir()

    except OSError:
        current_app.logger.exception("Could not remove directory")
    
    return redirect(url_for('teacher.assignmentFeedT', sectionID=sectionID, teacherID=teacherID))



## ------------------------ GRADEBOOK ----------------------------- ##

# Gradebook List Teacher View
@teacher_bp.route('/GradebookList/<int:sectionID>/<int:teacherID>')
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_is_in("sectionID")
def gradebookListT(sectionID, teacherID):
    # Get course, section, and teacher
    course = getCourseBySectionID(sectionID)
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    
    # Get all students in section
    students = getStudentsBySectionID(sectionID)
    # sort alphabetically by last name
    students.sort(key=lambda student: student.lastName.lower())
    
    return render_template('teacher/GradebookList.html', course=course, section=section, teacher=teacher, students=students)


# Gradebook Feed Teacher View
@teacher_bp.route('/GradebookFeedT/<int:sectionID>/<int:teacherID>/<int:studentID>')
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_is_in("sectionID")
@verify(studentIsEnrolledInSection, "studentID", "sectionID")
def gradebookFeedT(sectionID, teacherID, studentID):
    # Get course, section, teacher, and student 
    course = getCourseBySectionID(sectionID)
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    student = getStudentByID(studentID)
    
    # create gradebook list with (assignment, latestSub) tuples, sorted by assignmentID (ascending)
    gradebook = prepareGradebookList(studentID, sectionID)
    
    return render_template('teacher/GradebookFeedT.html', course=course, section=section, teacher=teacher, student=student, gradebook=gradebook, now=datetime.now())



## ------------------------------ SUBMISSION ----------------------------- ##

# Submission Feed Teacher part 1
# List all assignments
@teacher_bp.route('/SubmissionFeedT1/<int:sectionID>/<int:teacherID>')
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_is_in("sectionID")
def submissionFeedT1(sectionID, teacherID):
    # Get course, section, teacher, and assignments
    course = getCourseBySectionID(sectionID)
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    assignments = getAssignmentsBySectionID(sectionID)
    
    return render_template('teacher/SubmissionFeedT1.html', course=course, section=section, teacher=teacher, assignments=assignments)


# Submission Feed Teacher part 2
# List all students who made submission for assignment
@teacher_bp.route('/SubmissionFeedT2/<int:sectionID>/<int:teacherID>/<int:assignmentID>')
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_is_in("sectionID")
@verify(assignmentBelongsToSection, "assignmentID", "sectionID")
def submissionFeedT2(sectionID, teacherID, assignmentID):
    # Get section, teacher, course, and assignment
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



## ------------------------------ GRADING ----------------------------- ##

# Set Grade Page for Teacher
@teacher_bp.route('/SetGradeT/Create/<int:sectionID>/<int:teacherID>/<int:assignmentID>/<int:studentID>/<int:submissionID>', methods=['GET', 'POST'])
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_is_in("sectionID")
@verify(assignmentBelongsToSection, "assignmentID", "sectionID")
@verify(studentIsEnrolledInSection, "studentID", "sectionID")
@verify(submissionBelongsToStudent, "submissionID", "studentID")
@verify(submissionIsMostRecent, "studentID", "submissionID")
def setGradeT(sectionID, teacherID, assignmentID, studentID, submissionID):
    form = SetGradeForm()
    
    # Get section, teacher, course, submissionFiles, and assignment
    section = getSectionByID(sectionID)
    teacher = getTeacherByID(teacherID)
    course = getCourseBySectionID(sectionID)
    submissionFiles = getSubmissionFilesBySubmissionID(submissionID)
    assignment = getAssignmentByID(assignmentID)

    with SessionSGO.begin() as session:
        # load submission being graded
        submission = session.get(Submission, submissionID)
        
        # Fill in text boxes on the page with previous grade and feedback if it exists
        if request.method == 'GET':
            form.grade.data = submission.grade
            form.feedback.data = submission.feedback
        
        # When valid form is submitted
        if form.validate_on_submit():
            submission.grade = form.grade.data
            submission.feedback = form.feedback.data
        else:
            return render_template('forms/SetGradeT.html', form=form, submission=submission, assignment=assignment, course=course, section=section, teacher=teacher, submissionFiles=submissionFiles)

    return redirect(url_for('teacher.submissionFeedT2', sectionID=sectionID, teacherID=teacherID, assignmentID=assignmentID))


# Clear Grade
@teacher_bp.route('/SetGradeT/Clear/<int:sectionID>/<int:teacherID>/<int:assignmentID>/<int:studentID>/<int:submissionID>', methods=['GET', 'POST'])
@role_required("teacher")
@current_user_matches("teacherID")
@current_user_is_in("sectionID")
@verify(assignmentBelongsToSection, "assignmentID", "sectionID")
@verify(studentIsEnrolledInSection, "studentID", "sectionID")
@verify(submissionBelongsToStudent, "submissionID", "studentID")
def clearGradeT(sectionID, teacherID, assignmentID, studentID, submissionID):
    # get submission and set it's grade and feedback to None
    with SessionSGO() as session:
        with session.begin():
            submission = session.get(Submission, submissionID)
            
            if submission is None:
                abort(404)
            
            submission.grade = None
            submission.feedback = None
    
    return redirect(url_for('teacher.setGradeT', sectionID=sectionID, teacherID=teacherID, assignmentID=assignmentID, studentID=studentID, submissionID=submissionID))