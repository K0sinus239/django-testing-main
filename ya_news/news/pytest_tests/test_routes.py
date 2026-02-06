import pytest
from http import HTTPStatus
from django.urls import reverse
from pytest_django.asserts import assertRedirects


@pytest.mark.parametrize('name', [
    'news:home',
    'users:login',
    'users:signup',
])
def test_pages_no_args(client, name):
    url = reverse(name)
    assert client.get(url).status_code == HTTPStatus.OK


def test_detail_page(client, news):
    url = reverse('news:detail', args=[news.id])
    assert client.get(url).status_code == HTTPStatus.OK


@pytest.mark.parametrize(
    'client_name, name, expected_status',
    [
        ('author_client', 'news:edit', HTTPStatus.OK),
        ('author_client', 'news:delete', HTTPStatus.OK),
        ('not_author_client', 'news:edit', HTTPStatus.NOT_FOUND),
        ('not_author_client', 'news:delete', HTTPStatus.NOT_FOUND),
    ]
)
def test_comment_access_rights(
        request, comment, client_name, name, expected_status):
    client = request.getfixturevalue(client_name)
    url = reverse(name, args=(comment.id,))
    response = client.get(url)
    assert response.status_code == expected_status


@pytest.mark.parametrize('name', ['news:edit', 'news:delete'])
def test_anonymous_redirects(anon_client, comment, name):
    login_url = reverse('users:login')
    url = reverse(name, args=(comment.id,))
    expected_redirect = f'{login_url}?next={url}'
    assertRedirects(anon_client.get(url), expected_redirect)
