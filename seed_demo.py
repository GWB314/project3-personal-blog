"""为本地演示创建账号和两篇初始文章。

在 P3博客 目录运行（先完成 Blog 里的 migrate）：
    python seed_demo.py

这是本地演示用的脚本，不是课程要求提交的一部分。账号只在本地有效。
"""

import os
import sys
from datetime import datetime
from pathlib import Path

P3 = Path(__file__).resolve().parent
BLOG = P3 / 'Blog'
sys.path.insert(0, str(BLOG))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blog.settings')

import django  # noqa: E402

django.setup()

from django.contrib.auth.models import User  # noqa: E402
from django.utils import timezone  # noqa: E402

from blogs.models import BlogPost  # noqa: E402

DEMO_PASSWORD = 'BlogDemo2026'
ADMIN_PASSWORD = 'BlogAdmin2026'

POSTS = [
    ('mina', '用纯 NumPy 重写 OpenCLIP 图像编码器：从 patch 到注意力',
     '第一个项目要求不用 PyTorch 复现 OpenCLIP 的图像塔。'
     '整个模型是一条顺序的前馈链路，主要工作是把数组形状一步步对上。'
     '最费时间的两个地方是切 patch，以及注意力计算里的转置。',
     datetime(2026, 12, 18, 20, 0)),
    ('kai', '画出分类器的决策区域，而不只是描述它',
     '第二个项目展示了拟合好的分类器到底预测了什么。'
     '近两万个网格点把决策区域画得很清楚，概率面板则显示了模型在哪些地方没有把握。'
     '准确率接近的两个分类器，画出来可能完全不同。',
     datetime(2026, 12, 20, 15, 25)),
]


def ensure_user(username, password, superuser=False):
    user, _ = User.objects.get_or_create(username=username)
    user.is_staff = superuser
    user.is_superuser = superuser
    user.set_password(password)
    user.save()
    return user


users = {
    'mina': ensure_user('mina', DEMO_PASSWORD),
    'kai': ensure_user('kai', DEMO_PASSWORD),
    'gwb': ensure_user('gwb', ADMIN_PASSWORD, superuser=True),
}

for username, title, text, date_added in POSTS:
    post, made = BlogPost.objects.get_or_create(
        title=title, owner=users[username],
        defaults={'text': text},
    )
    # auto_now_add 不允许直接赋值，用 QuerySet.update 固定演示日期，方便看出按日期倒序。
    BlogPost.objects.filter(pk=post.pk).update(
        date_added=timezone.make_aware(date_added)
    )
    print(('已创建' if made else '已保留'), username, '->', post.title)

print('用户：', ', '.join(sorted(users)))
print('文章总数：', BlogPost.objects.count())
print('后台超级用户：gwb /', ADMIN_PASSWORD)
print('演示账号：mina、kai /', DEMO_PASSWORD)
