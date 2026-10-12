import sqlite3

# FOR TESTING
def printList(listv):
    print("-[", end="")
    for i in listv:
        print(i, ", ", end="", sep="")
    print("]-")



# Connect to StudyGO.db
#connection = sqlite3.connect("StudyGO.db", check_same_thread=False)
#cursor = connection.cursor()

# Returns list of all course section IDs that student with given ID is enrolled in
def dbListCourseSectionIDsStudentID(studentIDv):
    courseSectionIDs = []

    for row in cursor.execute(f"SELECT sectionID FROM Enrollment WHERE studentID={studentIDv}"):
        courseSectionIDs.append(row)

    courseSectionIDsFinal = []
    for i in range(len(courseSectionIDs)):
        courseSectionIDsFinal.append(courseSectionIDs[i][0])

    return courseSectionIDsFinal

# Returns courseID with given sectionID
def dbValueCourseIDsectionID(sectionIDv):
    courseID = 0
    for row in cursor.execute(f"SELECT courseID FROM CourseSection WHERE sectionID={sectionIDv}"):
        courseID = row[0]

    return courseID

# Returns list with information about course with given course ID
# [CourseID, name, description]
def dbListInfoCourseID(courseIDv):
    information = []
    for row in cursor.execute(f"SELECT courseID, name, description FROM Course WHERE courseID={courseIDv}"):
        information.append(row[0])
        information.append(row[1])
        information.append(row[2])

    return information

# Returns list of all lessonIDs in database
def dbListAllLessonIDs():
    allLessonIDs = []

    for row in cursor.execute(f"SELECT lessonID FROM Lesson ORDER BY lessonID"):
        allLessonIDs.append(row[0])
        
    return allLessonIDs

# Returns list of lessonIDs that belong to particular sectionID
def dbListLessonIDsectionID(sectionIDv):
    lessonIDs = []

    for row in cursor.execute(f"SELECT lessonID FROM Lesson WHERE sectionID={sectionIDv}"):
        lessonIDs.append(row)

    lessonIDsFinal = []
    for i in range(len(lessonIDs)):
        lessonIDsFinal.append(lessonIDs[i][0])

    return lessonIDsFinal

# Return list with information about lesson with given lessonID
# [title, textContent]
def dbListListInfoLessonID(lessonIDv):
    information = []
    for row in cursor.execute(f"SELECT title, textContent FROM Lesson WHERE lessonID={lessonIDv}"):
        information.append(row[0])
        information.append(row[1])

    return information

# Returns list of lists with lessonID, title, and textContent
def dbListLessonIDtitleTextContent():
    allRecords = []
    for row in cursor.execute(f"SELECT lessonID, title, textContent FROM Lesson ORDER BY lessonID"):
        setL = []
        setL.append(row[0])
        setL.append(row[1])
        setL.append(row[2])

        allRecords.append(setL)
    return allRecords

connection.close()