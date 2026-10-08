from flask import Flask, render_template

# Change

app = Flask(__name__)

@app.route('/')
def home():
    return render_template("index.html")

@app.route("/lessonsStudent")
def lessonStudent():
    return render_template("studentView.html")

@app.route("/lessonsTeacher")
def lessonTeacher():
    return render_template("teacherView.html")

if __name__ == "__main__":
    app.run()
