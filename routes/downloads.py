from flask import Blueprint, abort, send_file
from flask_login import current_user, login_required
from helpers.auth import (
    current_user_can_download,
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
@current_user_can_download("lessonFileID", studentCanAccessLessonFile, teacherCanAccessLessonFile)
def downloadLessonFile(lessonFileID):
    lessonFile = getLessonFileByID(lessonFileID)

    if lessonFile is None:
        abort(404)
    
    return send_file(lessonFile.lessonFilePath, as_attachment=True, download_name=lessonFile.originalName)


@downloads_bp.route('/AssignmentFile/<int:assignmentFileID>/Download')
@login_required
@current_user_can_download("assignmentFileID", studentCanAccessAssignmentFile, teacherCanAccessAssignmentFile)
def downloadAssignmentFile(assignmentFileID", ):
    assignmentFile = getAssignmentFileByID(assignmentFileID)

    if assignmentFile is None:
        abort(404)
    
    return send_file(assignmentFile.assignmentFilePath, as_attachment=True, download_name=assignmentFile.originalName)


@downloads_bp.route('/SubmissionFile/<int:submissionFileID>/Download')
@login_required
@current_user_can_download("submissionFileID", studentCanAccessSubmissionFile, teacherCanAccessSubmissionFile)
def downloadSubmissionFile(submissionFileID):
    submissionFile = getSubmissionFileByID(submissionFileID)

    if submissionFile is None:
        abort(404)
    
    return send_file(submissionFile.submissionFilePath, as_attachment=True, download_name=submissionFile.originalName)