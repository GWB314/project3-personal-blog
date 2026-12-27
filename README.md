# Project 3 · Django 个人博客

一个用 Django 写的小型个人博客。游客无需登录即可阅读首页和每篇文章；登录用户可以发表新文章；只有文章作者可以编辑自己的文章；其他登录用户尝试编辑会被 HTTP 403 拒绝。

作业要求 Django 项目名为 **Blog**、应用名为 **blogs**，都在 `Blog/` 目录下。

## 本地运行

测试环境：Python 3.12，Django 6.1.4（`Blog/requirements.txt` 声明 `Django>=5,<7`）。

在仓库根目录（`P3博客/`）打开终端，然后执行：

```powershell
cd Blog
python -m pip install -r requirements.txt
python manage.py migrate
python ..\seed_demo.py
python manage.py runserver 127.0.0.1:8001
```

然后打开 <http://127.0.0.1:8001/>。

本机的虚拟环境是 `C:\Users\huawei\Desktop\Python程序设计\FInal_project\.venv`（不随仓库提交）。如果 `python` 不在 PATH 中，把上面的 `python` 换成 `C:\Users\huawei\Desktop\Python程序设计\FInal_project\.venv\Scripts\python.exe`。换一台机器时使用自己的 Python，或者先运行 `python -m venv .venv` 建一个虚拟环境。

数据库文件 `Blog/db.sqlite3` 不提交到 git；`manage.py migrate` 会创建它，`seed_demo.py` 会创建演示账号和两篇初始文章。`seed_demo.py` 只是本地演示脚本，不属于 Django 应用本体。

## 演示账号

`seed_demo.py` 会创建以下本地演示账号（密码仅用于本地演示）：

| 用户名 | 密码 | 角色 |
| --- | --- | --- |
| `mina` | `BlogDemo2026` | 普通用户，第一篇初始文章的作者 |
| `kai` | `BlogDemo2026` | 普通用户，第二篇初始文章的作者 |
| `gwb` | `BlogAdmin2026` | 超级用户，可进入 `/admin/` 后台 |

Django 后台地址：<http://127.0.0.1:8001/admin/>，可以管理文章和用户。

## 页面与权限

| 操作 | 路径 | 谁可以使用 |
| --- | --- | --- |
| 浏览全部文章（首页） | `/` | 任何人 |
| 阅读一篇文章 | `/posts/<pk>/` | 任何人 |
| 发表文章 | `/posts/new/` | 已登录用户 |
| 编辑文章 | `/posts/<pk>/edit/` | 仅作者本人 |
| 登录 / 退出登录 | `/accounts/login/`、`/accounts/logout/` | 有账号的用户 |
| Django 后台 | `/admin/` | 工作人员 / 超级用户 |

- 首页按时间倒序列出全部文章，显示标题、日期、作者和摘要；页面语言为中文。
- 未登录用户打开 `/posts/new/` 或编辑链接时，`@login_required` 会把他送到 `/accounts/login/?next=...`。
- `edit_post` 先读取文章，再检查 `post.owner != request.user`；不是作者会直接抛出 `PermissionDenied`（HTTP 403，提示“你只能编辑自己的文章。”），表单不会被处理。
- 新建和编辑共用 `PostForm`；编辑时传入 `instance=post`，所以 `form.save()` 更新的是原文章，不会新建记录。
- 新建文章时，作者取自 `request.user`，不接受浏览器提交的作者字段。
- `POST` 保存成功后重定向到文章详情页（post/redirect/get），刷新结果页不会重复提交。

## 文件说明

| 路径 | 作用 |
| --- | --- |
| `Blog/` | Django 项目 `Blog` 和应用 `blogs` |

`Blog/` 目录包含：

- `Blog/blog/`：项目设置、总路由、WSGI/ASGI 入口
- `Blog/blogs/models.py`：唯一的模型 `BlogPost`（标题、正文、创建时间、作者）
- `Blog/blogs/forms.py`：新建和编辑共用的 `PostForm`
- `Blog/blogs/views.py`：`home`、`detail`、`new_post`、`edit_post` 四个视图
- `Blog/blogs/urls.py`：应用路由，命名空间为 `blogs`
- `Blog/blogs/templates/`：`blogs/base.html`、`home.html`、`detail.html`、`new_post.html`、`edit_post.html`、`403.html` 和 `registration/login.html`
- `Blog/blogs/migrations/`：数据库迁移文件（`0001_initial.py` 和中文标签对应的 `0002_...py`）
- `Blog/requirements.txt`：`Django>=5,<7`

仓库根目录还有：

- `report/main.tex` 和 `report/figs/`：中文报告的 LaTeX 源码和插图
- `screenshots/`：用于报告和演示的浏览器整页截图
- `_evidence/`：验证脚本保存的 HTML 响应
- `seed_demo.py`：创建演示账号和两篇初始文章
- `verify_blog.py`：用 Django test client 跑页面流程检查

## 验证

在 `P3博客/` 目录（完成 `migrate` 和 `seed_demo.py` 之后）运行：

```powershell
python verify_blog.py
```

它会检查公开首页和文章详情页、游客的登录跳转、Mina 新建和编辑文章、Kai 编辑 Mina 的文章被 403 拒绝、空标题表单校验以及管理员后台列表。**24/24 项检查通过。**

脚本最后会删除本次验证新建的测试文章，不会污染演示数据库。

## 截图

- `screenshots/01_public_homepage.png`：游客看到的首页（两篇带日期的文章）
- `screenshots/02_edit_form_mina.png`：Mina 的编辑表单（已回填原标题和正文）
- `screenshots/03_edit_saved_mina.png`：Mina 保存修改后的文章页（显示“文章已更新。”）
- `screenshots/04_kai_403.png`：Kai 已登录，打开 Mina 的编辑链接，被 403 拒绝

## 报告

`report/main.tex` 用中文描述页面流程和本人贡献，并包含三张网页截图。编译后的 PDF 单独提交，文件名为 `project3_report.pdf`。

## 备注

- 没有公开注册页面：作业只要求准备演示账号和文章，因此账号由 `seed_demo.py` 和后台创建。
- `DEBUG=True`、开发用密钥和 SQLite 都只用于本地开发演示。
- 首页一次加载全部文章；若文章变多，下一步可以加分页。

仓库地址：<https://github.com/GWB314/project3-personal-blog>
