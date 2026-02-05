from django.contrib.auth import get_user_model

from notes.forms import NoteForm
from notes.tests.common import BaseTestCase

User = get_user_model()


class TestNotesListForDifferentUsers(BaseTestCase):
    def test_author_sees_own_note(self):
        response = self.author_client.get(self.list_url)
        object_list = response.context['object_list']
        self.assertIn(self.note, object_list)

    def test_not_author_does_not_see_note(self):
        response = self.reader_client.get(self.list_url)
        object_list = response.context['object_list']
        self.assertNotIn(self.note, object_list)


class TestNotesPagesContainForm(BaseTestCase):
    def test_pages_contain_form(self):
        urls = [
            (self.add_url, 'add page'),
            (self.edit_url, 'edit page')
        ]
        for url, name in urls:
            with self.subTest(url=url, page=name):
                response = self.author_client.get(url)
                self.assertIn('form', response.context)
                self.assertIsInstance(response.context['form'], NoteForm)
