import pytest

from http import HTTPStatus

from pytest_django.asserts import assertRedirects, assertFormError

from news.forms import BAD_WORDS, WARNING
from news.models import Comment

COMMENT_TEXT = 'Текст комментария'
NEW_COMMENT_TEXT = 'Обновлённый комментарий'


class TestCommentCreation:
    def test_anonymous_user_cant_create_comment(self, anon_client, news,
                                                detail_url):
        comments_count = Comment.objects.count()
        anon_client.post(detail_url, data={'text': COMMENT_TEXT})
        assert Comment.objects.count() == comments_count

    def test_user_can_create_comment(self, author_client, news, detail_url):
        comments_count = Comment.objects.count()
        response = author_client.post(detail_url, data={'text': COMMENT_TEXT})
        assertRedirects(response, f'{detail_url}#comments')
        assert Comment.objects.count() == comments_count + 1

    @pytest.mark.parametrize(
        'bad_word',
        BAD_WORDS,
        ids=lambda word: f'bad_word_{word}'
    )
    def test_user_cant_use_bad_words(self, author_client, news, detail_url,
                                     bad_word):
        comments_count = Comment.objects.count()
        bad_data = {'text': f'Какой-то текст, {bad_word}, еще текст'}
        response = author_client.post(detail_url, data=bad_data)
        assertFormError(response.context['form'],
                        'text', errors=WARNING)
        assert Comment.objects.count() == comments_count

    def test_author_can_delete_comment(self, author_client, comment,
                                       delete_url, detail_url):
        comments_before = Comment.objects.count()
        comment_id = comment.id
        response = author_client.delete(delete_url)
        assertRedirects(response, f'{detail_url}#comments')
        assert Comment.objects.count() == comments_before - 1
        assert not Comment.objects.filter(id=comment_id).exists()

    def test_user_cant_delete_comment_of_another_user(self, not_author_client,
                                                      delete_url, comment):
        comments_before = Comment.objects.count()
        response = not_author_client.delete(delete_url)
        assert response.status_code == HTTPStatus.NOT_FOUND
        assert Comment.objects.count() == comments_before

    def test_author_can_edit_comment(self, author_client, comment, edit_url,
                                     detail_url):
        old_text = comment.text
        response = author_client.post(edit_url,
                                      data={'text': NEW_COMMENT_TEXT})
        assertRedirects(response, f'{detail_url}#comments')
        updated_comment = Comment.objects.get(id=comment.id)
        assert updated_comment.text == NEW_COMMENT_TEXT
        assert updated_comment.text != old_text

    def test_user_cant_edit_comment_of_another_user(self, not_author_client,
                                                    edit_url, comment):
        original_text = comment.text
        response = not_author_client.post(edit_url, data={
            'text': NEW_COMMENT_TEXT})
        assert response.status_code == HTTPStatus.NOT_FOUND
        comment.refresh_from_db()
        assert comment.text == original_text
