from http import HTTPStatus

from django.urls import reverse

import pytest
from pytest_django.asserts import assertRedirects

pytestmark = pytest.mark.django_db

COMMENT_ID = pytest.lazy_fixture('comment_id_for_args')


@pytest.mark.parametrize(
    'name, args, expected_status',
    [
        ('news:home', None, HTTPStatus.OK),
        ('users:login', None, HTTPStatus.OK),
        ('users:signup', None, HTTPStatus.OK),
    ],
)
def test_pages_availability(client, name, args, expected_status):
    url = reverse(name, args=args)
    response = client.get(url)
    assert response.status_code == expected_status


@pytest.mark.parametrize(
    'name, args',
    [
        ('news:edit', COMMENT_ID),
        ('news:delete', COMMENT_ID),
    ],
)
def test_redirects(client, name, args):
    login_url = reverse('users:login')
    url = reverse(name, args=args)
    expected_url = f'{login_url}?next={url}'
    assertRedirects(client.get(url), expected_url)
