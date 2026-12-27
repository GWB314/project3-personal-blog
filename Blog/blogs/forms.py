"""新建和编辑共用的文章表单。

表单只接收作者能改的两个字段：标题和正文。新建时直接保存；编辑时把
已有的 post 作为 instance 传进来，Django 才会更新原来那一行，而不是
新建一条记录。
"""

from django import forms

from .models import BlogPost


class PostForm(forms.ModelForm):
    """标题和正文的表单；新建与编辑用同一个类。"""

    class Meta:
        model = BlogPost
        fields = ['title', 'text']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': '请输入文章标题'}),
            'text': forms.Textarea(attrs={'placeholder': '在这里写下文章正文……'}),
        }
