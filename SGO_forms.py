from flask_wtf import FlaskForm
from flask_wtf.file import MultipleFileField
from wtforms import StringField, TextAreaField, SubmitField, IntegerField, DateField
from wtforms.validators import DataRequired, Length, Optional

class LessonForm(FlaskForm):
    title = StringField('Lesson Title', validators=[DataRequired(), Length(max=50)])

    textContent = TextAreaField('Text Content (optional)', validators=[Optional()])
    
    lessonFiles = MultipleFileField('Lesson Materials (Optional)')
    
    submit = SubmitField('Save Lesson')

class AssignmentForm(FlaskForm):
    title = StringField('Assignment Title', validators=[DataRequired(), Length(max=50)])

    textContent = TextAreaField('Text Content (optional)', validators=[Optional()])

    pointValue = IntegerField('Integer Content (required)', validators=[DataRequired()])

    dueDate = DateField('Date Content (required)', validators=[DataRequired()])
    
    assignmentFiles = MultipleFileField('Assignment Materials (Optional)')
    
    submit = SubmitField('Save Assignment')

class SubmissionForm(FlaskForm):
    submissionFiles = MultipleFileField('Upload a file')
    
    submit = SubmitField('Save Submission')