from flask_wtf import FlaskForm
from flask_wtf.file import MultipleFileField
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length, Optional

class LessonForm(FlaskForm):
    title = StringField('Lesson Title', validators=[DataRequired(), Length(max=50)])

    textContent = TextAreaField('Text Content (optional)', validators=[Optional()])
    
    lessonFiles = MultipleFileField('Lesson Materials (Optional)')
    
    submit = SubmitField('Save Lesson')