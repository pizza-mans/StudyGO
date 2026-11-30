from flask import render_template, url_for, abort, redirect, flash
from flask_login import UserMixin, current_user, login_user, login_required
from db.SGO.SGO_init import SessionSGO, Student, Teacher, Enrollment, SectionTeacher, Submission
from db.SGO.queries import getLessonByID, getAssignmentByID, getSubmissionByID, getLessonFileByID, getAssignmentFileByID, getSubmissionFileByID, getMostRecentSubmissionOfStudentForAssignment
from db.SGO.forms import LoginForm
from werkzeug.security import check_password_hash
from sqlalchemy import select
from functools import wraps

## ------------------------- Authentication --------------------- ##

# user wrapper class
class StudyGOUser(UserMixin):
    def __init__(self, role, userID, username, firstName, lastName):
        self.role = role
        self.userID = int(userID)
        self.username = username
        self.firstName = firstName
        self.lastName = lastName

    def get_id(self):
        return f"{self.role}:{self.userID}"

# role_required decorator for auth
def role_required(required_role):
    def decorator(view_function):
        @wraps(view_function)
        @login_required
        def wrapped(*args, **kwargs):
            if current_user.role != required_role:
                abort(403)
            return view_function(*args, **kwargs)
        return wrapped
    return decorator

# decorator to verify current user's userID matches userID in url (studentID or teacherID)
def current_user_matches(ID_in_url):
    def decorator(view_function):
        @wraps(view_function)
        def wrapped(*args, **kwargs):
            if kwargs.get(ID_in_url) != current_user.userID:
                abort(403)

            return view_function(*args, **kwargs)
        return wrapped
    return decorator

# decorator to verify current user is in the section specified by sectionID in url
def current_user_is_in(sectionID_in_url):
    def decorator(view_function):
        @wraps(view_function)
        def wrapped(*args, **kwargs):
            if current_user.role == "student":
                if not studentIsEnrolledInSection(current_user.userID, kwargs.get(sectionID_in_url)):
                    abort(403)
            elif current_user.role == "teacher":
                if not teacherIsAssignedSection(current_user.userID, kwargs.get(sectionID_in_url)):
                    abort(403)
            else:
                abort(403)
            
            return view_function(*args, **kwargs)
        return wrapped
    return decorator

# decorator to verify current user's access to a lesson of lessonID or assignment of assignmentID
def current_user_can_access(ID_in_url, checkFunction):
    def decorator(view_function):
        @wraps(view_function)
        def wrapped(*args, **kwargs):
            if not checkFunction(current_user.userID, kwargs.get(ID_in_url)):
                abort(403)

            return view_function(*args, **kwargs)
        return wrapped
    return decorator

# decorator to verify current user's permission to download a lessonFile, assignmentFile, or submissionFile
def current_user_can_download(fileID_in_url, checkFunctionS, checkFunctionT):
    def decorator(view_function):
        @wraps(view_function)
        def wrapped(*args, **kwargs):
            if current_user.role == "student":
                if not checkFunctionS(current_user.userID, kwargs.get(fileID_in_url)):
                    abort(403)
            elif current_user.role == "teacher":
                if not checkFunctionT(current_user.userID, kwargs.get(fileID_in_url)):
                    abort(403)
            else:
                abort(403)
            
            return view_function(*args, **kwargs)
        return wrapped
    return decorator

# decorator to handle other 2 argument AUTH checks
def verify(checkFunction, ID1_in_url, ID2_in_url):
    def decorator(view_function):
        @wraps(view_function)
        def wrapped(*args, **kwargs):
            if not checkFunction(kwargs.get(ID1_in_url), kwargs.get(ID2_in_url)):
                if checkFunction == submissionIsMostRecent:
                    flash("A more recent submission for this assignment exists.", "error")
                    return redirect(url_for('teacher.submissionFeedT2', sectionID=kwargs.get("sectionID"), teacherID=kwargs.get("teacherID"), assignmentID=kwargs.get("assignmentID")))
                elif checkFunction == studentHasNoGradeForAssignment:
                    flash("A submission for this assignment has already been graded.", "error")
                    return redirect(url_for('student.assignmentView', sectionID=kwargs.get("sectionID"), studentID=kwargs.get("studentID"), assignmentID=kwargs.get("assignmentID")))
                else:
                    abort(403)
                
            return view_function(*args, **kwargs)
        return wrapped
    return decorator




def handleLogin(role):
    form = LoginForm()

    if form.validate_on_submit():

        model = Student if role == "student" else Teacher

        with SessionSGO() as session:
            account = session.scalar(select(model).where(model.username == form.username.data.strip()))

            if (account is not None and account.passwordHash and check_password_hash(account.passwordHash, form.password.data)):
                userID = (account.studentID if role == "student" else account.teacherID)

                user = StudyGOUser(role, userID, account.username, account.firstName, account.lastName)
            else:
                user = None

        if user is not None:
            login_user(user)
            
            if role == "student":
                return redirect(url_for('student.courseFeed', studentID=userID))
            else:
                return redirect(url_for('teacher.courseFeedT', teacherID=userID))
        
        flash("Invalid username or password.", "error")

    return render_template("forms/LoginForm.html", form=form, role=role)






# ----- Role/section Access Checks ------- ##
# teacher/section access check
def teacherIsAssignedSection(teacherID, sectionID):
    with SessionSGO() as session:
        result = session.scalar(select(SectionTeacher.sectionID).where(SectionTeacher.teacherID == teacherID, SectionTeacher.sectionID == sectionID))

    return result is not None

# student/section access check
def studentIsEnrolledInSection(studentID, sectionID):
    with SessionSGO() as session:
        result = session.scalar(select(Enrollment.sectionID).where(Enrollment.studentID == studentID, Enrollment.sectionID == sectionID))

    return result is not None



# ----- Lesson/assignment/submission belonging to section check ------- ##

# lesson belongs to section check
def lessonBelongsToSection(lessonID, sectionID):
    lesson = getLessonByID(lessonID)
    
    if lesson is not None:
        return lesson.sectionID == sectionID
    else:
        return abort(404)

# assignment belongs to section check
def assignmentBelongsToSection(assignmentID, sectionID):
    assignment = getAssignmentByID(assignmentID)
    
    if assignment is not None:
        return assignment.sectionID == sectionID
    else:
        return abort(404)

# submission belongs to student check
def submissionBelongsToStudent(submissionID, studentID):
    submission = getSubmissionByID(submissionID)
    
    if submission is not None:
        return submission.studentID == studentID
    else:
        return abort(404)

# submission is students most recent submission for assignment
def submissionIsMostRecent(studentID, submissionID):
    subToCheck = getSubmissionByID(submissionID)
    
    mostRecentSub = getMostRecentSubmissionOfStudentForAssignment(studentID, subToCheck.assignmentID)
    
    return subToCheck.submissionID == mostRecentSub.submissionID




# ------ Teacher access to lesson/assignment check ---- ##

# teacher has access to lesson check
def teacherCanAccessLesson(teacherID, lessonID):
    lesson = getLessonByID(lessonID)
    
    if lesson is not None:
        return teacherIsAssignedSection(teacherID, lesson.sectionID)
    else: 
        return abort(404)

# teacher has access to assignment check
def teacherCanAccessAssignment(teacherID, assignmentID):
    assignment = getAssignmentByID(assignmentID)
    
    if assignment is not None:
        return teacherIsAssignedSection(teacherID, assignment.sectionID)
    else:
        return abort(404)





# ------ Teacher/student access to file check -------- ##

# TEACHER

# teacher has access to lesson file check
def teacherCanAccessLessonFile(teacherID, lessonFileID):
    lessonFile = getLessonFileByID(lessonFileID)
    
    if lessonFile is not None:
        return teacherCanAccessLesson(teacherID, lessonFile.lessonID)
    else:
        abort(404)

# teacher has access to assignment file check
def teacherCanAccessAssignmentFile(teacherID, assignmentFileID):
    assignmentFile = getAssignmentFileByID(assignmentFileID)
    
    if assignmentFile is not None:
        return teacherCanAccessAssignment(teacherID, assignmentFile.assignmentID)
    else:
        abort(404)

# teacher has access to submission file check
def teacherCanAccessSubmissionFile(teacherID, submissionFileID):
    submissionFile = getSubmissionFileByID(submissionFileID)
    
    if submissionFile is not None:
        submission = getSubmissionByID(submissionFile.submissionID)
        
        if submission is not None:
            return teacherCanAccessAssignment(teacherID, submission.assignmentID)
        else: 
            return False
    else:
        abort(404)




# STUDENT

# student has access to lesson file check
def studentCanAccessLessonFile(studentID, lessonFileID):
    lessonFile = getLessonFileByID(lessonFileID)
    
    if lessonFile is not None:
        lesson = getLessonByID(lessonFile.lessonID)
        
        if lesson is not None:
            return studentIsEnrolledInSection(studentID, lesson.sectionID)
        else: 
            return False
    else:
        abort(404)

# student has access to assignment file check
def studentCanAccessAssignmentFile(studentID, assignmentFileID):
    assignmentFile = getAssignmentFileByID(assignmentFileID)
    
    if assignmentFile is not None:
        assignment = getAssignmentByID(assignmentFile.assignmentID)
        
        if assignment is not None:
            return studentIsEnrolledInSection(studentID, assignment.sectionID)
        else: 
            return False
    else:
        abort(404)

# student has access to submission file check
def studentCanAccessSubmissionFile(studentID, submissionFileID):
    submissionFile = getSubmissionFileByID(submissionFileID)
    
    if submissionFile is not None:
        return submissionBelongsToStudent(submissionFile.submissionID, studentID)
    else:
        abort(404)



# student has no graded submission for assignment check
def studentHasNoGradeForAssignment(studentID, assignmentID):
    with SessionSGO() as session:
        gradedSubmission = session.scalar(select(Submission).where(Submission.studentID == studentID, Submission.assignmentID == assignmentID, 
                                                                    Submission.grade.is_not(None)))
    
    return gradedSubmission is None