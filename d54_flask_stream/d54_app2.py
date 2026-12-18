# d54_app2.py : 카메라를 등록하고, 목록에서 골라 본다.
import ipaddress


import cv2
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)

STREAM_URL = "http://{address}/stream" # d43에서 쓴 보드 영상 주소, {address} 자리에 IP가 들어간다
cameras = {} # 등록된 카메라: 이름 -> 보드 IP. 처음에는 비어 있고, 화면에서 등록한다.

def check_name(name) -> bool:
    """이름이 1~20자이고 글자와 숫자로만 되어 있으면 참."""
    return 1 <= len(name) <= 20 and name.isalnum()


def check_address(text) -> bool:
    """192.168.0.23 처럼 내부((사설) IP 만 참. 뒤에 :숫자 가 붙은 주소도 받는다."""
    text = text.partition("/")[0] # 폰 IP캠처럼 뒤에 /video 같은 길이 붙어도 IP 부분만 검사한다.
    host, colon, port = text.partition(":")
    try :
        ip = ipaddress.IPv4Address(host)
    except ValueError:
        return False
    if not ip.is_private:
        return False
    return port == "" or (port.isdigit() and int(port) <= 65535)


def video_frames(capture):  # 반환 없음(return 대신 yield 로 장면을 하나씩 내준다)
    while True:
        ok, frame = capture.read()
        if not ok:
            break
        encoded, buffer = cv2.imencode(".jpg", frame)
        if not encoded:
            break
        jpeg = buffer.tobytes()
        length = f"Content-Length: {len(jpeg)}\r\n".encode("ascii")
        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n"
            + length
            + b"\r\n"
            + jpeg
            + b"\r\n"
        )

@app.route("/")
def home():
    return render_template("pick.html")


@app.route("/api/cameras", methods=["GET"]))
def list_cameras() -> Response:  # 반환: 카메라 이름 목록(JSON 응답)
    return jsonify(sorted(cameras))

@app.route("/api/cameras", methods=["POST"])
def add_camera() -> tuple:  # 반환: (JSON 응답, 상태 번호) 한 쌍
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}  # { } 모양이 아닌 JSON 이 오면 빈 것으로 본다.
    name = str(data.get("name", "")).strip()
    address = str(data.get("address", "")).strip()
    address = address.removeprefix("http://").rstrip("/")  # 붙여 넣은 http:// 와 끝의 / 는 지운다.

    if not check_name(name):
        return jsonify(error="이름은 글자와 숫자만 1~20자입니다."), 400
    if not check_address(address):
        return jsonify(error="192.168.0.23 같은 내부(사설) IP만 등록합니다."), 400

    cameras[name] = address
    return jsonify(name=name, address=address), 201

@app.route("/api/cameras/<name>", methods=["DELETE"])
def delete_camera(name):
    if name not in cameras:
        return jsonify(error="등록되지 않은 카메라입니다."), 404
    del cameras[name]
    return jsonify(name=name), 200


@app.route("/video/<name>")
def video(name):  # 반환: 영상 응답 / 없는 이름이면 (JSON, 404) 한 쌍
    if name not in cameras:
        return jsonify(error="등록되지 않은 카메라입니다."), 404

    address = cameras[name]
    if "/" in address: # 폰 IP캠처럼 길이 붙은 주소는 그대로 쓴다.
        url = "http://" + address
    else:  # 보드 IP 만 있으면 /stream 을 붙인다.
        url = STREAM_URL.format(address=address)
    capture = cv2.VideoCapture(url)
    if not capture.isOpened():
        return jsonify(error="카메라를 열지 못했습니다."), 502

    response = Response(
        video_frames(capture),
        mimetype="multipart/x-mixed-replace; boundary=frame",
    )
    response.call_on_close(capture.release)
    return response


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050)
