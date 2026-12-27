# Project 3 · Django 个人博客

一个用 Django 写的小型个人博客。游客无需登录即可阅读首页和每篇文章；登录用户可以发表新文章；只有文章作者可以编辑自己的文章；其他登录用户尝试编辑会被 HTTP 403 拒绝。

作业要求 Django 项目名为 **Blog**、应用名为 **blogs**，都在 `Blog/` 目录下。

## 本地运行

测试环境：Python 3.12、Django 6.1.4；`Blog/requirements.txt` 已固定为 `Django==6.1.4`。

在项目根目录（`P3博客/`）打开 PowerShell，执行：

```powershell
cd Blog
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8001
```

如果 PowerShell 提示不允许运行脚本，可以先执行
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`，或者直接用
`.\.venv\Scripts\python.exe` 代替上面的 `python`。

`createsuperuser` 按提示设置管理员账号。之后可以选择：

- 登录 <http://127.0.0.1:8001/admin/>，在后台添加文章和用户；或者
- 另开一个终端（激活同一个 `.venv`），在 `Blog/` 目录运行
  `python ..\seed_demo.py`，快速生成下面列出的演示账号和两篇初始文章。

`migrate` 会创建本地数据库 `Blog/db.sqlite3`（它不提交到 git，也不随压缩包提交）。

### 演示账号（可选）

运行 `seed_demo.py` 会创建以下本地演示账号（密码仅用于本地演示）：

| 用户名 | 密码 | 角色 |
| --- | --- | --- |
| `mina` | `BlogDemo2026` | 普通用户，第一篇文章（2026-12-18）的作者 |
| `kai` | `BlogDemo2026` | 普通用户，第二篇文章（2026-12-20）的作者 |
| `gwb` | `BlogAdmin2026` | 超级用户，可进入 `/admin/` 后台 |

`seed_demo.py` 生成的两篇文章使用两个不同日期，便于在首页直接看到按日期倒序排列；Mina 的标题是
《用纯 NumPy 重写 OpenCLIP 图像编码器：从 patch 到注意力》，与截图 01、03 的最终状态一致。
截图 02 展示的是修改前编辑表单里的旧标题（比最终标题多“为什么我”三个字）。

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
- `POST` 保存成功后重定向到文章详情页，刷新结果页不会重复提交。

## 文件说明

`Blog/` 目录包含：

- `Blog/blog/`：项目设置、总路由、WSGI/ASGI 入口
- `Blog/blogs/models.py`：唯一的模型 `BlogPost`（标题、正文、创建时间、作者）
- `Blog/blogs/forms.py`：新建和编辑共用的 `PostForm`
- `Blog/blogs/views.py`：`home`、`detail`、`new_post`、`edit_post` 四个视图
- `Blog/blogs/urls.py`：应用路由，命名空间为 `blogs`
- `Blog/blogs/templates/`：`blogs/base.html`、`home.html`、`detail.html`、`new_post.html`、`edit_post.html`、`403.html` 和 `registration/login.html`
- `Blog/blogs/tests.py`：Django `TestCase` 自动化测试（`python manage.py test`）
- `Blog/blogs/migrations/`：数据库迁移文件
- `Blog/requirements.txt`：固定依赖 `Django==6.1.4`

仓库根目录还有：

- `report/main.tex` 和 `report/figs/`：中文报告的 LaTeX 源码和插图
- `screenshots/`：用于报告和演示的浏览器截图
- `_evidence/`：验证脚本保存的 HTML 响应
- `seed_demo.py`：创建演示账号和两篇不同日期的初始文章
- `verify_blog.py`：生成 HTML 证据并跑页面流程检查的独立脚本
- `project3_report.pdf`：编译好的中文报告（本地保留，不进入 git）

## 验证

### 1. Django 自带测试

在 `Blog/` 目录（激活虚拟环境后）运行：

```powershell
python manage.py test
```

`blogs/tests.py` 中的测试覆盖：游客读写、未登录跳转、公开首页按日期排序、不存在文章 404、Mina 发表和编辑、伪造 `owner` 字段无效、编辑正文成功且不新增文章、空标题校验、脚本标签自动转义、Kai 编辑别人文章被 403 拒绝、Kai 编辑自己的文章、管理员后台文章列表、GET 退出返回 405 等。

### 2. 独立验证脚本

在 `P3博客/` 目录（完成后 `migrate` 与 `seed_demo.py` 之后）运行：

```powershell
python verify_blog.py
```

它会检查公开首页和文章详情页、游客的登录跳转、Mina 新建和编辑文章、Kai 编辑 Mina 的文章被 403 拒绝、空标题表单校验以及管理员后台列表。**24/24 项检查通过。**

脚本最后会删除本次验证新建的测试文章，不会污染演示数据库；保存的 HTML 响应在 `_evidence/` 中。

## 截图

- `screenshots/01_public_homepage.png`：游客看到的公开首页（两篇文章，日期分别为 2026-12-18 和 2026-12-20）
- `screenshots/02_edit_form_mina.png`：Mina 的编辑表单（自动回填修改前的旧标题和正文）
- `screenshots/03_edit_saved_mina.png`：Mina 保存修改后的文章页（顶部显示“文章已更新。”）
- `screenshots/04_kai_403.png`：Kai 已登录，打开 Mina 的编辑地址，被 403 拒绝
- `screenshots/05_admin_post_list.png`：管理员 gwb 登录 Django 后台后看到的文章列表

## 报告

`report/main.tex` 用中文描述页面流程和本人贡献，并包含首页、编辑表单回填、保存修改、403 拒绝和后台列表等截图。编译后的 PDF 为 `project3_report.pdf`，也可从 GitHub Release 下载。

## 备注

- 没有公开注册页面：作业只要求准备演示账号和文章，因此账号由 `seed_demo.py` 和后台创建。
- `DEBUG=True`、开发用密钥和 SQLite 都只用于本地开发演示。
- 首页一次加载全部文章；若文章变多，下一步可以加分页。

仓库地址：<https://github.com/GWB314/project3-personal-blog>
