
from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse

from notes.models import Note

User = get_user_model()

TEST_SLUG = 'moya-zametka'
AUTHOR_USERNAME = 'Лев Толстой'
READER_USERNAME = 'Читатель простой'


class BaseTestCase(TestCase):
    """Базовый класс."""
    NOTE_TITLE = 'Заголовок заметки'
    NOTE_TEXT = 'Текст заметки'
    NOTE_SLUG = 'zagolovok-zametki'

    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username=AUTHOR_USERNAME)
        cls.reader = User.objects.create(username=READER_USERNAME)
        cls.note = Note.objects.create(
            title='Название',
            text='Текст',
            author=cls.author,
            slug=TEST_SLUG
        )
        cls.home_url = reverse('notes:home')
        cls.list_url = reverse('notes:list')
        cls.add_url = reverse('notes:add')
        cls.detail_url = reverse('notes:detail', args=[TEST_SLUG])
        cls.edit_url = reverse('notes:edit', args=[TEST_SLUG])
        cls.delete_url = reverse('notes:delete', args=[TEST_SLUG])
        cls.success_url = reverse('notes:success')
        cls.login_url = reverse('users:login')
        cls.signup_url = reverse('users:signup')
        cls.logout_url = reverse('users:logout')
        cls.form_data = {
            'title': cls.NOTE_TITLE,
            'text': cls.NOTE_TEXT,
            'slug': cls.NOTE_SLUG
        }
        cls.edit_form_data = {
            'title': 'Новый заголовок',
            'text': 'Новый текст',
            'slug': 'novyy-zagolovok'
        }
        cls.author_client = Client()
        cls.author_client.force_login(cls.author)
        cls.reader_client = Client()
        cls.reader_client.force_login(cls.reader)
        cls.anonymous_client = Client()
