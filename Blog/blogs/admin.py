from django.contrib import admin

from .models import BlogPost

admin.site.site_header = '个人博客后台'
admin.site.site_title = '个人博客后台'
admin.site.index_title = '内容管理'


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'date_added')
    list_filter = ('owner',)
    search_fields = ('title', 'text')
    readonly_fields = ('date_added',)
