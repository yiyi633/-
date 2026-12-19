from flask import Flask, render_template, request, redirect, url_for
import json
import os

app = Flask(__name__)
DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")


def load_data():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


@app.route('/', methods=["GET", "POST"])
def index():
    err = ""
    if request.method == "POST":
        sid = request.form["sid"].strip()
        name = request.form["name"].strip()
        score_str = request.form["score"].strip()
        # 表单校验：学号、姓名、成绩
        if not sid or not sid.isdigit():
            err = "学号必须填写且只能为数字！"
        elif not name:
            err = "姓名不能为空"
        elif not score_str.isdigit():
            err = "成绩必须是非负整数"
        else:
            score = int(score_str)
            if score < 0 or score > 100:
                err = "成绩范围 0~100"
            else:
                data = load_data()
                existing = next((s for s in data if s["id"] == sid), None)
                if existing:
                    # 学号已存在时更新姓名与成绩，避免产生重复记录
                    existing["name"] = name
                    existing["score"] = score
                else:
                    data.append({"id": sid, "name": name, "score": score})
                save_data(data)
                return redirect(url_for("search"))
    return render_template("index.html", err=err)


@app.route('/search')
def search():
    data = load_data()
    query_id = request.args.get("qid", "").strip()
    find_stu = None
    if query_id:
        for s in data:
            if s["id"] == query_id:
                find_stu = s
                break
    # 统计
    if data:
        avg = sum(s["score"] for s in data) / len(data)
        fail_cnt = sum(1 for s in data if s["score"] < 60)
    else:
        avg = 0
        fail_cnt = 0
    return render_template("search.html",
                           student=find_stu,
                           all_data=data,
                           avg=avg,
                           fail_cnt=fail_cnt)


if __name__ == '__main__':
    app.run(debug=True)
