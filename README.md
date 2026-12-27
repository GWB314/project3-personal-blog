# Project 3 · Django Personal Blog

A small personal blog built with Django. Anyone can read the homepage and every
post without signing in. A signed-in user can write a new post; only the author
of a post can edit it; a different signed-in user is refused with HTTP 403.

The assignment asks for the Django project **Blog** and the app **blogs**. Both
are in the `Blog/` directory of this repository.

## Run locally

Tested with Python 3.12 and Django 6.1.4 (`Blog/requirements.txt` asks for
`Django>=5,<7`).

Open a terminal in this directory (`P3博客/`), then:

```powershell
cd Blog
python -m pip install -r requirements.txt
python manage.py migrate
python ..\seed_demo.py
python manage.py runserver 127.0.0.1:8001
```

Then open <http://127.0.0.1:8001/>.

On the submitting machine the virtual environment is at
`C:\Users\huawei\Desktop\Python程序设计\FInal_project\.venv` (it is not part
of the repository). If `python` is not on PATH, call
`C:\Users\huawei\Desktop\Python程序设计\FInal_project\.venv\Scripts\python.exe`
instead of `python` above. On another machine, use your own Python, or create
a fresh environment first: `python -m venv .venv`, then use that interpreter.

The database file `Blog/db.sqlite3` is not committed; `manage.py migrate`
creates it, and `seed_demo.py` creates the demo accounts and two starter posts.
`seed_demo.py` is a local demo helper, not part of the Django app.

## Demo accounts

`seed_demo.py` creates these local accounts (credentials are for local demo
only):

| Username | Password | Role |
| --- | --- | --- |
| `mina` | `BlogDemo2026` | ordinary user; author of one starter post |
| `kai` | `BlogDemo2026` | ordinary user; author of the other starter post |
| `gwb` | `BlogAdmin2026` | superuser for `/admin/` |

The Django admin is at <http://127.0.0.1:8001/admin/>; it lists the
`BlogPost` rows.

## Pages and permissions

| Action | Path | Who can use it |
| --- | --- | --- |
| Browse all posts (homepage) | `/` | anyone |
| Read one post | `/posts/<pk>/` | anyone |
| Write a post | `/posts/new/` | signed-in user |
| Edit a post | `/posts/<pk>/edit/` | owner only |
| Sign in / sign out | `/accounts/login/`, `/accounts/logout/` | anyone with an account |
| Django admin | `/admin/` | staff/superuser |

- The homepage lists every post, newest first, with title, date and author.
- `@login_required` sends a guest who opens `/posts/new/` or an edit URL to
  `/accounts/login/?next=...`.
- `edit_post` loads the row, checks `post.owner != request.user`, and raises
  `PermissionDenied` (HTTP 403, message "You can only edit your own posts.")
  before the form is processed.
- Creating and editing use the same `PostForm`; editing passes
  `instance=post` so `form.save()` updates that row instead of inserting.
- On create, the owner is taken from `request.user`, not from the browser.
- A successful POST redirects to the article's detail page, so refreshing the
  result does not resubmit the form.

## Files

| Path | What it is |
| --- | --- |
| `Blog/` | Django project `Blog` and app `blogs` |

`Blog` contains:

- `Blog/blog/` — project settings, URL config, WSGI/ASGI entry points
- `Blog/blogs/models.py` — the single `BlogPost` model (title, text, date_added, owner)
- `Blog/blogs/forms.py` — the shared `PostForm`
- `Blog/blogs/views.py` — `home`, `detail`, `new_post`, `edit_post`
- `Blog/blogs/urls.py` — app URL rules (namespace `blogs`)
- `Blog/blogs/templates/` — `blogs/base.html`, `home.html`, `detail.html`,
  `new_post.html`, `edit_post.html`, `403.html`, and `registration/login.html`
- `Blog/blogs/migrations/0001_initial.py` — generated migration
- `Blog/requirements.txt` — `Django>=5,<7`

At the repository root:

- `report/main.tex` and `report/figs/` — LaTeX source and the three report figures
- `screenshots/` — full-page browser screenshots used as evidence
- `_evidence/` — HTML responses saved by the verification script
- `seed_demo.py` — creates the demo accounts and two starter posts
- `verify_blog.py` — runs the page-flow checks with Django's test client

## Verification

From `P3博客/` (after `migrate` and `seed_demo.py`):

```powershell
python verify_blog.py
```

It checks the public homepage and detail page, the guest redirects, creating and
editing a post as Mina, the 403 when Kai tries to edit Mina's post, the empty
title form error, and the admin list. **24/24 checks pass.**

Note: `verify_blog.py` creates one extra post ("A short note on why decision
boundaries look jagged") while testing. Delete `Blog/db.sqlite3`, run
`manage.py migrate` and `seed_demo.py` again if you want the clean two-post
demo database used in `screenshots/`.

## Screenshots

- `screenshots/01_public_homepage.png` — homepage opened as a guest (two dated posts)
- `screenshots/02_edit_form_mina.png` — Mina's edit form with the old title loaded
- `screenshots/03_edit_saved_mina.png` — after Mina saves the edit ("Post updated.")
- `screenshots/04_kai_403.png` — Kai signed in, opening Mina's edit URL: HTTP 403

## Report

`report/main.tex` describes the page flow and contribution and includes the
three screenshots. The compiled PDF is submitted separately
(`project3_report.pdf`).

## Notes / limitations

- No public registration page: the assignment asks for accounts and posts for
  a class demonstration, so accounts are created by `seed_demo.py` and the
  admin.
- `DEBUG=True`, the development secret key and SQLite are local-development
  settings.
- The homepage loads every post at once; pagination would be the next addition
  for a larger blog.

Repository: <https://github.com/GWB314/project3-personal-blog>
