import pytest

from django.urls import reverse
from django.test.client import Client

from news.models import News, Comment


@pytest.fixture
def author(django_user_model):
    return django_user_model.objects.create(username='Автор')


@pytest.fixture
def not_author(django_user_model):
    return django_user_model.objects.create(username='Не автор')


@pytest.fixture
def author_client(author):
    client = Client()
    client.force_login(author)
    return client


@pytest.fixture
def not_author_client(not_author):
    client = Client()
    client.force_login(not_author)
    return client


@pytest.fixture
def news():
    """News БЕЗ author — только title/text/date."""
    return News.objects.create(
        title='Заголовок',
        text='Текст заметки'
    )


@pytest.fixture
def comment(author, news):
    return Comment.objects.create(
        news=news,
        author=author,
        text='Текст комментария'
    )


@pytest.fixture
def comment_id_for_args(comment):
    return (comment.id,)


@pytest.fixture
def anonymous_client():
    """Анонимный клиент."""
    return Client()


@pytest.fixture
def multiple_news():
    """Несколько новостей для тестов сортировки."""
    return News.objects.bulk_create([
        News(title=f'News {i}', text=f'Text {i}')
        for i in range(5)
    ])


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
