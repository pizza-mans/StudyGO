from sqlalchemy import select
from SGO_db_INIT import SessionSGO, Student, Teacher, Course, CourseSection, Enrollment, SectionTeacher, Lesson, LessonFile, Assignment, AssignmentFile, Submission, SubmissionFile

# get X by sectionID
def getLessonsBySectionID(sectionID):
    with SessionSGO() as session:
        lessons = session.scalars(select(Lesson).where(Lesson.sectionID == sectionID).order_by(Lesson.lessonID)).all()
    
    return lessons

def getCourseBySectionID(sectionID):
    with SessionSGO() as session:
        section = session.get(CourseSection, sectionID)
        course = section.course
    
    return course

def getStudentsBySectionID(sectionID):
    with SessionSGO() as session:
        students = session.scalars(select(Student).join(Student.enrollments).where(Enrollment.sectionID == sectionID)).all()
    
    return students

def getAssignmentsBySectionID(sectionID):
    with SessionSGO() as session:
        assignments = session.scalars(select(Assignment).where(Assignment.sectionID == sectionID).order_by(Assignment.dueDate)).all()

    return assignments



# get X by lessonID
def getSectionByLessonID(lessonID):
    with SessionSGO() as session:
        lesson = session.get(Lesson, lessonID)
        section = getSectionByID(lesson.sectionID)
    
    return section
    
def getLessonFilesByLessonID(lessonID):
    with SessionSGO() as session:
        lesson = session.get(Lesson, lessonID)
        lessonFiles = lesson.lessonFiles
    
    return lessonFiles

# get X by assignmentID
def getSectionByAssignmentID(assignmentID):
    with SessionSGO() as session:
        assignment = session.get(Assignment, assignmentID)
        section = getSectionByID(assignment.sectionID)
    
    return section

def getAssignmentFilesByAssignmentID(assignmentID):
    with SessionSGO() as session:
        assignment = session.get(Assignment, assignmentID)
        assignmentFiles = assignment.assignmentFiles
    
    return assignmentFiles

def getSubmissionFilesBySubmissionID(submissionID):
    with SessionSGO() as session:
        submission = session.get(Submission, submissionID)
        submissionFiles = submission.submissionFiles

    return submissionFiles

def getSubmissionsByAssignmentID(assignmentID):
    with SessionSGO() as session:
        submissions = session.scalars(select(Submission).where(Submission.assignmentID == assignmentID)).all()

    return submissions


# get X by studentID
def getSortedSubmissionsByStudentID(studentID):
    with SessionSGO() as session:
        submissions = session.scalars(select(Submission).where(Submission.studentID == studentID).order_by(Submission.dateSubmitted.desc(), Submission.submissionID.desc())).all()
    
    return submissions

def getSubmissionsByStudentID(studentID):
    with SessionSGO() as session:
        submissions = session.scalars(select(Submission).where(Submission.studentID == studentID)).all()

    return submissions

def getMostRecentSubmissionOfStudentForAssignment(studentID, assignmentID):
    with SessionSGO() as session:
        submission = session.scalars(select(Submission).where(Submission.studentID == studentID, Submission.assignmentID == assignmentID).order_by(Submission.dateSubmitted.desc(), Submission.submissionID.desc())).first()
    
    return submission

def getEnrollmentsByStudentID(studentID):
    with SessionSGO() as session:
        enrollments = session.scalars(select(Enrollment).where(Enrollment.studentID == studentID)).all()

    return enrollments


# get X by its own ID
def getSectionByID(sectionID):
    with SessionSGO() as session:
        section = session.get(CourseSection, sectionID)
    
    return section

def getStudentByID(studentID):
    with SessionSGO() as session:
        student = session.get(Student, studentID)
    
    return student
    
def getTeacherByID(teacherID):
    with SessionSGO() as session:
        teacher = session.get(Teacher, teacherID)
    
    return teacher
    
def getLessonByID(lessonID):
    with SessionSGO() as session:
        lesson = session.get(Lesson, lessonID)
    
    return lesson

def getAssignmentByID(assignmentID):
    with SessionSGO() as session:
        assignment = session.get(Assignment, assignmentID)

    return assignment

def getSubmissionByID(submissionID):
    with SessionSGO() as session:
        submission = session.get(Submission, submissionID)

    return submission

def getLessonFileByID(lessonFileID):
    with SessionSGO() as session:
        lessonFile = session.get(LessonFile, lessonFileID)
    
    return lessonFile

def getAssignmentFileByID(assignmentFileID):
    with SessionSGO() as session:
        assignmentFile = session.get(AssignmentFile, assignmentFileID)
    
    return assignmentFile

def getSubmissionFileByID(submissionFileID):
    with SessionSGO() as session:
        submissionFile = session.get(SubmissionFile, submissionFileID)
    
    return submissionFile