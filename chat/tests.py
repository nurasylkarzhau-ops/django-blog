from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Article

class BlogTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.author = User.objects.create_user(username='author', password='TestingPass123!')
        self.other = User.objects.create_user(username='other', password='TestingPass123!')
        self.article = Article.objects.create(title='First article', text='Hello', author=self.author)
        self.data = {'title': 'Updated', 'text': 'New content', 'publication_date': '2026-12-14'}

    def test_public_read(self):
        self.assertContains(self.client.get(reverse('blog')), self.article.title)
        self.assertContains(self.client.get(reverse('article_detail', args=[self.article.pk])), 'Hello')

    def test_guest_cannot_write(self):
        for name, args in [('article_create', []), ('article_edit', [self.article.pk]), ('article_delete', [self.article.pk])]:
            self.assertEqual(self.client.post(reverse(name, args=args), self.data).status_code, 302)
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, 'First article')

    def test_register_and_login(self):
        password = 'StrongExamplePassword329!'
        response = self.client.post(reverse('register'), {'username': 'newuser', 'password1': password, 'password2': password})
        self.assertRedirects(response, reverse('blog'))
        user = get_user_model().objects.get(username='newuser')
        self.assertTrue(user.check_password(password))
        self.client.post(reverse('logout'))
        self.assertRedirects(self.client.post(reverse('login'), {'username': 'newuser', 'password': password}), reverse('blog'))

    def test_create(self):
        self.client.force_login(self.author)
        response = self.client.post(reverse('article_create'), self.data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Article.objects.filter(title='Updated', author=self.author).exists())

    def test_owner_edit_and_delete(self):
        self.client.force_login(self.author)
        url = reverse('article_edit', args=[self.article.pk])
        self.assertContains(self.client.get(url), 'First article')
        self.client.post(url, self.data)
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, 'Updated')
        url = reverse('article_delete', args=[self.article.pk])
        self.client.get(url)
        self.assertTrue(Article.objects.filter(pk=self.article.pk).exists())
        self.client.post(url)
        self.assertFalse(Article.objects.filter(pk=self.article.pk).exists())

    def test_other_user_forbidden(self):
        self.client.force_login(self.other)
        for name in ['article_edit', 'article_delete']:
            url = reverse(name, args=[self.article.pk])
            self.assertEqual(self.client.get(url).status_code, 403)
            self.assertEqual(self.client.post(url, self.data).status_code, 403)
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, 'First article')
