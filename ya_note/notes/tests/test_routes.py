from http import HTTPStatus

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from notes.models import Note

User = get_user_model()


class TestRoutes(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username='Лев Толстой')
        cls.reader = User.objects.create(username='Читатель простой')
        cls.note = Note.objects.create(
            title='Моя заметка',
            text='Текст заметки',
            author=cls.author,
            slug='moya-zametka'
        )

    def test_home_available_for_anonymous(self):
        """Главная страница доступна анонимному пользователю."""
        url = reverse('notes:home')
        response = self.client.get(url)
        self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_authorized_user_access(self):
        """notes/, done/, add/ доступны авторизованному пользователю."""
        self.client.force_login(self.author)
        urls = [
            ('notes:list', None),
            ('notes:add', None),
            ('notes:success', None),
        ]
        for name, args in urls:
            with self.subTest(name=name):
                url = reverse(name, args=args) if args else reverse(name)
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_only_author_access(self):
        """detail/edit/delete только для автора заметки."""
        urls = ('notes:edit', 'notes:delete', 'notes:detail')
        self.client.force_login(self.author)
        for name in urls:
            with self.subTest(user='author', name=name):
                url = reverse(name, args=(self.note.slug,))
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)
        self.client.force_login(self.reader)
        for name in urls:
            with self.subTest(user='reader', name=name):
                url = reverse(name, args=(self.note.slug,))
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)

    def test_anonymous_redirect_to_login(self):
        """Анонимный пользователь перенаправляется на страницу входа."""
        login_url = reverse('users:login')
        urls = [
            ('notes:list', None),
            ('notes:add', None),
            ('notes:edit', (self.note.slug,)),
            ('notes:delete', (self.note.slug,)),
            ('notes:detail', (self.note.slug,)),
        ]
        for name, args in urls:
            with self.subTest(name=name):
                url = reverse(name, args=args) if args else reverse(name)
                redirect_url = f'{login_url}?next={url}'
                response = self.client.get(url)
                self.assertRedirects(response, redirect_url)

    def test_auth_pages_available(self):
        """login/signup доступны всем, logout только POST."""
        urls = [
            ('users:login', None),
            ('users:signup', None),
        ]
        for name, args in urls:
            with self.subTest(name=name):
                url = reverse(name, args=args)
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)
        logout_url = reverse('users:logout')
        response = self.client.get(logout_url)
        self.assertEqual(response.status_code, HTTPStatus.METHOD_NOT_ALLOWED)
        self.client.force_login(self.author)
        response = self.client.post(logout_url)
        self.assertEqual(response.status_code, HTTPStatus.OK)
