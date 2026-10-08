from flask import Flask, render_template, url_for

app = Flask(__name__)



## Page Routes ##

# Current Home Page: PoC placeholder
@app.route('/')
def home():
    return render_template('POC_homePlaceholder.html')

@app.route('/LessonFeedS')
def lessonFeedS():
    return render_template('LessonFeed.html')

@app.route('/LessonFeedT')
def lessonFeedT():
    return render_template('LessonFeed.html')





if __name__ == '__main__':
    app.run(debug=True)
