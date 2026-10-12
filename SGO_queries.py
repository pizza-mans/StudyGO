from sqlalchemy import select
from SGO_db_INIT import SessionSGO, Student, Teacher, Course, CourseSection, Enrollment, SectionTeacher, Lesson, LessonFile, Assignment, AssignmentFile, Submission, SubmissionFile

def getLessonsBySectionID(sectionID):
    with SessionSGO() as session:
        lessons = session.scalars(select(Lesson).where(Lesson.sectionID == sectionID)).all()
    
    return lessons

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
    
def getCourseBySectionID(sectionID):
    with SessionSGO() as session:
        section = session.get(CourseSection, sectionID)
        course = section.course
    
    return course