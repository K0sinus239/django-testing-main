import pytest

from django.conf import settings
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from datetime import datetime, timedelta

from news.forms import CommentForm
from news.models import News, Comment

pytestmark = pytest.mark.django_db

User = get_user_model()


def test_news_order(client):
    """Новости на домашней странице отсортированы по дате (новые сверху)."""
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
    url = reverse('news:home')
    response = client.get(url)
    object_list = response.context['object_list']
    all_dates = [news.date for news in object_list]
    sorted_dates = sorted(all_dates, reverse=True)
    assert all_dates == sorted_dates


def test_comments_order(client):
    """Комментарии на странице новости отсортированы по дате."""
    news = News.objects.create(title='Тестовая новость', text='Просто текст.')
    author = User.objects.create(username='Комментатор')
    now = timezone.now()
    for index in range(10):
        comment = Comment.objects.create(
            news=news, author=author, text=f'Tекст {index}',
        )
        comment.created = now + timedelta(days=index)
        comment.save()
    detail_url = reverse('news:detail', args=(news.id,))
    response = client.get(detail_url)
    assert 'news' in response.context
    news_obj = response.context['news']
    all_comments = news_obj.comment_set.all()
    all_timestamps = [comment.created for comment in all_comments]
    sorted_timestamps = sorted(all_timestamps)
    assert all_timestamps == sorted_timestamps


def test_anonymous_client_has_no_form(client):
    """Аноним не видит форму на странице новости."""
    news = News.objects.create(title='Тестовая новость', text='Просто текст.')
    detail_url = reverse('news:detail', args=(news.id,))
    response = client.get(detail_url)
    assert 'form' not in response.context


def test_authorized_client_has_form(author_client):
    """Авторизованный пользователь видит форму CommentForm."""
    news = News.objects.create(title='Тестовая новость', text='Просто текст.')
    author = User.objects.create(username='Комментатор')
    author_client.force_login(author)
    detail_url = reverse('news:detail', args=(news.id,))
    response = author_client.get(detail_url)
    assert 'form' in response.context
    assert isinstance(response.context['form'], CommentForm)
