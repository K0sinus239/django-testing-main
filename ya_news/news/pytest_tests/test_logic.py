from http import HTTPStatus

from django.urls import reverse

from pytest_django.asserts import assertRedirects

from news.forms import BAD_WORDS, WARNING
from news.models import Comment

COMMENT_TEXT = 'Текст комментария'
NEW_COMMENT_TEXT = 'Обновлённый комментарий'


class TestCommentCreation:
    def test_anonymous_user_cant_create_comment(self, anon_client, news):
        url = reverse('news:detail', args=(news.id,))
        anon_client.post(url, data={'text': COMMENT_TEXT})
        assert Comment.objects.count() == 0

    def test_user_can_create_comment(self, author_client, news):
        url = reverse('news:detail', args=(news.id,))
        response = author_client.post(url, data={'text': COMMENT_TEXT})
        assertRedirects(response, f'{url}#comments')
        assert Comment.objects.count() == 1

    def test_user_cant_use_bad_words(self, author_client, news):
        url = reverse('news:detail', args=(news.id,))
        bad_data = {'text': f'Какой-то текст, {BAD_WORDS[0]}, еще текст'}
        response = author_client.post(url, data=bad_data)
        assert response.context['form'].errors['text'] == [WARNING]
        assert Comment.objects.count() == 0


class TestCommentEditDelete:
    def test_author_can_delete_comment(self, author_client, comment, news):
        delete_url = reverse('news:delete', args=(comment.id,))
        news_url = reverse('news:detail', args=(news.id,))
        response = author_client.delete(delete_url)
        assertRedirects(response, f'{news_url}#comments')
        assert Comment.objects.count() == 0

    def test_user_cant_delete_comment_of_another_user(
            self, not_author_client, comment):
        url = reverse('news:delete', args=(comment.id,))
        response = not_author_client.delete(url)
        assert response.status_code == HTTPStatus.NOT_FOUND
        assert Comment.objects.count() == 1

    def test_author_can_edit_comment(self, author_client, comment, news):
        edit_url = reverse('news:edit', args=(comment.id,))
        news_url = reverse('news:detail', args=(news.id,))
        response = author_client.post(
            edit_url, data={'text': NEW_COMMENT_TEXT})
        assertRedirects(response, f'{news_url}#comments')
        comment.refresh_from_db()
        assert comment.text == NEW_COMMENT_TEXT

    def test_user_cant_edit_comment_of_another_user(
            self, not_author_client, comment):
        url = reverse('news:edit', args=(comment.id,))
        response = not_author_client.post(url, data={'text': NEW_COMMENT_TEXT})
        assert response.status_code == HTTPStatus.NOT_FOUND
        comment.refresh_from_db()
        assert comment.text == 'Текст комментария'
