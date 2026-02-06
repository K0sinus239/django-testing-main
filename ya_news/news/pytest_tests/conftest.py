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
def detail_url(news):
    return reverse('news:detail', args=[news.id])


@pytest.fixture
def edit_url(comment):
    return reverse('news:edit', args=[comment.id])


@pytest.fixture
def delete_url(comment):
    return reverse('news:delete', args=[comment.id])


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
        text='Текст комментария',
    )


@pytest.fixture
def anon_client():
    return Client()


@pytest.fixture
def home_url():
    return reverse('news:home')


@pytest.fixture
def login_url():
    return reverse('users:login')


@pytest.fixture
def signup_url():
    return reverse('users:signup')


@pytest.fixture
def home_page_news():
    today = datetime.today()
    News.objects.bulk_create(
        News(
            title=f'Новость {index}',
            text='Просто текст.',
            date=today - timedelta(days=index)
        )
        for index in range(settings.NEWS_COUNT_ON_HOME_PAGE + 1)
    )


@pytest.fixture
def detail_news(news, author):
    now = timezone.now()
    Comment.objects.bulk_create(
        Comment(news=news, author=author, text=f'Tекст {index}')
        for index in range(10)
    )
    comments = Comment.objects.filter(news=news)
    for index, comment in enumerate(comments):
        comment.created = now + timedelta(days=index)
        comment.save(update_fields=['created'])
    return news


@pytest.fixture
def detail_url(detail_news):
    return reverse('news:detail', args=(detail_news.id,))
