from flask import Flask

# Initialize the Flask application object
app = Flask(__name__)

# Define a route for the homepage
@app.route('/')
def home():
    return "Hello, World! Welcome to your Flask App.<a href=/login> Login </a>"

@app.route('/login')
def loginPage():
    return "this is the login page"
# I added this comment on gitHub

if __name__ == '__main__':
    # Run the local development server
    app.run()
