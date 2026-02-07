from http import HTTPStatus

from django.contrib.auth import get_user_model

from notes.tests.common import BaseTestCase

User = get_user_model()


class TestRoutes(BaseTestCase):
    """Тест маршрутов."""
    def test_status_codes(self):
        test_cases = [
            (self.home_url, self.anonymous_client, HTTPStatus.OK),
            (self.login_url, self.anonymous_client, HTTPStatus.OK),
            (self.signup_url, self.anonymous_client, HTTPStatus.OK),
            (self.list_url, self.author_client, HTTPStatus.OK),
            (self.list_url, self.reader_client, HTTPStatus.OK),
            (self.add_url, self.author_client, HTTPStatus.OK),
            (self.detail_url, self.author_client, HTTPStatus.OK),
            (self.detail_url, self.reader_client, HTTPStatus.NOT_FOUND),
            (self.edit_url, self.author_client, HTTPStatus.OK),
            (self.edit_url, self.reader_client, HTTPStatus.NOT_FOUND),
            (self.delete_url, self.author_client, HTTPStatus.OK),
            (self.delete_url, self.reader_client, HTTPStatus.NOT_FOUND),
        ]
        for url, client, expected_status in test_cases:
            with self.subTest(url=url, client=client,
                              status=expected_status):
                response = client.get(url)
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
