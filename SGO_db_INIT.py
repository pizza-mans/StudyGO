# imports
from datetime import datetime
from sqlalchemy import create_engine, String, ForeignKey, Text, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

# connect to db
engine = create_engine("sqlite:///SGO.db", echo=True)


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
    title: Mapped[str] = mapped_column(String(50), unique=True)
    textContent: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # many Lessons have 1 courseSection
    courseSection: Mapped["CourseSection"] = relationship(back_populates="lessons")
    
    # 1 Lesson has many lessonFiles
    lessonFiles: Mapped[list["LessonFile"]] = relationship(back_populates="lesson")


class LessonFile(Base):
    __tablename__ = "LessonFiles"
    lessonFileID: Mapped[int] = mapped_column(primary_key=True)
    lessonID: Mapped[int] = mapped_column(ForeignKey("Lessons.lessonID"))
    lessonFilePath: Mapped[str] = mapped_column(String(255))
    
    # many LessonFiles have 1 lesson
    lesson: Mapped["Lesson"] = relationship(back_populates="lessonFiles")


class Assignment(Base):
    __tablename__ = "Assignments"
    assignmentID: Mapped[int] = mapped_column(primary_key=True)
    sectionID: Mapped[int] = mapped_column(ForeignKey("CourseSections.sectionID"))
    title: Mapped[str] = mapped_column(String(50), unique=True)
    textContent: Mapped[str | None] = mapped_column(Text, nullable=True)
    pointValue: Mapped[int] = mapped_column()
    dueDate: Mapped[datetime] = mapped_column(DateTime)
    
    # many Assignments have 1 courseSection
    courseSection: Mapped["CourseSection"] = relationship(back_populates="assignments")
    
    # 1 Assignment has many assignmentFiles
    assignmentFiles: Mapped[list["AssignmentFile"]] = relationship(back_populates="assignment")
    
    # 1 Assignment has many submissions
    submissions: Mapped[list["Submission"]] = relationship(back_populates="assignment")


class AssignmentFile(Base):
    __tablename__ = "AssignmentFiles"
    assignmentFileID: Mapped[int] = mapped_column(primary_key=True)
    assignmentID: Mapped[int] = mapped_column(ForeignKey("Assignments.assignmentID"))
    assignmentFilePath: Mapped[str] = mapped_column(String(255))
    
    # many AssignmentFiles have 1 assignment
    assignment: Mapped["Assignment"] = relationship(back_populates="assignmentFiles")


class Submission(Base):
    __tablename__ = "Submissions"
    submissionID: Mapped[int] = mapped_column(primary_key=True)
    assignmentID: Mapped[int] = mapped_column(ForeignKey("Assignments.assignmentID"))
    studentID: Mapped[int] = mapped_column(ForeignKey("Students.studentID"))
    dateSubmitted: Mapped[datetime] = mapped_column(DateTime)
    grade: Mapped[int | None] = mapped_column(nullable=True)
    
    # many Submissions have 1 student
    student: Mapped["Student"] = relationship(back_populates="submissions")
    
    # many Submissions have 1 assignment
    assignment: Mapped["Assignment"] = relationship(back_populates="submissions")
    
    # 1 Submission has many submissionFiles
    submissionFiles: Mapped[list["SubmissionFile"]] = relationship(back_populates="submission")
    


class SubmissionFile(Base):
    __tablename__ = "SubmissionFiles"
    submissionFileID: Mapped[int] = mapped_column(primary_key=True)
    submissionID: Mapped[int] = mapped_column(ForeignKey("Submissions.submissionID"))
    submissionFilePath: Mapped[str] = mapped_column(String(255))
    
    # many SubmissionFiles have 1 submission
    submission: Mapped["Submission"] = relationship(back_populates="submissionFiles")
    




# create database
if __name__ == '__main__':
    Base.metadata.create_all(engine)