"""用 Django 的 test client 把 Project 3 的页面流程跑一遍并保存 HTML 证据。

在 P3博客 目录运行（先完成 migrate 和 seed_demo.py）：
    ..\\.venv\\Scripts\\python.exe verify_blog.py

它会：
  * 以游客身份检查公开主页、文章详情、未登录跳转
  * 以作者 Mina 的身份新建并编辑一篇文章
  * 以另一个用户 Kai 的身份尝试编辑，确认被 403 拒绝
  * 检查空标题表单不会改动数据库
  * 检查管理员后台能看到文章列表
"""

import os
import re
import sys
from pathlib import Path

P3 = Path(__file__).resolve().parent
BLOG = P3 / 'Blog'
OUT = P3 / '_evidence'
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(BLOG))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blog.settings')

import django  # noqa: E402

django.setup()

from django.test import Client  # noqa: E402

from blogs.models import BlogPost  # noqa: E402

results = []


def plain_page(html):
    text = re.sub(r'<style.*?</style>', ' ', html, flags=re.S)
    text = re.sub(r'<[^>]+>', '\n', text)
    return ' | '.join(line.strip() for line in text.splitlines() if line.strip())


def check(label, condition, detail=''):
    results.append(bool(condition))
    print(('PASS' if condition else 'FAIL'), label, ('-- ' + detail) if detail else '')


mina_post = BlogPost.objects.filter(owner__username='mina').order_by('pk').first()
kai_post = BlogPost.objects.filter(owner__username='kai').order_by('pk').first()
print('start posts:', BlogPost.objects.count())
check('starter posts exist', mina_post is not None and kai_post is not None)

# 游客能读：主页和单篇文章
guest = Client()
home = guest.get('/')
check('guest opens homepage', home.status_code == 200)
body = home.content.decode()
check('homepage lists every post', all(post.title in body for post in BlogPost.objects.all()))
check('homepage shows dates', mina_post.date_added.strftime('%B') in body and str(mina_post.date_added.year) in body)
(OUT / '01_homepage_public.html').write_text(body, encoding='utf-8')

detail = guest.get(f'/posts/{mina_post.pk}/')
check('guest reads full post', detail.status_code == 200 and mina_post.text[:60] in detail.content.decode())
(OUT / '02_post_detail_public.html').write_text(detail.content.decode(), encoding='utf-8')

# 游客不能新建、不能编辑
add_guest = guest.get('/posts/new/')
check('guest is redirected from new post',
      add_guest.status_code == 302 and '/accounts/login/' in add_guest['Location'],
      f'{add_guest.status_code} -> {add_guest.get("Location")}')
edit_guest = guest.get(f'/posts/{mina_post.pk}/edit/')
check('guest is redirected from edit',
      edit_guest.status_code == 302 and '/accounts/login/' in edit_guest['Location'],
      f'{edit_guest.status_code} -> {edit_guest.get("Location")}')
before_count = BlogPost.objects.count()
guest.post('/posts/new/', {'title': 'Guest post', 'text': 'Should not be saved'})
check('guest POST does not create a post', BlogPost.objects.count() == before_count)

# Mina 登录，新建文章
mina = Client()
check('mina signs in', mina.login(username='mina', password='BlogDemo2026'))
new_title = 'A short note on plotting decision regions'
new_text = ('When a picture is built from class IDs, every boundary is an '
            'interpolated step between two grid points. The staircase belongs '
            'to the drawing, not to the model.')
published = mina.post('/posts/new/', {'title': new_title, 'text': new_text}, follow=True)
post = BlogPost.objects.filter(title=new_title).first()
check('mina publishes a post', published.status_code == 200 and post is not None)
check('new post owner is mina', post is not None and post.owner.username == 'mina')
check('new post has its own URL', post is not None and f'/posts/{post.pk}/' in published.redirect_chain[0][0] if published.redirect_chain else False)

# 编辑页 GET 回填原标题
edit_form = mina.get(f'/posts/{post.pk}/edit/')
check('author opens edit form', edit_form.status_code == 200 and new_title in edit_form.content.decode())
(OUT / '03_edit_form_as_author.html').write_text(edit_form.content.decode(), encoding='utf-8')

# 保存修改：同一条记录，标题变化，帖子数量不变
edited_title = 'A short note on why decision boundaries look jagged'
count_before = BlogPost.objects.count()
saved = mina.post(f'/posts/{post.pk}/edit/', {'title': edited_title, 'text': new_text}, follow=True)
post.refresh_from_db()
check('author saves an edit', saved.status_code == 200 and post.title == edited_title)
check('edit updates the same row', BlogPost.objects.count() == count_before)
check('edit keeps the owner', post.owner.username == 'mina')
check('edit keeps the text', post.text == new_text)
(OUT / '04_edit_saved_detail.html').write_text(saved.content.decode(), encoding='utf-8')
print('after edit:', plain_page(saved.content.decode())[:200])

# 空标题：表单回到 200，数据库保持不变
bad = mina.post(f'/posts/{post.pk}/edit/', {'title': '', 'text': new_text})
post.refresh_from_db()
check('empty title is rejected', bad.status_code == 200 and 'required' in bad.content.decode().lower() and post.title == edited_title)

# Kai 登录后编辑 Mina 的文章：403，标题不变
kai = Client()
check('kai signs in', kai.login(username='kai', password='BlogDemo2026'))
refused = kai.get(f'/posts/{post.pk}/edit/')
check("kai cannot open mina's edit form", refused.status_code == 403, f'status {refused.status_code}')
refused_post = kai.post(f'/posts/{post.pk}/edit/', {'title': 'Hijacked title', 'text': 'Hijacked body'})
post.refresh_from_db()
check("kai's POST changes nothing",
      refused_post.status_code == 403 and post.title == edited_title and post.text == new_text)
(OUT / '05_other_user_refused.html').write_text(refused.content.decode(), encoding='utf-8')
check("kai can edit his own post", kai.get(f'/posts/{kai_post.pk}/edit/').status_code == 200)

# 管理员后台
admin_client = Client()
check('admin signs in', admin_client.login(username='gwb', password='BlogAdmin2026'))
admin_page = admin_client.get('/admin/blogs/blogpost/')
check('admin lists posts', admin_page.status_code == 200 and edited_title in admin_page.content.decode())
(OUT / '06_admin_post_list.html').write_text(admin_page.content.decode(), encoding='utf-8')

passed = sum(results)
print(f'{passed}/{len(results)} checks passed')
sys.exit(0 if passed == len(results) else 1)
