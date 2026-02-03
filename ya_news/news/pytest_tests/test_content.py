import pytest

from http import HTTPStatus

from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse

from news.forms import BAD_WORDS, WARNING
from news.models import Comment, News

User = get_user_model()


@pytest.fixture
def news():
    return News.objects.create(title='Заголовок', text='Текст')


@pytest.fixture
def comment(news, author):
    return Comment.objects.create(
        news=news, author=author, text='Текст комментария'
    )


@pytest.fixture
def comment_text():
    return 'Текст комментария'


@pytest.fixture
def new_comment_text():
    return 'Обновлённый комментарий'


@pytest.fixture
def news_url(news):
    return reverse('news:detail', args=(news.pk,))


@pytest.fixture
def url_to_comments(news_url):
    return f'{news_url}#comments'


@pytest.fixture
def edit_url(comment):
    return reverse('news:edit', args=(comment.pk,))


@pytest.fixture
def delete_url(comment):
    return reverse('news:delete', args=(comment.pk,))


@pytest.fixture
def form_data(comment_text):
    return {'text': comment_text}


@pytest.mark.django_db
class TestCommentCreation:
    def test_anonymous_user_cant_create_comment(self, news_url, form_data):
        client = Client()
        client.post(news_url, data=form_data)
        assert Comment.objects.count() == 0

    def test_user_can_create_comment(
            self, news_url, form_data, author_client, news, author):
        response = author_client.post(news_url, data=form_data)
        assert response.url == f'{news_url}#comments'
        assert Comment.objects.count() == 1
        comment = Comment.objects.first()
        assert comment.text == form_data['text']
        assert comment.news == news
        assert comment.author == author

    def test_user_cant_use_bad_words(self, news_url, author_client):
        bad_words_data = {'text': f'Какой-то текст, {BAD_WORDS[0]}, еще текст'}
        response = author_client.post(news_url, data=bad_words_data)
        form = response.context['form']
        assert form.errors['text'] == [WARNING]
        assert Comment.objects.count() == 0


@pytest.mark.django_db
class TestCommentEditDelete:
    def test_author_can_delete_comment(
            self, delete_url, url_to_comments, author_client, comment):
        response = author_client.delete(delete_url)
        assert response.url == url_to_comments
        assert response.status_code == HTTPStatus.FOUND
        assert Comment.objects.count() == 0

    def test_user_cant_delete_comment_of_another_user(
            self, delete_url, not_author_client, comment):
        response = not_author_client.delete(delete_url)
        assert response.status_code == HTTPStatus.NOT_FOUND
        assert Comment.objects.count() == 1

    def test_author_can_edit_comment(
            self, edit_url, url_to_comments,
            form_data, author_client, comment):
        response = author_client.post(edit_url, data=form_data)
        assert response.url == url_to_comments

        comment.refresh_from_db()
        assert comment.text == form_data['text']

    def test_user_cant_edit_comment_of_another_user(
            self, edit_url, form_data, not_author_client, comment,
            comment_text):
        response = not_author_client.post(edit_url, data=form_data)
        assert response.status_code == HTTPStatus.NOT_FOUND
        comment.refresh_from_db()
        assert comment.text == comment_text
