from django.contrib.auth import get_user_model
from django.conf import settings

from news.forms import CommentForm

User = get_user_model()


class TestHomePage:
    def test_news_order(self, client, home_url, home_page_news):
        response = client.get(home_url)
        object_list = response.context['object_list']
        all_dates = [news.date for news in object_list]
        sorted_dates = sorted(all_dates, reverse=True)
        assert all_dates == sorted_dates

    def test_home_page_news_count(self, client, home_url, home_page_news):
        response = client.get(home_url)
        object_list = response.context['object_list']
        expected_count = settings.NEWS_COUNT_ON_HOME_PAGE
        assert object_list.count() == expected_count


class TestDetailPage:
    def test_comments_order(self, client, detail_url, detail_news):
        response = client.get(detail_url)
        assert 'news' in response.context
        news = response.context['news']
        all_comments = news.comment_set.all()
        all_timestamps = [comment.created for comment in all_comments]
        sorted_timestamps = sorted(all_timestamps)
        assert all_timestamps == sorted_timestamps

    def test_anonymous_client_has_no_form(self, anon_client, detail_url):
        response = anon_client.get(detail_url)
        assert 'form' not in response.context

    def test_authorized_client_has_form(self, author_client, detail_url):
        response = author_client.get(detail_url)
        assert 'form' in response.context
        assert isinstance(response.context['form'], CommentForm)
