from flask import Flask

app = Flask(__name__)

@app.route('/')
def index():
    return "Hello World!"

@app.route('/about')
def about():
    return "여기는 about 페이지 입니다."

@app.route('/about2')
def about2():
    return "여기는 about2 페이지 입니다."

app.run(debug=True, port=5000)