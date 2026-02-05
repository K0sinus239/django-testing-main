from http import HTTPStatus

from django.contrib.auth import get_user_model

from django.urls import reverse

from notes.tests.common import BaseTestCase

User = get_user_model()


class TestRoutes(BaseTestCase):
    """Тест маршрутов."""
    def test_pages_availability(self):
        """Тест доступности страниц."""
        for name, args in [('notes:home', None), ('users:login', None),
                           ('users:signup', None)]:
            self.assertEqual(self.client.get(reverse(name, args=args)).
                             status_code, HTTPStatus.OK, name)
        for user in [self.author, self.reader]:
            self.client.force_login(user)
            for name in ['notes:list', 'notes:add']:
                self.assertEqual(self.client.get(reverse(name)).status_code,
                                 HTTPStatus.OK, f"{user.username}-{name}")
        for user, status in [(self.author, HTTPStatus.OK),
                             (self.reader, HTTPStatus.NOT_FOUND)]:
            self.client.force_login(user)
            for name in ['notes:edit', 'notes:delete', 'notes:detail']:
                self.assertEqual(
                    self.client.get(reverse(name, args=(self.note.slug,))).
                    status_code, status, f"{user.username}-{name}"
                )

    def test_redirect_for_anonymous_client(self):
        """Тест перенаправления на логин."""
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

    def test_logout_method(self):
        """Тест доступности Logout для авторизованных."""
        logout_url = reverse('users:logout')
        response = self.client.get(logout_url)
        self.assertEqual(response.status_code, HTTPStatus.METHOD_NOT_ALLOWED)
        self.client.force_login(self.author)
        response = self.client.post(logout_url)
        self.assertEqual(response.status_code, HTTPStatus.OK)
