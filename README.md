# 个人主页

Terry 的个人主页：关于、项目、笔记、联系方式。这次是前后端分离的版本——
Python 3 + Flask 后端 + SQLite 数据库，前端拆成 HTML / CSS / JS 三个文件。

## 内容

- 关于：简短自我介绍，Grok Builders 申请者（正在等审核）
- 项目：5 个真实项目，存在 SQLite 里，通过 `/api/projects` 加载——
  [image-tools](https://github.com/ruilin212/image-tools)、
  [image-compress](https://github.com/ruilin212/image-compress)、
  [todo-app](https://github.com/ruilin212/todo-app)、
  [converter](https://github.com/ruilin212/converter)、
  [grok-chat](https://github.com/ruilin212/grok-chat)
- 笔记：从数据库加载的文章，目前有一篇诚实的建站笔记《从一个图片小工具开始》
- 联系：GitHub、X、邮箱，外加一个留言表单，留言会存进数据库
- 其他：深色 / 浅色主题切换（记在浏览器里）、访问量统计

页面内容只写了已确认的真实信息，没有编造职业、学历、技能或其他项目。

## 结构

```
app.py            # Flask 后端：路由 + SQLite（建表、种子数据）
requirements.txt  # 依赖：Flask
static/
  index.html      # 首页
  style.css       # 样式（含深色主题）
  app.js          # 主题切换、加载项目/笔记、访问量、留言表单
data/             # SQLite 数据库文件（已 gitignore，不入库）
tests/
  test_app.py     # Flask test client 测试
```

## API

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/` | 首页 |
| GET | `/api/projects` | 项目列表（数据库） |
| GET | `/api/posts` | 笔记列表（数据库） |
| GET | `/api/visits` | 当前访问量 |
| POST | `/api/visits` | 记录一次访问，返回访问量 |
| POST | `/api/contact` | 保存留言（姓名、邮箱可选、留言内容），返回 201 |

## 运行

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

打开 http://127.0.0.1:5000 。数据库在 `data/site.db`，首次启动自动建表并写入种子数据；
想重置就删掉 `data/site.db` 再启动。

## 测试

```bash
source .venv/bin/activate
pip install pytest
python -m pytest tests/ -v
```

## 部署说明

这是 Flask 应用，需要一台能跑 Python 的服务器（不能直接用 GitHub Pages，
因为 Pages 只托管静态页面）。部署时把 `data/` 目录排除在版本库外，
数据库文件不要提交；生产环境请把 `app.py` 底部的 `debug=True` 关掉，
并用 gunicorn 等方式运行。

## 作者

Terry — X: [@skyxxzam](https://x.com/skyxxzam) — skyxxzam@gmail.com — GitHub: [ruilin212](https://github.com/ruilin212)
