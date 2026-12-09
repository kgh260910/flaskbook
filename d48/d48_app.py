from flask import Flask, render_template
from d48.d48_analyzer import analyze


app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html", title="내 AI 판독 페이지")


@app.route("/about")
def about():
    return render_template("about.html", title="이 페이지는 무엇인가")


@app.route("/result")
def result():
    data = analyze()
    return render_template("result.html", title="판독 결과", data=data)
"""
title, data는 result.html로 넘어가서 {{ title }} , 
{{ data.result }} , {{ data.detail }}로 사용했습니다.
"""

app.run(debug=True)