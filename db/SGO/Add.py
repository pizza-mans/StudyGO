# imports
from datetime import datetime
from multiprocessing.context import assert_spawning
from sqlalchemy import create_engine, String, ForeignKey, Text, DateTime, select, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker
from werkzeug.security import generate_password_hash

# connect to db
engine = create_engine("sqlite:///SGO.db")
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
    
    # title and sectionID together must be unique
    __table_args__ = (UniqueConstraint("sectionID", "title", name="uq_lesson_sectionID_title"),)
    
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
    
    # title and sectionID together must be unique
    __table_args__ = (UniqueConstraint("sectionID", "title", name="uq_assign_sectionID_title"),)
    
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
    







def menu():
    print('------ Select option ------')
    print('------- CREATE NEW --------')
    print('1. Course')
    print('2. Student')
    print('3. Teacher')
    print('4. Section')
    print('5. Enrollment')
    print('6. Teacher section')
    print('7. Exit')

def getOption():
    option = int(input('Option: '))
    return option

def validateOption(min, max, option):
    if option > max or option < min:
        return False
    else:
        return True

# create database
if __name__ == '__main__':
    Base.metadata.create_all(engine)
    
    while True:
        menu()
        option = getOption()
        while (validateOption(1,7, option) == False):
            option = getOption()
        print()
        with SessionSGO() as session:
            # Create course
            if option == 1:
                courseName = input('Enter course name: ')
                courseDescription = input('Enter course description: ')

                course = Course(name=courseName, description=courseDescription)
                session.add(course)
                session.flush()
                session.commit()

            # Create student
            elif option == 2:
                    firstName = input('Enter first name: ')
                    lastName = input('Enter last name: ')
                    email = input('Enter email: ')
                    username = input('Enter username: ')
                    password = input('Enter password: ')

                    student = Student(firstName=firstName, lastName=lastName, email=email, username=username, passwordHash=generate_password_hash(password))
                    session.add(student)
                    session.flush()
                    session.commit()
            # Create teacher
            elif option == 3:
                with SessionSGO() as session:
                    firstName = input('Enter first name: ')
                    lastName = input('Enter last name: ')
                    email = input('Enter email: ')
                    username = input('Enter username: ')
                    password = input('Enter password: ')

                    teacher = Teacher(firstName=firstName, lastName=lastName, email=email, username=username, passwordHash=generate_password_hash(password))
                    session.add(teacher)
                    session.flush()
                    session.commit()
       
        
            # Create section
            elif option == 4:
                courseID = int(input('Enter course ID: '))
                # Check is ID correct
                while session.get(Course, courseID) is None:
                    courseID = int(input('Wrong course ID. Enter correct courseID: '))

                sectionNumber = input('Enter section number: ')
                section = CourseSection(courseID=courseID, sectionNumber=sectionNumber)

                session.add(section)
                session.flush()
                session.commit()
        
            # Create enrollment for student
            elif option == 5:
                studentID = int(input('Enter ID of the student you want to enroll: '))
                # Check is ID correct
                while session.get(Student, studentID) is None:
                    studentID = int(input('Wrong student ID. Enter correct studentID: '))

                student = session.get(Student, studentID)
                print()
                print('-- Student you want to enroll --')
                print('ID:', student.studentID)
                print('First Name:', student.firstName)
                print('Last Name:', student.lastName)
                print('--------------------------------')
                print()

                sectionID = int(input('Enter ID of the section in which you want enroll the student: '))

                # Check is ID correct
                while session.get(CourseSection, sectionID) is None:
                    sectionID = int(input('Wrong section ID. Enter correct sectionID: '))

                enrollment = session.scalars(select(Enrollment).where(Enrollment.studentID == student.studentID, Enrollment.sectionID == sectionID)).first()

                if enrollment is None:
                    enrollment = Enrollment(studentID=student.studentID, sectionID=sectionID)
                    session.add(enrollment)
                else:
                    print('The student is already enrolled in this section')
                session.commit()
        
            # Add teacher to section
            elif option == 6:
                teacherID = int(input('Enter ID of the teacher you want to add to section: '))
                print()
                teacher = session.get(Teacher, teacherID)
                print('-- Teacher you want to add to section --')
                print('ID:', teacher.teacherID)
                print('First Name:', teacher.firstName)
                print('Last Name:', teacher.lastName)
                print('--------------------------------')
                print()

                # Check is ID correct
                while session.get(Teacher, teacherID) is None:
                    teacherID = int(input('Wrong teacher ID. Enter correct teacherID: '))


                sectionID = int(input('Enter ID of the section in which you want to add the teacher: '))

                # Check is ID correct
                while session.get(CourseSection, sectionID) is None:
                    sectionID = int(input('Wrong section ID. Enter correct sectionID: '))

                sectionTeacher = session.get(SectionTeacher, (teacherID, sectionID))

                if sectionTeacher is None:
                    session.add(SectionTeacher(teacherID=teacherID, sectionID=sectionID))
                else:
                    print('The teacher is already present in this section')
                session.commit()
            

            elif option == 7:
                session.commit()
                break
        session.commit()

        print()