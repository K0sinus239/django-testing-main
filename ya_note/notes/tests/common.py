
from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse

from notes.models import Note

User = get_user_model()

TEST_SLUG = 'moya-zametka'
AUTHOR_USERNAME = 'Лев Толстой'
READER_USERNAME = 'Читатель простой'

HOME_URL = 'notes:home'
LIST_URL = 'notes:list'
ADD_URL = 'notes:add'
SUCCESS_URL = 'notes:success'
DETAIL_URL = 'notes:detail'
EDIT_URL = 'notes:edit'
DELETE_URL = 'notes:delete'
LOGIN_URL = 'users:login'
SIGNUP_URL = 'users:signup'
LOGOUT_URL = 'users:logout'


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
        cls.list_url = reverse('notes:list')
        cls.add_url = reverse('notes:add')
        cls.detail_url = reverse('notes:detail', args=[TEST_SLUG])
        cls.edit_url = reverse('notes:edit', args=[TEST_SLUG])
        cls.delete_url = reverse('notes:delete', args=[TEST_SLUG])
        cls.success_url = reverse('notes:success')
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

    def setUp(self):
        self.author_client = Client()
        self.author_client.force_login(self.author)
        self.reader_client = Client()
        self.reader_client.force_login(self.reader)
        self.anonymous_client = Client()
