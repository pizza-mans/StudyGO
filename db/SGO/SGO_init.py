# imports
from datetime import datetime
from sqlalchemy import create_engine, String, ForeignKey, Text, DateTime, select, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker
from werkzeug.security import generate_password_hash
from pathlib import Path

# connect to db
DB_PATH = Path(__file__).resolve().parent / "SGO.db"
engine = create_engine(f"sqlite:///{DB_PATH}", echo=True)
SessionSGO = sessionmaker(bind=engine)


# define Base class to inherit from
class Base(DeclarativeBase):
    pass


##### Database Table Definitions #####

# Differentiation between '1 or many' and '0 or many' (enforcing 'at least 1')
# is expected to have been handled with validation checks at application-level, thus,
# the use of 'many' in relationship comments can refer to either.

# <1's relation attrib> naming convention is the camelcase plural of many's class
# <many's relation attrib> naming convention is the camelcase singular of 1's class

# 1 to many  template: <1's relation attrib>: Mapped[list["<many's Python class name>"]] = relationship(back_populates="<many's relation attrib>")
# many to 1  template: <many's relation attrib>: Mapped["<1's Python class name>"] = relationship(back_populates="<1's relation attrib>")

# Constraints other than nullable-ness and single field unique-ness will be handled at application-level

## SIS data tables ##

class Student(Base):
    __tablename__ = "Students"
    studentID: Mapped[int] = mapped_column(primary_key=True)
    firstName: Mapped[str] = mapped_column(String(50))
    lastName: Mapped[str] = mapped_column(String(50))
    email: Mapped[str] = mapped_column(String(100), unique=True)
    username: Mapped[str] = mapped_column(String(30), unique=True)
    passwordHash: Mapped[str] = mapped_column(String(255))
    
    # 1 Student has many enrollments
    enrollments: Mapped[list["Enrollment"]] = relationship(back_populates="student")
    
    # 1 Student has many submissions
    submissions: Mapped[list["Submission"]] = relationship(back_populates="student")


class Teacher(Base):
    __tablename__ = "Teachers"
    teacherID: Mapped[int] = mapped_column(primary_key=True)
    firstName: Mapped[str] = mapped_column(String(50))
    lastName: Mapped[str] = mapped_column(String(50))
    email: Mapped[str] = mapped_column(String(100), unique=True)
    username: Mapped[str] = mapped_column(String(30), unique=True)
    passwordHash: Mapped[str] = mapped_column(String(255))
    
    # 1 Teacher has many sectionTeachers
    sectionTeachers: Mapped[list["SectionTeacher"]] = relationship(back_populates="teacher")


class Course(Base):
    __tablename__ = "Courses"
    courseID: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    description: Mapped[str] = mapped_column(String(500))
    
    # 1 Course has many courseSections
    courseSections: Mapped[list["CourseSection"]] = relationship(back_populates="course")


class CourseSection(Base):
    __tablename__ = "CourseSections"
    sectionID: Mapped[int] = mapped_column(primary_key=True)
    courseID: Mapped[int] = mapped_column(ForeignKey("Courses.courseID"))
    sectionNumber: Mapped[str] = mapped_column(String(5))
    
    # sectionNumber and courseID together must be unique
    __table_args__ = (UniqueConstraint("courseID", "sectionNumber", name="uq_courseSect_courseID_sectionNum"),)
    
    # many CourseSections have 1 course
    course: Mapped["Course"] = relationship(back_populates="courseSections")
    
    # 1 CourseSection has many enrollments
    enrollments: Mapped[list["Enrollment"]] = relationship(back_populates="courseSection")
    
    # 1 CourseSection has many sectionTeachers
    sectionTeachers: Mapped[list["SectionTeacher"]] = relationship(back_populates="courseSection")
    
    # 1 CourseSection has many lessons
    lessons: Mapped[list["Lesson"]] = relationship(back_populates="courseSection")
    
    # 1 CourseSection has many assignments
    assignments: Mapped[list["Assignment"]] = relationship(back_populates="courseSection")
    


# Junction tables #

class Enrollment(Base):
    __tablename__ = "Enrollments"
    enrollmentID: Mapped[int] = mapped_column(primary_key=True)
    studentID: Mapped[int] = mapped_column(ForeignKey("Students.studentID"))
    sectionID: Mapped[int] = mapped_column(ForeignKey("CourseSections.sectionID"))
    
    # studentID and sectionID together must be unique
    __table_args__ = (UniqueConstraint("studentID", "sectionID", name="uq_enroll_studentID_ sectionID"),)
    
    # many Enrollments have 1 student
    student: Mapped["Student"] = relationship(back_populates="enrollments")
    
    # many Enrollments have 1 courseSection
    courseSection: Mapped["CourseSection"] = relationship(back_populates="enrollments")


class SectionTeacher(Base):
    __tablename__ = "SectionTeachers"
    teacherID: Mapped[int] = mapped_column(ForeignKey("Teachers.teacherID"), primary_key=True)
    sectionID: Mapped[int] = mapped_column(ForeignKey("CourseSections.sectionID"), primary_key=True)
    
    # many SectionTeachers have 1 teacher
    teacher: Mapped["Teacher"] = relationship(back_populates="sectionTeachers")
    
    # many SectionTeachers have 1 courseSection
    courseSection: Mapped["CourseSection"] = relationship(back_populates="sectionTeachers")


## StudyGO data tables ##

class Lesson(Base):
    __tablename__ = "Lessons"
    lessonID: Mapped[int] = mapped_column(primary_key=True)
    sectionID: Mapped[int] = mapped_column(ForeignKey("CourseSections.sectionID"))
    title: Mapped[str] = mapped_column(String(50))
    textContent: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # many Lessons have 1 courseSection
    courseSection: Mapped["CourseSection"] = relationship(back_populates="lessons")
    
    # 1 Lesson has many lessonFiles
    lessonFiles: Mapped[list["LessonFile"]] = relationship(back_populates="lesson", cascade="all, delete-orphan")


class LessonFile(Base):
    __tablename__ = "LessonFiles"
    lessonFileID: Mapped[int] = mapped_column(primary_key=True)
    lessonID: Mapped[int] = mapped_column(ForeignKey("Lessons.lessonID"))
    lessonFilePath: Mapped[str] = mapped_column(String(500))
    
    originalName: Mapped[str] = mapped_column(String(100), nullable=False)
    storedName: Mapped[str] = mapped_column(String(150), nullable=False, unique=True)
    
    # many LessonFiles have 1 lesson
    lesson: Mapped["Lesson"] = relationship(back_populates="lessonFiles")


class Assignment(Base):
    __tablename__ = "Assignments"
    assignmentID: Mapped[int] = mapped_column(primary_key=True)
    sectionID: Mapped[int] = mapped_column(ForeignKey("CourseSections.sectionID"))
    title: Mapped[str] = mapped_column(String(50))
    textContent: Mapped[str | None] = mapped_column(Text, nullable=True)
    pointValue: Mapped[int] = mapped_column()
    dueDate: Mapped[datetime] = mapped_column(DateTime)
    
    # many Assignments have 1 courseSection
    courseSection: Mapped["CourseSection"] = relationship(back_populates="assignments")
    
    # 1 Assignment has many assignmentFiles
    assignmentFiles: Mapped[list["AssignmentFile"]] = relationship(back_populates="assignment", cascade="all, delete-orphan")
    
    # 1 Assignment has many submissions
    submissions: Mapped[list["Submission"]] = relationship(back_populates="assignment", cascade="all, delete-orphan")


class AssignmentFile(Base):
    __tablename__ = "AssignmentFiles"
    assignmentFileID: Mapped[int] = mapped_column(primary_key=True)
    assignmentID: Mapped[int] = mapped_column(ForeignKey("Assignments.assignmentID"))
    assignmentFilePath: Mapped[str] = mapped_column(String(500))
    
    originalName: Mapped[str] = mapped_column(String(100), nullable=False)
    storedName: Mapped[str] = mapped_column(String(150), nullable=False, unique=True)
    
    # many AssignmentFiles have 1 assignment
    assignment: Mapped["Assignment"] = relationship(back_populates="assignmentFiles")


class Submission(Base):
    __tablename__ = "Submissions"
    submissionID: Mapped[int] = mapped_column(primary_key=True)
    assignmentID: Mapped[int] = mapped_column(ForeignKey("Assignments.assignmentID"))
    studentID: Mapped[int] = mapped_column(ForeignKey("Students.studentID"))
    dateSubmitted: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    grade: Mapped[int | None] = mapped_column(nullable=True)
    feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # many Submissions have 1 student
    student: Mapped["Student"] = relationship(back_populates="submissions")
    
    # many Submissions have 1 assignment
    assignment: Mapped["Assignment"] = relationship(back_populates="submissions")
    
    # 1 Submission has many submissionFiles
    submissionFiles: Mapped[list["SubmissionFile"]] = relationship(back_populates="submission", cascade="all, delete-orphan")
    


class SubmissionFile(Base):
    __tablename__ = "SubmissionFiles"
    submissionFileID: Mapped[int] = mapped_column(primary_key=True)
    submissionID: Mapped[int] = mapped_column(ForeignKey("Submissions.submissionID"))
    submissionFilePath: Mapped[str] = mapped_column(String(500))
    
    originalName: Mapped[str] = mapped_column(String(100), nullable=False)
    storedName: Mapped[str] = mapped_column(String(150), nullable=False, unique=True)
    
    # many SubmissionFiles have 1 submission
    submission: Mapped["Submission"] = relationship(back_populates="submissionFiles")
    




# create database
if __name__ == '__main__':
    Base.metadata.create_all(engine)
    
    # initial testing data (for PoC)
    with SessionSGO() as session:
        
        # Add or update 'BoB Student' as studentID 1
        student = session.get(Student, 1)

        if student is None:
            student = Student(studentID=1, firstName="Bob", lastName="Student", email="bstudent@phiby.com", username="bstudent", passwordHash=generate_password_hash("12345"))
            session.add(student)
        else:
            student.firstName="Bob"
            student.lastName="Student"
            student.email="bstudent@phiby.com"
            student.username="bstudent"
            student.passwordHash=generate_password_hash("12345")

        # Add or update 'Travis Weldone' as studentID 2
        student2 = session.get(Student, 2)

        if student2 is None:
            student2 = Student(studentID=2, firstName="Travis", lastName="Weldone", email="tweldone@phiby.com", username="tweldone", passwordHash=generate_password_hash("12345"))
            session.add(student2)
        else:
            student2.firstName="Travis"
            student2.lastName="Weldone"
            student2.email="tweldone@phiby.com"
            student2.username="tweldone"
            student2.passwordHash=generate_password_hash("12345")
        
        
        # Add or update 'John Teacher' as teacherID 1
        teacher = session.get(Teacher, 1)

        if teacher is None:
            teacher = Teacher(teacherID=1, firstName="John", lastName="Teacher", email="jteacher@phiby.com", username="jteacher", passwordHash=generate_password_hash("67890"))
            session.add(teacher)
        else:
            teacher.firstName="John"
            teacher.lastName="Teacher"
            teacher.email="jteacher@phiby.com"
            teacher.username="jteacher"
            teacher.passwordHash=generate_password_hash("67890")

        # Add or update 'Peter Vernard' as teacherID 2
        teacher2 = session.get(Teacher, 2)

        if teacher2 is None:
            teacher2 = Teacher(teacherID=2, firstName="Peter", lastName="Vernard", email="pvernard@phiby.com", username="pvernard", passwordHash=generate_password_hash("67890"))
            session.add(teacher2)
        else:
            teacher2.firstName="Peter"
            teacher2.lastName="Vernard"
            teacher2.email="pvernard@phiby.com"
            teacher2.username="pvernard"
            teacher2.passwordHash=generate_password_hash("67890")
        
        
        # Add or update 'Test Course' as courseID 1
        course = session.get(Course, 1)

        if course is None:
            course = Course(courseID=1, name="Test Course", description="this course is for testing")
            session.add(course)
        else:
            course.name = "Test Course"
            course.description = "this course is for testing"

        session.flush()

        # Add or update 'Math Course' as courseID 2
        course2 = session.get(Course, 2)

        if course2 is None:
            course2 = Course(courseID=2, name="Math", description="Learning math")
            session.add(course2)
        else:
            course2.name = "Math"
            course2.description = "Learning math"

        session.flush()
        
        
        # Add or update 'TS001' as sectionID 1
        section = session.get(CourseSection, 1)

        if section is None:
            section = CourseSection(sectionID=1, courseID=course.courseID, sectionNumber="TS001")
            session.add(section)
        else:
            section.courseID = course.courseID
            section.sectionNumber = "TS001"

        session.flush()

        # Add or update 'M100' as sectionID 2
        section2 = session.get(CourseSection, 2)

        if section2 is None:
            section2 = CourseSection(sectionID=2, courseID=course2.courseID, sectionNumber="M100")
            session.add(section2)
        else:
            section2.courseID = course2.courseID
            section2.sectionNumber = "M100"

        session.flush()
        
        # Add or update some lessons (Test course)
        testLessons = [ {"lessonID": 1, "title": "Introduction", "textContent": "Welcome to the course."},
                        {"lessonID": 2, "title": "Lesson 1", "textContent": "We are starting with Lesson 1."} ]

        for data in testLessons:
            lesson = session.get(Lesson, data["lessonID"])

            if lesson is None:
                lesson = Lesson(lessonID=data["lessonID"], sectionID=section.sectionID, title=data["title"], textContent=data["textContent"])
                session.add(lesson)
            else:
                lesson.sectionID = section.sectionID
                lesson.title = data["title"]
                lesson.textContent = data["textContent"]

        # Add or update some lessons (Math course)
        mathLessons = [ {"lessonID": 3, "title": "Introduction", "textContent": "Welcome to the course."},
                        {"lessonID": 4, "title": "Lesson 1", "textContent": "We are starting with Lesson 1."} ]

        for data in mathLessons:
            lesson = session.get(Lesson, data["lessonID"])

            if lesson is None:
                lesson = Lesson(lessonID=data["lessonID"], sectionID=section2.sectionID, title=data["title"], textContent=data["textContent"])
                session.add(lesson)
            else:
                lesson.sectionID = section2.sectionID
                lesson.title = data["title"]
                lesson.textContent = data["textContent"]
        

        # Add or update some assignments (Test Course)
        testAssignments = [{"assignmentID": 1, "title": "Write a paragraph", "textContent": "Write a paragraph about summer", "pointValue": 10, "dueDate": datetime(2026, 10, 1, 23, 59)}]

        for data in testAssignments:
            assignment = session.get(Assignment, data["assignmentID"])

            if assignment is None:
                assignment = Assignment(assignmentID=data["assignmentID"], sectionID=section.sectionID, title=data["title"], textContent=data["textContent"], pointValue=data["pointValue"], dueDate=data["dueDate"])
                session.add(assignment)
            else:
                assignment.sectionID = section.sectionID
                assignment.title = data["title"]
                assignment.textContent = data["textContent"]
                assignment.pointValue=data["pointValue"]
                assignment.dueDate=data["dueDate"]

        # Add or update some assignments (Math course)
        mathAssignments = [{"assignmentID": 2, "title": "Solve equation", "textContent": "Solve the following equation: 2x=4", "pointValue": 10, "dueDate": datetime(2026, 10, 1, 23, 59)}]

        for data in mathAssignments:
            assignment = session.get(Assignment, data["assignmentID"])

            if assignment is None:
                assignment = Assignment(assignmentID=data["assignmentID"], sectionID=section2.sectionID, title=data["title"], textContent=data["textContent"], pointValue=data["pointValue"], dueDate=data["dueDate"])
                session.add(assignment)
            else:
                assignment.sectionID = section2.sectionID
                assignment.title = data["title"]
                assignment.textContent = data["textContent"]
                assignment.pointValue=data["pointValue"]
                assignment.dueDate=data["dueDate"]
        
        # Add Bob's enrollment to test section if it isn't there already
        enrollment = session.scalars(select(Enrollment).where(Enrollment.studentID == student.studentID, Enrollment.sectionID == section.sectionID)).first()

        if enrollment is None:
            enrollment = Enrollment(studentID=student.studentID, sectionID=section.sectionID)
            session.add(enrollment)

        # Add Travis' enrollment to math section if it isn't there already
        enrollment2 = session.scalars(select(Enrollment).where(Enrollment.studentID == student2.studentID, Enrollment.sectionID == section2.sectionID)).first()

        if enrollment2 is None:
            enrollment2 = Enrollment(studentID=student2.studentID, sectionID=section2.sectionID)
            session.add(enrollment2)
        
        
        # Add John as the teacher of test section if he isn't already
        sectionTeacher = session.get(SectionTeacher, (teacher.teacherID, section.sectionID))

        if sectionTeacher is None:
            session.add(SectionTeacher(teacherID=teacher.teacherID, sectionID=section.sectionID))

        # Add Travis as the teacher of math section if he isn't already
        sectionTeacher2 = session.get(SectionTeacher, (teacher2.teacherID, section2.sectionID))

        if sectionTeacher2 is None:
            session.add(SectionTeacher(teacherID=teacher2.teacherID, sectionID=section2.sectionID))
        
        session.commit()
