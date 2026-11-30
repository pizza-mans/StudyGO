from flask import Blueprint, url_for, abort, redirect, flash
from flask_login import current_user, login_required, logout_user
from db.SGO.forms import LogoutForm
from helpers.auth import handleLogin


login_logout_bp = Blueprint("login_logout", __name__)


@login_logout_bp.route("/student/login", methods=["GET", "POST"])
def studentLogin():
    if current_user.is_authenticated:
        currentID = current_user.get_id()
        role, userID = currentID.split(":", 1)
        
        if role == "student":
            return redirect(url_for('student.courseFeed', studentID=userID))
        else:
            return redirect(url_for('teacher.courseFeedT', teacherID=userID))
    else:
        return handleLogin("student")


@login_logout_bp.route("/teacher/login", methods=["GET", "POST"])
def teacherLogin():
    if current_user.is_authenticated:
        currentID = current_user.get_id()
        role, userID = currentID.split(":", 1)
        
        if role == "student":
            return redirect(url_for('student.courseFeed', studentID=userID))
        else:
            return redirect(url_for('teacher.courseFeedT', teacherID=userID))
    else:
        return handleLogin("teacher")


@login_logout_bp.route("/logout", methods=["GET", "POST"])
@login_required
def logout():
    form = LogoutForm()

    if not form.validate_on_submit():
        abort(400)

    role = current_user.role

    logout_user()

    flash("You have been logged out.", "success")

    if role == "student":
        return redirect(url_for("login_logout.studentLogin"))

    return redirect(url_for("login_logout.teacherLogin"))