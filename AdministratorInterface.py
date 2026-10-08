# Connect to main database

# Replace path
import sqlite3

# Change path to your own
connect = sqlite3.connect("C:\Capstone\Github\SQLite\MainDatabase\StudyGO.db")
cursor = connect.cursor()

# Conventions
# Place "menu" before name of function that will display menu for something
# Place "db" before name of function that will directly interact with SQLite database


# ================ PROBABLY WILL BE INTERFACES TO WEB ================
# GET DATA
# Probably will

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

# Returns list of lessonIDs that belong to particular sectionID
def dbListLessonIDsectionID(sectionIDv):
    lessonIDs = []

    for row in cursor.execute(f"SELECT lessonID FROM Lesson WHERE sectionID={sectionIDv}"):
        lessonIDs.append(row)

    lessonIDsFinal = []
    for i in range(len(lessonIDs)):
        lessonIDsFinal.append(lessonIDs[i][0])

    return lessonIDsFinal

# Return list with information about lesson with given lessonID'
# [title, textContent]
def dbListListInfoLessonID(lessonIDv):
    information = []
    for row in cursor.execute(f"SELECT title, textContent FROM Lesson WHERE lessonID={lessonIDv}"):
        information.append(row[0])
        information.append(row[1])

    return information






#  ================ SQLite functions ==================
# VIEW
# View all students
def dbViewAllStudents():
    #"ID    First Name    Last Name     Email   Username"
    print(f"ID \tFirst Name\tLast Name \tEmail\t\tUsername")

    for row in cursor.execute("SELECT studentID, firstName, lastName, email, username FROM Student"):
        print(f"{row[0]}\t{row[1]}\t\t{row[2]}\t{row[3]}\t{row[4]}")

# View all courses
def dbViewAllCourses():
    #"ID    Name    Description"
    # 1     MATH    Introductory algebra
    print(f"ID\tFName\tDescription")

    for row in cursor.execute("SELECT courseID, name, description FROM Course"):
        print(f"{row[0]}\t{row[1]}\t{row[2]}")
# ADD
# Add student
def dbAddStudent():
    firstName = input("Enter student's first name: ")
    lastName = input("Enter student's last name: ")
    email = input("Enter student's email address: ")
    username = input("Enter student's username: ")
    passwordHash = "ABCD123"

    # Get new ID
    allIDs = []
    for row in cursor.execute("SELECT studentID FROM Student ORDER BY studentID"):
        allIDs.append(row)

    print(allIDs)
    nextID = 0

    
    if len(allIDs) != 0:
        nextID = max(allIDs[0]) + 1
    else:
        nextID = 1

    
    print("Generated")
    print(nextID)
    particularStudent = ({"ID": nextID,
                          "firstName": firstName,
                          "lastName": lastName,
                          "email": email,
                          "username": username,
                          "passwordHash": passwordHash
                          })

    # Insert into database
    cursor.execute("INSERT INTO Student VALUES (:ID, :firstName, :lastName, :email, :username, :passwordHash)", particularStudent)
    connect.commit()

# Add teacher
def dbAddTeacher():
    firstName = input("Enter teacher's first name: ")
    lastName = input("Enter teacher's last name: ")
    email = input("Enter teacher's email address: ")
    username = input("Enter teacher's username: ")
    passwordHash = "ABCD123"

    # Get new ID
    allIDs = []
    for row in cursor.execute("SELECT teacherID FROM Teacher ORDER BY teacherID"):
        allIDs.append(row)
    nextID = 0
    if len(allIDs) != 0:
        nextID = max(allIDs[0]) + 1
    else:
        nextID = 1

    particularTeacher = ({"ID": nextID,
                          "firstName": firstName,
                          "lastName": lastName,
                          "email": email,
                          "username": username,
                          "passwordHash": passwordHash
                          })

    # Insert into database
    cursor.execute("INSERT INTO Teacher VALUES (:ID, :firstName, :lastName, :email, :username, :passwordHash)", particularTeacher)
    connect.commit()

# Add course
def dbAddCourse():
    courseName = input("Enter course name: ")
    courseDesc = input("Enter course description: ")

    # Get new ID
    allIDs = []
    for row in cursor.execute("SELECT courseID FROM Course ORDER BY courseID"):
        allIDs.append(row)
    nextID = 0
    if len(allIDs) != 0:
        nextID = max(allIDs[0]) + 1
    else:
        nextID = 1

    particularCourse = ({"ID": nextID,
                          "courseName": courseName,
                          "courseDesc": courseDesc
                          })

    # Insert into database
    cursor.execute("INSERT INTO Course VALUES (:courseName. :courseDesc)", particularCourse)
    connect.commit()

# Add section
def dbAddSection():
    courseName = input("Enter teacher ID: ")
    courseDesc = input("Enter sectionID: ")

    # Get new ID
    allIDs = []
    for row in cursor.execute("SELECT sectionID FROM CourseSection ORDER BY sectionID"):
        allIDs.append(row)
    nextID = 0
    if len(allIDs) != 0:
        nextID = max(allIDs[0]) + 1
    else:
        nextID = 1

    particularSection = ({"ID": nextID,
                          "courseName": courseName,
                          "courseDesc": courseDesc
                          })

    # Insert into database
    cursor.execute("INSERT INTO Course VALUES (:courseName. :courseDesc)", particularSection)
    connect.commit()

# Add lesson
def dbAddLesson():
    sectionID = int(input("Enter section ID: "))
    title = input("Enter title for the lesson: ")
    textContent = input("Enter content: ")

    # Get new ID
    allIDs = []
    for row in cursor.execute("SELECT lessonID FROM Lesson ORDER BY lessonID"):
        allIDs.append(row)
    nextID = 0
    if len(allIDs) != 0:
        nextID = max(allIDs[0]) + 1
    else:
        nextID = 1

    particularLesson = ({"ID": nextID,
                          "sectionID": sectionID,
                          "title": title,
                          "textContent": textContent
                          })

    # Insert into database
    cursor.execute("INSERT INTO Lesson VALUES (:ID, :sectionID, :title, :textContent)", particularLesson)
    connect.commit()

# Add assignment
def dbAddAssignment():
    sectionID = int(input("Enter section ID: "))
    title = input("Enter title for the assignment: ")
    textContent = input("Enter content: ")
    pointValue = int("Enter point value : ")
    dueDate = input("Enter due date in the format MM/DD/YYYY: ")

    # Get new ID
    allIDs = []
    for row in cursor.execute("SELECT assignmentID FROM Assignment ORDER BY assignmentID"):
        allIDs.append(row)
    nextID = 0
    if len(allIDs) != 0:
        nextID = max(allIDs[0]) + 1
    else:
        nextID = 1

    particularAssignment = ({"ID": nextID,
                         "sectionID": sectionID,
                         "title": title,
                         "textContent": textContent,
                         "pointValue": pointValue,
                         "dueDate": dueDate
                          })

    # Insert into database
    cursor.execute("INSERT INTO Teacher VALUES (:ID, :sectionID, :title, :textContent, :pointValue, :dueDate)", particularAssignment)
    connect.commit()

# Add submission
def dbAddSubmission():
    assignmentID = int(input("Enter assignment ID: "))
    studentID = int(input("Enter student ID: "))
    dateSubmitted = input("Enter date submitted: ")
    grade = 0

    # Get new ID
    allIDs = []
    for row in cursor.execute("SELECT submissionID FROM Submission ORDER BY submissionID"):
        allIDs.append(row)
    nextID = 0
    if len(allIDs) != 0:
        nextID = max(allIDs[0]) + 1
    else:
        nextID = 1

    particularSubmission = ({"ID": nextID,
                         "assignmentID": assignmentID,
                         "studentID": studentID,
                         "dateSubmitted": dateSubmitted,
                         "grade": grade
                          })

    # Insert into database
    cursor.execute("INSERT INTO Teacher VALUES (:ID, :assignmentID, :studentID, :dateSubmitted, :grade)", particularSubmission)
    connect.commit()

# ========================== Menus and internal functions ==========
# Menu that shows options that user can shoose based on what he wants to do
# with the database
def menu():
    print("== Menu Options ==")
    print("Choose type of action that you want to do towards the database")
    print("1. View")
    print("2. Add")
    print("3. Change")
    print("4. Delete")
    print("5. Find")
    print("6. Reset")
    print("7. Backup")

# Options to view menu
def menuView():
    print("=== View ===")
    print("Choose what you want to view")
    print("1. Students")
    print("2. Teachers")
    print("3. Courses")
    print("4. Sections for teachers")
    print("5. Enrollment")
    print("6. Course sections")
    print("7. Lessons")
    print("8. Assignments")
    print("9. Assignment files")
    print("10. Submissions")
    print("11. Submission files")

# Options to add menu
def menuAdd():
    print("=== Add ===")
    print("Choose what you want to add")
    print("1. Students")
    print("2. Teachers")
    print("3. Courses")
    print("4. Sections for teachers")
    print("5. Enrollment")
    print("6. Course sections")
    print("7. Lessons")
    print("8. Assignments")
    print("9. Assignment files")
    print("10. Submissions")
    print("11. Submission files")

# Function that gets option.
def getOption():
    option = int(input("Option: "))
    return option

# Function to validate option. Min means lowest available option, max means
# highest available option"). Return false if option is not within range
def validateOption(minv, maxv, option):
    if option < minv or option > maxv:
        return False
    else:
        return True

# Main function
def main():
    menu()
    option = getOption()
    while validateOption(1,7,option) == False:
        print("Please enter correct option: ")
        option = getOption()

    print()
    
    # VIEW
    if option == 1:
        menuView()
        optionMenuView = getOption()

        while validateOption(1,11,optionMenuView) == False:
            print("Please enter correct option: ")
            optionMenuView = getOption()

        print()
        if optionMenuView == 1:
            dbViewAllStudents()

    # ADD
    elif option == 2:
        menuAdd()
        optionMenuAdd = getOption()
        while validateOption(1,11,optionMenuAdd) == False:
            print("Please enter correct option: ")

        if optionMenuAdd == 1:
            dbAddStudent()
        elif optionMenuAdd == 2:
            dbAddTeacher()
        elif optionMenuAdd == 3:
            dbAddCourse()
        elif optionMenuAdd == 4:
            dbAddSection()
        elif optionMenuAdd == 5:
            dbAddEnrollment()
        elif optionMenuAdd == 6:
            dbAddCourseSection
        elif optionMenuAdd == 7:
            dbAddLesson()
        elif optionMenuAdd == 8:
            dbAddAssignment()
        elif optionMenuAdd == 10:
            dbAddSubmission()

# Start
main()

