from flask_wtf import FlaskForm
from flask_wtf.file import MultipleFileField
from wtforms import StringField, TextAreaField, SubmitField, IntegerField, DateField, DateTimeLocalField, PasswordField
from wtforms.validators import DataRequired, Length, Optional, ValidationError, InputRequired, NumberRange


def at_least_one_file(form, field):
    if not field.data or not any(f.filename for f in field.data):
        raise ValidationError('Please upload at least one file.')



class LessonForm(FlaskForm):
    title = StringField('Lesson Title', validators=[DataRequired(), Length(max=50)])

    textContent = TextAreaField('Text Content (optional)', validators=[Optional()])
    
    lessonFiles = MultipleFileField('Lesson Materials (Optional)')
    
    submit = SubmitField('Save Lesson')

class AssignmentForm(FlaskForm):
    title = StringField('Assignment Title', validators=[DataRequired(), Length(max=50)])

    textContent = TextAreaField('Instructions (optional)', validators=[Optional()])

    pointValue = IntegerField('Point Value (required)', validators=[InputRequired(), NumberRange(min=1)])

    dueDate = DateTimeLocalField('Due Date (required)', validators=[DataRequired()])
    
    assignmentFiles = MultipleFileField('Assignment Materials (Optional)')
    
    submit = SubmitField('Save Assignment')

class SubmissionForm(FlaskForm):
    submissionFiles = MultipleFileField('Upload a file', validators=[at_least_one_file])
    
    submit = SubmitField('Save Submission')

class SetGradeForm(FlaskForm):
    grade = IntegerField('Points Earned (required)', validators=[InputRequired(), NumberRange(min=0)])

    feedback = TextAreaField('Enter feedback for the student (Optional)', validators=[Optional()])

    submit = SubmitField('Set Grade')
    
class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])

    password = PasswordField("Password", validators=[DataRequired()])

    submit = SubmitField("Log in")
    
class LogoutForm(FlaskForm):
    pass