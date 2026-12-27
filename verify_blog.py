"""用 Django 的 test client 把 Project 3 的页面流程跑一遍并保存 HTML 证据。

在 P3博客 目录运行（先完成 migrate 和 seed_demo.py）：
    python verify_blog.py

它会：
  * 以游客身份检查公开主页、文章详情、未登录跳转
  * 以作者 Mina 的身份新建并编辑一篇文章
  * 以另一个用户 Kai 的身份尝试编辑，确认被 403 拒绝
  * 检查空标题表单不会改动数据库
  * 检查管理员后台能看到文章列表
  * 最后删除本次测试新建的文章，不污染演示数据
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
    print(('通过' if condition else '失败'), label, ('-- ' + detail) if detail else '')


# 清理上一次验证留下的测试文章，避免重复
BlogPost.objects.filter(title__startswith='测试文章：').delete()

mina_post = BlogPost.objects.filter(owner__username='mina').order_by('pk').first()
kai_post = BlogPost.objects.filter(owner__username='kai').order_by('pk').first()
start_count = BlogPost.objects.count()
print('起始文章数：', start_count)
check('两篇初始文章存在', mina_post is not None and kai_post is not None)

# 游客能读：主页和单篇文章
guest = Client()
home = guest.get('/')
check('游客打开首页', home.status_code == 200)
body = home.content.decode()
check('首页列出全部文章', all(post.title in body for post in BlogPost.objects.all()))
check('首页显示日期', f'{mina_post.date_added.year}年' in body and f'{mina_post.date_added.month}月' in body)
(OUT / '01_homepage_public.html').write_text(body, encoding='utf-8')

detail = guest.get(f'/posts/{mina_post.pk}/')
check('游客阅读文章全文', detail.status_code == 200 and mina_post.text[:40] in detail.content.decode())
(OUT / '02_post_detail_public.html').write_text(detail.content.decode(), encoding='utf-8')

# 游客不能新建、不能编辑
add_guest = guest.get('/posts/new/')
check('游客访问新建页被跳转',
      add_guest.status_code == 302 and '/accounts/login/' in add_guest['Location'],
      f'{add_guest.status_code} -> {add_guest.get("Location")}')
edit_guest = guest.get(f'/posts/{mina_post.pk}/edit/')
check('游客访问编辑页被跳转',
      edit_guest.status_code == 302 and '/accounts/login/' in edit_guest['Location'],
      f'{edit_guest.status_code} -> {edit_guest.get("Location")}')
guest.post('/posts/new/', {'title': '游客文章', 'text': '不应被保存'})
check('游客提交新建不会创建文章', BlogPost.objects.count() == start_count)

# Mina 登录，新建文章
mina = Client()
check('Mina 登录成功', mina.login(username='mina', password='BlogDemo2026'))
new_title = '测试文章：决策边界为什么看起来是锯齿状'
new_text = ('用类别编号画图时，两个网格点之间的边界会被插值成阶梯状。'
            '这道阶梯属于画图的采样方式，不是模型本身。')
published = mina.post('/posts/new/', {'title': new_title, 'text': new_text}, follow=True)
post = BlogPost.objects.filter(title=new_title).first()
check('Mina 发布文章成功', published.status_code == 200 and post is not None)
check('新文章的作者是 Mina', post is not None and post.owner.username == 'mina')
check('新文章有自己的详情页',
      bool(published.redirect_chain) and f'/posts/{post.pk}/' in published.redirect_chain[0][0])

# 编辑页 GET 回填原标题
edit_form = mina.get(f'/posts/{post.pk}/edit/')
check('作者打开编辑表单', edit_form.status_code == 200 and new_title in edit_form.content.decode())
(OUT / '03_edit_form_as_author.html').write_text(edit_form.content.decode(), encoding='utf-8')

# 保存修改：同一条记录，标题变化，文章数量不变
edited_title = '测试文章：修改后的决策边界说明'
count_before = BlogPost.objects.count()
saved = mina.post(f'/posts/{post.pk}/edit/', {'title': edited_title, 'text': new_text}, follow=True)
post.refresh_from_db()
saved_body = saved.content.decode()
check('作者保存修改成功', saved.status_code == 200 and post.title == edited_title)
check('修改更新的是同一行', BlogPost.objects.count() == count_before)
check('修改后作者不变', post.owner.username == 'mina')
check('修改后正文不变', post.text == new_text)
(OUT / '04_edit_saved_detail.html').write_text(saved_body, encoding='utf-8')
print('修改后的页面：', plain_page(saved_body)[:160])

# 空标题：表单回到 200，数据库保持不变
bad = mina.post(f'/posts/{post.pk}/edit/', {'title': '', 'text': new_text})
post.refresh_from_db()
bad_body = bad.content.decode()
check('空标题被表单拒绝',
      bad.status_code == 200 and ('必填' in bad_body or 'required' in bad_body.lower())
      and post.title == edited_title)

# Kai 登录后编辑 Mina 的文章：403，标题不变
kai = Client()
check('Kai 登录成功', kai.login(username='kai', password='BlogDemo2026'))
refused = kai.get(f'/posts/{post.pk}/edit/')
check('Kai 不能打开 Mina 的编辑页', refused.status_code == 403, f'状态码 {refused.status_code}')
refused_post = kai.post(f'/posts/{post.pk}/edit/', {'title': '被篡改的标题', 'text': '被篡改的正文'})
post.refresh_from_db()
check('Kai 的提交没有改动数据',
      refused_post.status_code == 403 and post.title == edited_title and post.text == new_text)
(OUT / '05_other_user_refused.html').write_text(refused.content.decode(), encoding='utf-8')
check('Kai 可以编辑自己的文章', kai.get(f'/posts/{kai_post.pk}/edit/').status_code == 200)

# 管理员后台
admin_client = Client()
check('管理员登录成功', admin_client.login(username='gwb', password='BlogAdmin2026'))
admin_page = admin_client.get('/admin/blogs/blogpost/')
check('管理员后台列出文章',
      admin_page.status_code == 200 and edited_title in admin_page.content.decode())
(OUT / '06_admin_post_list.html').write_text(admin_page.content.decode(), encoding='utf-8')

# 清理测试文章，让演示数据库回到验证前的状态
post.delete()
print('已删除测试文章，当前文章数：', BlogPost.objects.count())

passed = sum(results)
print(f'{passed}/{len(results)} 项检查通过')
sys.exit(0 if passed == len(results) else 1)
