from datetime import datetime, date
import json
import sqlite3
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
DB_PATH = "studyguard.db"

ACHIEVEMENTS_DB = {
    "first_step": {
        "title": "Tấm chiếu mới 🛏️",
        "desc": "Hoàn thành phiên học tập trung đầu tiên.",
        "icon": "fa-seedling"
    },
    "iron_mind": {
        "title": "Hệ tư tưởng bất khuất 🗿",
        "desc": "Hoàn thành phiên học mà không xao nhãng lần nào.",
        "icon": "fa-brain"
    },
    "focus_lord": {
        "title": "Chiến thần Focus 🔥",
        "desc": "Đạt tuyệt đối Focus Score = 100/100.",
        "icon": "fa-fire"
    },
    "brick_builder": {
        "title": "Thợ xây chăm chỉ 🧱",
        "desc": "Hoàn thành từ 5 phiên học trở lên.",
        "icon": "fa-cube"
    },
    "star_student": {
        "title": "Ngôi sao sáng chói ⭐",
        "desc": "Đạt từ 10 phiên học trở lên.",
        "icon": "fa-star"
    },
    "streak_3": {
        "title": "Hệ điều hành siêng năng 💻",
        "desc": "Duy trì chuỗi học liên tục 3 ngày.",
        "icon": "fa-calendar-days"
    },
    "streak_7": {
        "title": "Tượng đài chăm chỉ 🏆",
        "desc": "Đạt chuỗi 7 ngày học không nghỉ.",
        "icon": "fa-medal"
    }
}


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            current_streak INTEGER NOT NULL DEFAULT 0,
            last_active_date TEXT NOT NULL DEFAULT '',
            total_sessions INTEGER NOT NULL DEFAULT 0,
            achievements_json TEXT NOT NULL DEFAULT '[]'
        )
    """)
    conn.commit()
    conn.close()


def sync_streak_for_today(user_row, mark_completed_today=False):
    """
    Tính toán lại streak dựa trên ngày hoạt động cuối cùng.
    - mark_completed_today=False: dùng khi mở app / đăng nhập (nếu bỏ lỡ > 1 ngày thì streak về 0).
    - mark_completed_today=True: dùng khi hoàn thành phiên học trong hôm nay.
    """
    today_str = date.today().isoformat()
    today_dt = date.fromisoformat(today_str)

    streak = user_row["current_streak"]
    last_date_str = user_row["last_active_date"]

    if last_date_str:
        last_dt = date.fromisoformat(last_date_str)
        diff_days = (today_dt - last_dt).days

        if diff_days > 1:
            streak = 0
            last_date_str = ""
    else:
        streak = 0

    if mark_completed_today:
        if last_date_str == today_str:
            # Đã học hôm nay rồi -> giữ nguyên streak
            pass
        elif last_date_str != "" and (today_dt - date.fromisoformat(last_date_str)).days == 1:
            # Học tiếp nối từ hôm qua -> tăng 1
            streak += 1
            last_date_str = today_str
        else:
            # Lần đầu học hoặc mới bắt đầu lại chuỗi -> 1 ngày
            streak = 1
            last_date_str = today_str

    return streak, last_date_str


def calculate_focus_score(distraction_count):
    return max(0, 100 - (distraction_count * 15))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/auth", methods=["POST"])
def auth_user():
    """
    Đăng nhập nếu username đã tồn tại, hoặc tự động tạo tài khoản mới nếu chưa có.
    """
    data = request.get_json() or {}
    username = (data.get("username") or "").strip()
    password = (data.get("password") or "").strip()

    if not username or not password:
        return jsonify({"status": "error", "message": "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu!"}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()

    if user:
        if user["password"] != password:
            conn.close()
            return jsonify({"status": "error", "message": "Mật khẩu không chính xác!"}), 401

        synced_streak, synced_date = sync_streak_for_today(user, mark_completed_today=False)
        if synced_streak != user["current_streak"] or synced_date != user["last_active_date"]:
            cursor.execute(
                "UPDATE users SET current_streak = ?, last_active_date = ? WHERE id = ?",
                (synced_streak, synced_date, user["id"])
            )
            conn.commit()

        achievements = json.loads(user["achievements_json"])
        total_sessions = user["total_sessions"]
        conn.close()

        return jsonify({
            "status": "success",
            "mode": "login",
            "message": f"Chào mừng quay lại, {username}!",
            "user": {
                "username": username,
                "current_streak": synced_streak,
                "last_active_date": synced_date,
                "total_sessions": total_sessions,
                "achievements": achievements
            }
        })
    else:
        cursor.execute(
            """
            INSERT INTO users (username, password, current_streak, last_active_date, total_sessions, achievements_json)
            VALUES (?, ?, 0, '', 0, '[]')
            """,
            (username, password)
        )
        conn.commit()
        conn.close()

        return jsonify({
            "status": "success",
            "mode": "register",
            "message": f"Đã tạo tài khoản mới cho {username}!",
            "user": {
                "username": username,
                "current_streak": 0,
                "last_active_date": "",
                "total_sessions": 0,
                "achievements": []
            }
        })


@app.route("/api/focus-session", methods=["POST"])
def save_focus_session():
    data = request.get_json() or {}
    username = (data.get("username") or "").strip()
    subject = data.get("subject", "Chưa đặt tên")
    duration = int(data.get("duration_minutes", 0) or 0)
    distractions = int(data.get("distraction_count", 0) or 0)
    completed = bool(data.get("completed", False))

    if not username:
        return jsonify({"status": "error", "message": "Vui lòng đăng nhập tài khoản trước khi lưu phiên học!"}), 401

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()

    if not user:
        conn.close()
        return jsonify({"status": "error", "message": "Không tìm thấy tài khoản!"}), 404

    focus_score = calculate_focus_score(distractions)
    unlocked_now = []
    existing_achievements = json.loads(user["achievements_json"])
    total_sessions = user["total_sessions"]
    new_streak = user["current_streak"]
    new_last_date = user["last_active_date"]

    if completed:
        total_sessions += 1
        new_streak, new_last_date = sync_streak_for_today(user, mark_completed_today=True)

        if "first_step" not in existing_achievements:
            unlocked_now.append("first_step")
        if distractions == 0 and "iron_mind" not in existing_achievements:
            unlocked_now.append("iron_mind")
        if focus_score == 100 and "focus_lord" not in existing_achievements:
            unlocked_now.append("focus_lord")
        if total_sessions >= 5 and "brick_builder" not in existing_achievements:
            unlocked_now.append("brick_builder")
        if total_sessions >= 10 and "star_student" not in existing_achievements:
            unlocked_now.append("star_student")
        if new_streak >= 3 and "streak_3" not in existing_achievements:
            unlocked_now.append("streak_3")
        if new_streak >= 7 and "streak_7" not in existing_achievements:
            unlocked_now.append("streak_7")

        for ach_id in unlocked_now:
            existing_achievements.append(ach_id)

        cursor.execute(
            """
            UPDATE users
            SET current_streak = ?, last_active_date = ?, total_sessions = ?, achievements_json = ?
            WHERE id = ?
            """,
            (new_streak, new_last_date, total_sessions, json.dumps(existing_achievements), user["id"])
        )
        conn.commit()

    conn.close()

    return jsonify({
        "status": "success",
        "message": "Đã lưu phiên học thành công!",
        "focus_score": focus_score,
        "new_achievements": unlocked_now,
        "updated_streak": new_streak,
        "last_active_date": new_last_date,
        "total_sessions": total_sessions,
        "all_unlocked_achievements": existing_achievements,
        "session_info": {
            "subject": subject,
            "duration_minutes": duration,
            "completed": completed
        }
    })


@app.route("/api/reset-achievements", methods=["POST"])
def reset_achievements_api():
    data = request.get_json() or {}
    username = (data.get("username") or "").strip()
    if not username:
        return jsonify({"status": "error", "message": "Thiếu tên tài khoản"}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET achievements_json = '[]', total_sessions = 0 WHERE username = ?",
        (username,)
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "success"})


@app.route("/api/reset-streak", methods=["POST"])
def reset_streak_api():
    data = request.get_json() or {}
    username = (data.get("username") or "").strip()
    if not username:
        return jsonify({"status": "error", "message": "Thiếu tên tài khoản"}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET current_streak = 0, last_active_date = '' WHERE username = ?",
        (username,)
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "success"})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)