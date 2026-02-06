from http import HTTPStatus

import pytest
from pytest_django.asserts import assertRedirects

from django.urls import reverse


class TestRoutes:
    @pytest.mark.parametrize('name, args', [
        ('news:home', None),
        ('news:detail', pytest.lazy_fixture('news_id')),
        ('users:login', None),
        ('users:signup', None),
    ])
    def test_pages_availability(self, client, name, args):
        url = reverse(name, args=args)
        assert client.get(url).status_code == HTTPStatus.OK

    def test_availability_for_comment_edit_and_delete(
            self, author_client, not_author_client, comment_id_for_args):
        users_statuses = [
            (author_client, HTTPStatus.OK),
            (not_author_client, HTTPStatus.NOT_FOUND),
        ]

        for client, expected_status in users_statuses:
            for name in ('news:edit', 'news:delete'):
                url = reverse(name, args=comment_id_for_args)
                response = client.get(url)
                assert response.status_code == expected_status, f"{name}: {
                    response.status_code} != {expected_status}"

    def test_redirect_for_anonymous_client(self, anon_client,
                                           comment_id_for_args):
        login_url = reverse('users:login')
        for name in ('news:edit', 'news:delete'):
            url = reverse(name, args=comment_id_for_args)
            redirect_url = f'{login_url}?next={url}'
            assertRedirects(anon_client.get(url), redirect_url)
