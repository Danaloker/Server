from flask import Flask, request, render_template_string
import uuid
import qrcode
import base64
from io import BytesIO
from datetime import datetime

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Мои билеты</title>

<link rel="apple-touch-icon" href="https://img.icons8.com/ios-filled/100/bus.png">
<meta name="apple-mobile-web-app-capable" content="yes">

<style>
body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, sans-serif;
    background: #f4f6f8;
}
.header {
    padding: 16px;
    font-size: 20px;
    font-weight: 600;
    text-align: center;
    background: white;
}
.container {
    padding: 16px;
}
.ticket {
    display: flex;
    background: white;
    border-radius: 14px;
    overflow: hidden;
    margin-bottom: 14px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}
.side {
    width: 10px;
    background: #ffd400;
}
.content {
    padding: 14px;
    flex: 1;
}
.title {
    font-weight: 600;
    font-size: 16px;
}
.city {
    color: #888;
    font-size: 13px;
    margin-bottom: 8px;
}
.row {
    font-size: 14px;
    margin: 4px 0;
}
.price {
    font-weight: 600;
}
.qr {
    text-align: right;
}
form {
    background: white;
    padding: 16px;
    border-radius: 14px;
    margin-bottom: 16px;
}
input, button {
    width: 100%;
    padding: 10px;
    margin-top: 8px;
    font-size: 14px;
}
button {
    background: #ffd400;
    border: none;
    border-radius: 8px;
    font-weight: 600;
}
</style>
</head>
<body>

<div class="header">Мои билеты</div>

<div class="container">
<form method="post">
    <input name="route" placeholder="Маршрут (например 141K)" required>
    <input name="bus" placeholder="Госномер автобуса" required>
    <input type="datetime-local" name="time" required>
    <button>Добавить билет</button>
</form>

{% for t in tickets %}
<div class="ticket">
    <div class="side"></div>
    <div class="content">
        <div class="title">Автобус</div>
        <div class="city">Караганда</div>
        <div class="row">Маршрут: <b>{{ t.route }}</b> &nbsp; {{ t.bus }}</div>
        <div class="row">Время: <b>{{ t.time }}</b></div>
        <div class="row price">Цена: 100 ₸</div>
        <div class="row">Код проверки: <b>{{ t.code }}</b></div>
        <div class="qr">
            <img src="data:image/png;base64,{{ t.qr }}" width="70">
        </div>
    </div>
</div>
{% endfor %}
</div>

</body>
</html>
"""

tickets = []

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        route = request.form["route"]
        bus = request.form["bus"]
        time_raw = request.form["time"]
        time = datetime.fromisoformat(time_raw).strftime("%d.%m.%y %H:%M")
        code = str(uuid.uuid4())[:5].upper()

        qr_data = f"{route}|{bus}|{time}|100₸|{code}"
        img = qrcode.make(qr_data)
        buf = BytesIO()
        img.save(buf, format="PNG")
        qr = base64.b64encode(buf.getvalue()).decode()

        tickets.insert(0, {
            "route": route,
            "bus": bus,
            "time": time,
            "code": code,
            "qr": qr
        })

    return render_template_string(HTML, tickets=tickets)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
