"""Terry 的个人主页后端：Python 3 + Flask + SQLite。

- GET /                    -> 静态首页 (static/index.html)
- GET /api/projects        -> 项目列表（来自 SQLite）
- GET /api/posts           -> 笔记列表（来自 SQLite）
- GET /api/visits          -> 当前访问量
- POST /api/visits         -> 记录一次访问，返回当前访问量
- POST /api/contact        -> 保存访客留言到 SQLite

数据库文件默认在 data/site.db，首次启动时自动建表并写入种子数据。
"""
import os
import sqlite3

from flask import Flask, g, jsonify, request, send_from_directory

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB = os.path.join(BASE_DIR, "data", "site.db")

SEED_PROJECTS = [
    (
        "image-tools",
        "图片工具合集",
        "图片工具合集：压缩、水印、裁剪、格式转换、拼图，全部在浏览器本地完成。",
        "https://github.com/ruilin212/image-tools",
        "HTML,JavaScript,纯前端",
        1,
    ),
    (
        "image-compress",
        "图片压缩 + 水印工具",
        "纯前端的图片小工具：批量压缩图片、加文字水印，画质、最长边、输出格式、水印位置和透明度都能调，图片只在本地处理，不上传到服务器。",
        "https://github.com/ruilin212/image-compress",
        "HTML,JavaScript,纯前端",
        2,
    ),
    (
        "todo-app",
        "待办清单",
        "待办清单：分类、优先级、截止日期、逾期提醒，数据存在浏览器本地。",
        "https://github.com/ruilin212/todo-app",
        "HTML,JavaScript,localStorage",
        3,
    ),
    (
        "converter",
        "换算小工具",
        "货币、长度、重量、温度换算，货币汇率在线获取，失败时可手动输入。",
        "https://github.com/ruilin212/converter",
        "HTML,JavaScript,纯前端",
        4,
    ),
    (
        "grok-chat",
        "Grok 对话小应用",
        "Grok 对话小应用：自己填 xAI API Key 才能用，Key 只存在自己浏览器里。",
        "https://github.com/ruilin212/grok-chat",
        "HTML,JavaScript,xAI API",
        5,
    ),
]

SEED_POSTS = [
    (
        "从一个图片小工具开始",
        "我做的第一个小工具是图片压缩 + 水印：拖入图片就能批量压缩，还能加水印，"
        "画质、最长边、输出格式都能调。因为是纯前端，图片只在自己浏览器里处理，"
        "不用上传到服务器。做完它之后，我又陆续做了图片工具合集、待办清单、"
        "换算小工具和一个 Grok 对话小应用，都是边做边学。\n\n"
        "我也申请了 Grok Builders，正在等审核结果。接下来想继续做简单实用的小工具。",
    ),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    url TEXT NOT NULL,
    tags TEXT NOT NULL DEFAULT '',
    sort_order INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL DEFAULT '',
    message TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS visits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    path TEXT NOT NULL DEFAULT '/',
 
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


def create_app(test_config=None):
    app = Flask(__name__, static_folder="static", static_url_path="/static")
    app.config["DATABASE"] = (test_config or {}).get(
        "DATABASE", os.environ.get("DATABASE", DEFAULT_DB)
    )

    def get_db():
        if "db" not in g:
            os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(exc=None):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db():
        db = get_db()
        db.executescript(SCHEMA)
        if db.execute("SELECT COUNT(*) FROM projects").fetchone()[0] == 0:
            db.executemany(
                "INSERT INTO projects (slug, title, description, url, tags, sort_order)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                SEED_PROJECTS,
            )
        if db.execute("SELECT COUNT(*) FROM posts").fetchone()[0] == 0:
            db.executemany(
                "INSERT INTO posts (title, body) VALUES (?, ?)", SEED_POSTS
            )
        db.commit()

    app.init_db = init_db
    app.get_db = get_db

    with app.app_context():
        init_db()

    @app.route("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.route("/api/projects")
    def api_projects():
        rows = get_db().execute(
            "SELECT slug, title, description, url, tags FROM projects"
            " ORDER BY sort_order, id"
        ).fetchall()
        return jsonify(
            [
                {
                    "slug": r["slug"],
                    "title": r["title"],
                    "description": r["description"],
                    "url": r["url"],
                    "tags": [t for t in r["tags"].split(",") if t],
                }
                for r in rows
            ]
        )

    @app.route("/api/posts")
    def api_posts():
        rows = get_db().execute(
            "SELECT id, title, body, created_at FROM posts ORDER BY id DESC"
        ).fetchall()
        return jsonify([dict(r) for r in rows])

    @app.route("/api/visits", methods=["GET", "POST"])
    def api_visits():
        db = get_db()
        if request.method == "POST":
            db.execute(
                "INSERT INTO visits (path) VALUES (?)",
                (request.json.get("path", "/") if request.is_json else "/",),
            )
            db.commit()
        count = db.execute("SELECT COUNT(*) FROM visits").fetchone()[0]
        return jsonify({"visits": count})

    @app.route("/api/contact", methods=["POST"])
    def api_contact():
        data = request.get_json(silent=True) or {}
        name = str(data.get("name", "")).strip()
        email = str(data.get("email", "")).strip()
        message = str(data.get("message", "")).strip()
        if not name or not message:
            return jsonify({"error": "姓名和留言内容不能为空"}), 400
        if len(name) > 50 or len(email) > 100 or len(message) > 2000:
            return jsonify({"error": "内容太长"}), 400
        db = get_db()
        cur = db.execute(
            "INSERT INTO messages (name, email, message) VALUES (?, ?, ?)",
            (name, email, message),
        )
        db.commit()
        return jsonify({"ok": True, "id": cur.lastrowid}), 201

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
