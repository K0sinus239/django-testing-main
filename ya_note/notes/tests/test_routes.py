from http import HTTPStatus

from django.contrib.auth import get_user_model

from notes.tests.common import BaseTestCase

User = get_user_model()


class TestRoutes(BaseTestCase):
    """Тест маршрутов."""
    def test_status_codes(self):
        test_cases = [
            (self.home_url, None, HTTPStatus.OK),
            (self.login_url, None, HTTPStatus.OK),
            (self.signup_url, None, HTTPStatus.OK),
            (self.list_url, self.author.username, HTTPStatus.OK),
            (self.list_url, self.reader.username, HTTPStatus.OK),
            (self.add_url, self.author.username, HTTPStatus.OK),
            (self.detail_url, self.author.username, HTTPStatus.OK),
            (self.detail_url, self.reader.username, HTTPStatus.NOT_FOUND),
            (self.edit_url, self.author.username, HTTPStatus.OK),
            (self.edit_url, self.reader.username, HTTPStatus.NOT_FOUND),
            (self.delete_url, self.author.username, HTTPStatus.OK),
            (self.delete_url, self.reader.username, HTTPStatus.NOT_FOUND),
        ]
        for url, username, expected_status in test_cases:
            with self.subTest(url=url, username=username,
                              status=expected_status):
                if username is None:
                    response = self.anonymous_client.get(url)
                elif username == self.author.username:
                    response = self.author_client.get(url)
                else:
                    response = self.reader_client.get(url)
                self.assertEqual(response.status_code, expected_status)

    def test_redirects(self):
        """Проверка редиректов."""
        test_cases = [
            (self.list_url, f'{self.login_url}?next={self.list_url}'),
            (self.add_url, f'{self.login_url}?next={self.add_url}'),
            (self.detail_url, f'{self.login_url}?next={self.detail_url}'),
            (self.edit_url, f'{self.login_url}?next={self.edit_url}'),
            (self.delete_url, f'{self.login_url}?next={self.delete_url}'),
        ]
        for url, expected_redirect in test_cases:
            with self.subTest(url=url, expected_redirect=expected_redirect):
                response = self.anonymous_client.get(url)
                self.assertRedirects(response, expected_redirect)
