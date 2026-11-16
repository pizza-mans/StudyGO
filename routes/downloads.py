from flask import Blueprint, abort, send_file
from flask_login import current_user, login_required
from auth_helpers import (
    teacherCanAccessLessonFile,
    teacherCanAccessAssignmentFile,
    teacherCanAccessSubmissionFile,
    studentCanAccessLessonFile,
    studentCanAccessAssignmentFile,
    studentCanAccessSubmissionFile)
from SGO_queries import (
    getLessonFileByID, 
    getAssignmentFileByID, 
    getSubmissionFileByID)


downloads_bp = Blueprint("downloads", __name__)


@downloads_bp.route('/LessonFile/<int:lessonFileID>/Download')
@login_required
def downloadLessonFile(lessonFileID):
    # AUTH: confirm logged in user has access to the lesson that this file is attached to, abort with forbidden request if not
    if current_user.role == "student":
        if not studentCanAccessLessonFile(current_user.userID, lessonFileID):
            abort(403)
    else:
        if not teacherCanAccessLessonFile(current_user.userID, lessonFileID):
            abort(403)
    
    
    lessonFile = getLessonFileByID(lessonFileID)

    if lessonFile is None:
        abort(404)
    
    return send_file(lessonFile.lessonFilePath, as_attachment=True, download_name=lessonFile.originalName)


@downloads_bp.route('/AssignmentFile/<int:assignmentFileID>/Download')
@login_required
def downloadAssignmentFile(assignmentFileID):
    # AUTH: confirm logged in user has access to the assignment that this file is attached to, abort with forbidden request if not
    if current_user.role == "student":
        if not studentCanAccessAssignmentFile(current_user.userID, assignmentFileID):
            abort(403)
    else:
        if not teacherCanAccessAssignmentFile(current_user.userID, assignmentFileID):
            abort(403)
    
    
    assignmentFile = getAssignmentFileByID(assignmentFileID)

    if assignmentFile is None:
        abort(404)
    
    return send_file(assignmentFile.assignmentFilePath, as_attachment=True, download_name=assignmentFile.originalName)


@downloads_bp.route('/SubmissionFile/<int:submissionFileID>/Download')
@login_required
def downloadSubmissionFile(submissionFileID):
    # AUTH: confirm logged in user has access to the submission that this file is attached to, abort with forbidden request if not
    if current_user.role == "student":
        if not studentCanAccessSubmissionFile(current_user.userID, submissionFileID):
            abort(403)
    else:
        if not teacherCanAccessSubmissionFile(current_user.userID, submissionFileID):
            abort(403)
    
    
    submissionFile = getSubmissionFileByID(submissionFileID)

    if submissionFile is None:
        abort(404)
    
    return send_file(submissionFile.submissionFilePath, as_attachment=True, download_name=submissionFile.originalName)