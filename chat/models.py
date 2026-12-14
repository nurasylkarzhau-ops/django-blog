from django.conf import settings
from django.db import models
from django.utils import timezone

class Article(models.Model):
    title = models.CharField('Заголовок', max_length=200)
    text = models.TextField('Содержание')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    publication_date = models.DateField('Дата публикации', default=timezone.localdate)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                               related_name='articles')

    class Meta:
        ordering = ['-publication_date', '-created_at']

    def __str__(self):
        return self.title
