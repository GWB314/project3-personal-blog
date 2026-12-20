"""为本地演示创建账号和两篇初始文章。

在 P3博客 目录运行（先完成 Blog 里的 migrate）：
    ..\\.venv\\Scripts\\python.exe seed_demo.py

这是本地演示用的脚本，不是课程要求提交的一部分。账号只在本地有效。
"""

import os
import sys
from pathlib import Path

P3 = Path(__file__).resolve().parent
BLOG = P3 / 'Blog'
sys.path.insert(0, str(BLOG))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blog.settings')

import django  # noqa: E402

django.setup()

from django.contrib.auth.models import User  # noqa: E402

from blogs.models import BlogPost  # noqa: E402

DEMO_PASSWORD = 'BlogDemo2026'
ADMIN_PASSWORD = 'BlogAdmin2026'

POSTS = [
    ('mina', 'Why I rebuilt a vision encoder in plain NumPy',
     'The first project asked for an OpenCLIP image tower without PyTorch. '
     'The model is a single feed-forward chain, so most of the work was moving '
     'array shapes around. The patch grid and the attention transpose were the '
     'two places that cost me the most time.'),
    ('kai', 'Drawing a classifier instead of describing it',
     'The second project showed what a fitted classifier predicts. Nineteen '
     'thousand probes give a clear picture of the decision regions, and the '
     'probability panels show where the model is uncertain. Two classifiers with '
     'the same accuracy can look very different.'),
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

for username, title, text in POSTS:
    post, made = BlogPost.objects.get_or_create(
        title=title, owner=users[username],
        defaults={'text': text},
    )
    print(('created' if made else 'kept   '), username, '->', post.title)

print('users:', ', '.join(sorted(users)))
print('total posts:', BlogPost.objects.count())
print('admin superuser: gwb /', ADMIN_PASSWORD)
print('demo users: mina and kai /', DEMO_PASSWORD)
