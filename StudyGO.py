import database_retrieve as Database
from flask import Flask, render_template, url_for, request

app = Flask(__name__)



## Page Routes ##

# Current Home Page: PoC placeholder
@app.route('/')
def home():
    return render_template('POC_homePlaceholder.html')

@app.route('/LessonFeed')
def lessonFeed():
    # Get data about lessons from StudyGO.db
    allLessons = Database.dbListLessonIDtitleTextContent()
    return render_template('LessonFeed.html', allLessons=allLessons)

@app.route('/LessonFeedT')
def lessonFeedT():
    # Get data about lessons from StudyGO.db
    allLessons = Database.dbListLessonIDtitleTextContent()
    return render_template('LessonFeedT.html', allLessons=allLessons)

@app.route (("/LessonForm"), methods=["GET", "POST"])
def lessonForm():
    if request.method == "POST":
        fillTile = request.form["title"]
        fillTextContent = request.form["textContent"]
        
        # Now it should be needed to create new lesson in database
    return render_template("LessonForm.html")



if __name__ == '__main__':
    app.run(debug=True)
