from sqlalchemy import select
from SGO_db_INIT import SessionSGO, Student, Teacher, Course, CourseSection, Enrollment, SectionTeacher, Lesson, LessonFile, Assignment, AssignmentFile, Submission, SubmissionFile

# get X by sectionID
def getLessonsBySectionID(sectionID):
    with SessionSGO() as session:
        lessons = session.scalars(select(Lesson).where(Lesson.sectionID == sectionID)).all()
    
    return lessons

def getCourseBySectionID(sectionID):
    with SessionSGO() as session:
        section = session.get(CourseSection, sectionID)
        course = section.course
    
    return course

def getCourseBySectionID(sectionID):
    with SessionSGO() as session:
        # Get courseID associated with section
        courseID1 = session.scalars(select(CourseSection).where(CourseSection.sectionID == sectionID)).all()
        courseID = courseID1[0].courseID

        # Get course associated with courseID
        course = session.get(Course, courseID)

    return course

def getStudentsBySectionID(sectionID):
    with SessionSGO() as session:
        students = session.scalars(select(Student).join(Student.enrollments).where(Enrollment.sectionID == sectionID)).all()
    
    return students

def getAssignmentsBySectionID(sectionID):
    with SessionSGO() as session:
        assignments = session.scalars(select(Assignment).where(Assignment.sectionID == sectionID)).all()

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

def getEnrollmentsByStudentID(studentID):
    with SessionSGO() as session:
        enrollments = session.scalars(select(Enrollment).where(Enrollment.studentID == studentID)).all()

    return enrollments

# get Sections by teacherID
def getSectionsByTeacherID(teacherID):
    with SessionSGO() as session:
        sections = session.scalars(select(SectionTeacher.sectionID).where(SectionTeacher.teacherID == teacherID)).all()

    return sections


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