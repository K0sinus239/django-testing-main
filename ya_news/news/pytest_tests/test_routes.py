import pytest

from http import HTTPStatus

from pytest_django.asserts import assertRedirects


@pytest.mark.parametrize(
    'client_name, url_fixture_name, expected_status',
    [
        (None, 'home_url', HTTPStatus.OK),
        (None, 'login_url', HTTPStatus.OK),
        (None, 'signup_url', HTTPStatus.OK),
        (None, 'detail_url', HTTPStatus.OK),
        ('author_client', 'edit_url', HTTPStatus.OK),
        ('author_client', 'delete_url', HTTPStatus.OK),
        ('not_author_client', 'edit_url', HTTPStatus.NOT_FOUND),
        ('not_author_client', 'delete_url', HTTPStatus.NOT_FOUND),
    ]
)
def test_pages_access_rights(request, client_name, url_fixture_name,
                             expected_status):
    client = request.getfixturevalue(client_name or 'anon_client')
    url = request.getfixturevalue(url_fixture_name)
    response = client.get(url)
    assert response.status_code == expected_status


@pytest.mark.parametrize('url_fixture_name', ['edit_url', 'delete_url'])
def test_anonymous_redirects(request, anon_client, url_fixture_name):
    login_url = request.getfixturevalue('login_url')
    url = request.getfixturevalue(url_fixture_name)
    expected_redirect = f'{login_url}?next={url}'
    assertRedirects(anon_client.get(url), expected_redirect)
