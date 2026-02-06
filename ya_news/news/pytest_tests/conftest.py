import pytest

from datetime import datetime, timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test.client import Client
from django.urls import reverse
from django.utils import timezone

from news.models import News, Comment


User = get_user_model()


@pytest.fixture(autouse=True)
def enable_db_access_for_all_tests(db):
    pass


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
def news_id(news):
    return (news.id,)


@pytest.fixture
def anon_client():
    return Client()


@pytest.fixture
def home_url():
    return reverse('news:home')


@pytest.fixture
def home_page_news():
    """Фикстура для создания пачки новостей для тестовой домашней страницы."""
    today = datetime.today()
    news_data = [
        News(
            title=f'Новость {index}',
            text='Просто текст.',
            date=today - timedelta(days=index)
        )
        for index in range(settings.NEWS_COUNT_ON_HOME_PAGE + 1)
    ]
    News.objects.bulk_create(news_data)


@pytest.fixture
def detail_news():
    """Фикстура для создания новости с пачкой комментариев."""
    news = News.objects.create(title='Тестовая новость', text='Просто текст.')
    now = timezone.now()
    author = User.objects.create(username='Комментатор')
    for index in range(10):
        Comment.objects.create(
            news=news,
            author=author,
            text=f'Tекст {index}',
            created=now + timedelta(days=index)
        )
    return news


@pytest.fixture
def detail_url(detail_news):
    return reverse('news:detail', args=(detail_news.id,))
