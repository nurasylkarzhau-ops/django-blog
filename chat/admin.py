from django.contrib import admin
from .models import Article

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'publication_date', 'created_at')
    list_filter = ('publication_date',)
    search_fields = ('title', 'text', 'author__username')
    readonly_fields = ('created_at',)
