"""Project 3 的 Django 测试：公开阅读、登录跳转、作者权限、表单校验和后台。"""

from datetime import datetime

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost

User = get_user_model()


class BlogFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.mina = User.objects.create_user('mina', password='BlogDemo2026')
        cls.kai = User.objects.create_user('kai', password='BlogDemo2026')
        cls.admin = User.objects.create_superuser(
            'gwb', 'gwb@example.com', 'BlogAdmin2026'
        )
        cls.mina_post = BlogPost.objects.create(
            title='Mina 的测试文章', text='Mina 的测试正文。', owner=cls.mina
        )
        cls.kai_post = BlogPost.objects.create(
            title='Kai 的测试文章', text='Kai 的测试正文。', owner=cls.kai
        )
        BlogPost.objects.filter(pk=cls.mina_post.pk).update(
            date_added=timezone.make_aware(datetime(2026, 12, 18, 20, 0))
        )
        BlogPost.objects.filter(pk=cls.kai_post.pk).update(
            date_added=timezone.make_aware(datetime(2026, 12, 20, 15, 25))
        )
        cls.mina_post.refresh_from_db()
        cls.kai_post.refresh_from_db()

    def login_mina(self):
        self.client.login(username='mina', password='BlogDemo2026')

    def login_kai(self):
        self.client.login(username='kai', password='BlogDemo2026')

    # ---------- 公开阅读 ----------

    def test_guest_homepage_lists_posts_in_date_order(self):
        response = self.client.get(reverse('blogs:home'))
        self.assertEqual(response.status_code, 200)
        posts = list(response.context['posts'])
        self.assertEqual(posts, [self.kai_post, self.mina_post])
        self.assertContains(response, '2026年12月20日')
        self.assertContains(response, '2026年12月18日')

    def test_guest_reads_full_post(self):
        response = self.client.get(reverse('blogs:detail', args=[self.mina_post.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.mina_post.title)
        self.assertContains(response, self.mina_post.text)

    def test_missing_post_returns_404(self):
        response = self.client.get(reverse('blogs:detail', args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_detail_shows_edit_button_only_to_author(self):
        url = reverse('blogs:detail', args=[self.mina_post.pk])
        self.assertNotContains(self.client.get(url), '编辑本文')
        self.login_mina()
        self.assertContains(self.client.get(url), '编辑本文')

    # ---------- 游客权限 ----------

    def test_guest_is_redirected_from_new_post(self):
        response = self.client.get(reverse('blogs:new_post'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response['Location'])
        self.assertIn('next=/posts/new/', response['Location'])

    def test_guest_is_redirected_from_edit_post(self):
        url = reverse('blogs:edit_post', args=[self.mina_post.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response['Location'])
        self.assertIn(f'next=/posts/{self.mina_post.pk}/edit/', response['Location'])

    def test_guest_post_cannot_create_post(self):
        count = BlogPost.objects.count()
        response = self.client.post(
            reverse('blogs:new_post'),
            {'title': '游客文章', 'text': '不应被保存。'},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(BlogPost.objects.count(), count)

    def test_get_logout_is_not_allowed(self):
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)

    # ---------- 新建 ----------

    def test_mina_publishes_post_with_owner_from_request(self):
        self.login_mina()
        response = self.client.post(
            reverse('blogs:new_post'),
            {'title': '新建测试文章', 'text': '新建测试正文。'},
        )
        post = BlogPost.objects.get(title='新建测试文章')
        self.assertRedirects(response, reverse('blogs:detail', args=[post.pk]))
        self.assertEqual(post.owner, self.mina)

    def test_forged_owner_field_is_ignored(self):
        self.login_mina()
        response = self.client.post(
            reverse('blogs:new_post'),
            {
                'title': '伪造作者测试',
                'text': '作者应为当前登录用户。',
                'owner': self.kai.pk,
            },
        )
        post = BlogPost.objects.get(title='伪造作者测试')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(post.owner, self.mina)

    # ---------- 编辑 ----------

    def test_author_edit_form_is_prefilled(self):
        self.login_mina()
        response = self.client.get(
            reverse('blogs:edit_post', args=[self.mina_post.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.mina_post.title)
        self.assertContains(response, self.mina_post.text)

    def test_author_edits_title_updates_same_row(self):
        self.login_mina()
        count = BlogPost.objects.count()
        response = self.client.post(
            reverse('blogs:edit_post', args=[self.mina_post.pk]),
            {'title': '修改后的标题', 'text': self.mina_post.text},
        )
        self.mina_post.refresh_from_db()
        self.assertRedirects(
            response, reverse('blogs:detail', args=[self.mina_post.pk])
        )
        self.assertEqual(self.mina_post.title, '修改后的标题')
        self.assertEqual(self.mina_post.owner, self.mina)
        self.assertEqual(BlogPost.objects.count(), count)

    def test_author_edits_body_updates_same_row(self):
        self.login_mina()
        count = BlogPost.objects.count()
        response = self.client.post(
            reverse('blogs:edit_post', args=[self.mina_post.pk]),
            {'title': self.mina_post.title, 'text': '修改后的正文内容。'},
        )
        self.mina_post.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.mina_post.text, '修改后的正文内容。')
        self.assertEqual(BlogPost.objects.count(), count)

    def test_edit_ignores_forged_owner(self):
        self.login_mina()
        self.client.post(
            reverse('blogs:edit_post', args=[self.mina_post.pk]),
            {
                'title': self.mina_post.title,
                'text': self.mina_post.text,
                'owner': self.kai.pk,
            },
        )
        self.mina_post.refresh_from_db()
        self.assertEqual(self.mina_post.owner, self.mina)

    def test_empty_title_is_rejected(self):
        self.login_mina()
        response = self.client.post(
            reverse('blogs:edit_post', args=[self.mina_post.pk]),
            {'title': '', 'text': self.mina_post.text},
        )
        self.mina_post.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertIn('title', response.context['form'].errors)
        self.assertEqual(self.mina_post.title, 'Mina 的测试文章')

    # ---------- 非作者 ----------

    def test_other_user_cannot_open_edit_form(self):
        self.login_kai()
        response = self.client.get(
            reverse('blogs:edit_post', args=[self.mina_post.pk])
        )
        self.assertEqual(response.status_code, 403)
        self.assertContains(response, '你只能编辑自己的文章。', status_code=403)

    def test_other_user_post_does_not_change_post(self):
        self.login_kai()
        response = self.client.post(
            reverse('blogs:edit_post', args=[self.mina_post.pk]),
            {'title': '被篡改的标题', 'text': '被篡改的正文。'},
        )
        self.mina_post.refresh_from_db()
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.mina_post.title, 'Mina 的测试文章')
        self.assertEqual(self.mina_post.text, 'Mina 的测试正文。')

    def test_other_user_can_edit_own_post(self):
        self.login_kai()
        response = self.client.post(
            reverse('blogs:edit_post', args=[self.kai_post.pk]),
            {'title': 'Kai 修改后的标题', 'text': self.kai_post.text},
        )
        self.kai_post.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.kai_post.title, 'Kai 修改后的标题')

    # ---------- 安全与后台 ----------

    def test_script_tags_are_escaped(self):
        self.login_mina()
        payload = '<script>alert(1)</script>'
        self.client.post(
            reverse('blogs:new_post'),
            {'title': payload, 'text': '转义测试正文。'},
        )
        post = BlogPost.objects.get(text='转义测试正文。')
        response = self.client.get(reverse('blogs:detail', args=[post.pk]))
        self.assertContains(response, '&lt;script&gt;alert(1)&lt;/script&gt;')
        self.assertNotContains(response, payload)

    def test_admin_post_list(self):
        self.client.force_login(self.admin)
        response = self.client.get(
            reverse('admin:blogs_blogpost_changelist')
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.mina_post.title)
        self.assertContains(response, self.kai_post.title)
