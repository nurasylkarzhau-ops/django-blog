from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from .models import Article
from .forms import ArticleForm


def register(request):
    if request.user.is_authenticated:
        return redirect('blog')
    form = UserCreationForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('blog')
    return render(request, 'register.html', {'form': form})


def blog(request):
    return render(request, 'blog.html', {'articles': Article.objects.select_related('author')})


def article_detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    return render(request, 'article_detail.html', {'article': article})


@login_required
def article_create(request):
    form = ArticleForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        article = form.save(commit=False)
        article.author = request.user
        article.save()
        return redirect('article_detail', pk=article.pk)
    return render(request, 'article_form.html', {'form': form, 'heading': 'Новая статья'})


def own_article(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if article.author_id != request.user.pk:
        raise PermissionDenied
    return article


@login_required
def article_edit(request, pk):
    article = own_article(request, pk)
    form = ArticleForm(request.POST if request.method == 'POST' else None, instance=article)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('article_detail', pk=article.pk)
    return render(request, 'article_form.html', {'form': form, 'heading': 'Редактирование статьи'})


@login_required
@require_http_methods(['GET', 'POST'])
def article_delete(request, pk):
    article = own_article(request, pk)
    if request.method == 'POST':
        article.delete()
        return redirect('blog')
    return render(request, 'article_confirm_delete.html', {'article': article})
