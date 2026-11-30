from db.SGO.SGO_init import LessonFile, AssignmentFile, Submission, SubmissionFile
from db.SGO.queries import getAssignmentsBySectionID, getSortedSubmissionsByStudentID
from flask import current_app
import os
import uuid
from werkzeug.utils import secure_filename


# Allowed extensions for files
ALLOWED_EXTENSIONS = {'pdf', 'ppt', 'pptx', 'doc', 'docx', 'txt', 'xls', 'xlsx', 'csv'}

# Max size of the file
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


# Prepare Gradebook List function
def prepareGradebookList(studentID, sectionID):
    assignments = getAssignmentsBySectionID(sectionID)
    
    # Get latest submission from each assignment
    latestSubs = []
    latestByAssignID = {}
    
    # gets all submissions of the student -- main reason for refactor
    allSubs = getSortedSubmissionsByStudentID(studentID)
    
    # saves only the latest submissions to dictionary
    for sub in allSubs:
        if sub.assignmentID not in latestByAssignID:
            latestByAssignID[sub.assignmentID] = sub
    
    # fill latestSubs to be parallel to assignments
    for assignment in assignments:
        latestSub = latestByAssignID.get(assignment.assignmentID)
        
        # if no submission found, create 'filler' instance
        if latestSub is None:
            latestSub = Submission(assignmentID=assignment.assignmentID, studentID=studentID, dateSubmitted=None, grade=None)
        
        latestSubs.append(latestSub)
        latestSub = None # reset
    
    # create gradebook list with (assignment, latestSub) tuples, sorted by assignmentID (ascending)
    gradebook = sorted(zip(assignments, latestSubs), key=lambda pair: pair[0].assignmentID)
    return gradebook

## ----- File System Functions -----------------------##



# -- Validation for file extension -- #

# Validate file extension
def validateFilesAllowNone(files):
    for file in files:
        if not file or not file.filename:
            continue

        filename = secure_filename(file.filename)
        if not filename or '.' not in filename:
            return f"'{file.filename}' has an invalid filename."
        
        
        file.seek(0, 2)
        fileSize = file.tell()
        file.seek(0)

        if fileSize > MAX_FILE_SIZE:
            return f"'{filename}' exceeds the 10 MB per-file limit."
        
        
        extension = filename.rsplit('.', 1)[1].lower()
        if extension not in ALLOWED_EXTENSIONS:
            return (f"'{filename}' is not an allowed file type. Please upload a supported document.")

    return None

# Validate submission file extension
def validateSubmissionFiles(files):
    for file in files:
        if not file or not file.filename:
            return "Please upload at least 1 supported file."

        filename = secure_filename(file.filename)
        if not filename or '.' not in filename:
            return f"'{file.filename}' has an invalid filename."
        
        
        file.seek(0, 2)
        fileSize = file.tell()
        file.seek(0)

        if fileSize > MAX_FILE_SIZE:
            return f"'{filename}' exceeds the 10 MB per-file limit."
        
        
        extension = filename.rsplit('.', 1)[1].lower()
        if extension not in ALLOWED_EXTENSIONS:
            return (f"'{filename}' is not an allowed file type. Please upload a supported document.")

    return None


# -- Saving files -- #
# Save LessonFiles
def saveLessonFiles(files, lessonID, sectionID, session):
    LESSON_FOLDER = current_app.config['LESSON_FOLDER']
    savedPaths = []
    
    try:
        for file in files:
            if not file or not file.filename:
                continue

            originalName = secure_filename(file.filename)

            if not originalName:
                continue

            storedName = f"{uuid.uuid4().hex}_{originalName}"

            filePath = os.path.join(LESSON_FOLDER, str(sectionID), str(lessonID), storedName)
            os.makedirs(os.path.join(LESSON_FOLDER, str(sectionID), str(lessonID)), exist_ok=True)

            file.save(filePath)
            savedPaths.append(filePath)

            session.add(LessonFile(lessonID=lessonID, originalName=originalName, storedName=storedName, lessonFilePath=filePath))
        
        return savedPaths
    
    except Exception:
        for filePath in savedPaths:
            if os.path.exists(filePath):
                os.remove(filePath)
        
        raise

# Save AssignmentFiles
def saveAssignmentFiles(files, assignmentID, sectionID, session):
    ASSIGNMENT_FOLDER = current_app.config['ASSIGNMENT_FOLDER']
    savedPaths = []
    
    try:
        for file in files:
            if not file or not file.filename:
                continue

            originalName = secure_filename(file.filename)

            if not originalName:
                continue

            storedName = f"{uuid.uuid4().hex}_{originalName}"

            filePath = os.path.join(ASSIGNMENT_FOLDER, str(sectionID), str(assignmentID), storedName)
            os.makedirs(os.path.join(ASSIGNMENT_FOLDER, str(sectionID), str(assignmentID)), exist_ok=True)

            file.save(filePath)
            savedPaths.append(filePath)

            session.add(AssignmentFile(assignmentID=assignmentID, originalName=originalName, storedName=storedName, assignmentFilePath=filePath))
        
        return savedPaths
    
    except Exception:
        for filePath in savedPaths:
            if os.path.exists(filePath):
                os.remove(filePath)
        
        raise

# Save SubmissionFiles
def saveSubmissionFiles(files, submissionID, assignmentID, session):
    SUBMISSION_FOLDER = current_app.config['SUBMISSION_FOLDER']
    savedPaths = []
    
    try:
        for file in files:
            if not file or not file.filename:
                continue

            originalName = secure_filename(file.filename)

            if not originalName:
                continue

            storedName = f"{uuid.uuid4().hex}_{originalName}"

            filePath = os.path.join(SUBMISSION_FOLDER, str(assignmentID), str(submissionID), storedName)
            os.makedirs(os.path.join(SUBMISSION_FOLDER, str(assignmentID), str(submissionID)), exist_ok=True)

            file.save(filePath)
            savedPaths.append(filePath)

            session.add(SubmissionFile(submissionID=submissionID, originalName=originalName, storedName=storedName, submissionFilePath=filePath))
        return savedPaths
    
    except Exception:
        for filePath in savedPaths:
            if os.path.exists(filePath):
                os.remove(filePath)
        
        raise
