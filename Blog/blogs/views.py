"""Project 3 的视图：主页、文章详情、新建和编辑。

访问规则都在服务端判断：游客可以读；登录用户才可以新建；只有作者本人
才能编辑自己的文章。
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PostForm
from .models import BlogPost


def home(request):
    """公开主页：列出全部文章，最新的在前，同一天按 id 倒序。"""
    posts = BlogPost.objects.order_by('-date_added', '-pk')
    return render(request, 'blogs/home.html', {'posts': posts})


def detail(request, pk):
    """一篇文章的完整正文；游客也可以打开。"""
    post = get_object_or_404(BlogPost, pk=pk)
    return render(request, 'blogs/detail.html', {'post': post})


@login_required
def new_post(request):
    """新建文章：游客会被 @login_required 送到登录页。

    只有作者填写的 title 和 text 从表单来；owner 由服务端设成当前
    登录用户，不能由浏览器伪造。
    """
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            messages.success(request, 'Post published.')
            return redirect('blogs:detail', pk=post.pk)
    else:
        form = PostForm()
    return render(request, 'blogs/new_post.html', {'form': form})


@login_required
def edit_post(request, pk):
    """编辑文章：先检查访问权限，再处理表单。

    登录检查由 @login_required 完成；作者检查在建表单之前完成，
    不是作者会立刻得到 403，表单都不会被处理。
    """
    post = get_object_or_404(BlogPost, pk=pk)

    if post.owner != request.user:
        raise PermissionDenied('You can only edit your own posts.')

    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'Post updated.')
            return redirect('blogs:detail', pk=post.pk)
    else:
        form = PostForm(instance=post)
    return render(request, 'blogs/edit_post.html', {'form': form, 'post': post})
