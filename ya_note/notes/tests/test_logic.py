from django.contrib.auth import get_user_model
from django.urls import reverse

from notes.models import Note
from notes.tests.common import BaseTestCase

User = get_user_model()


class TestNoteCreation(BaseTestCase):
    def test_user_can_create_note(self):
        notes_count_before = Note.objects.count()
        response = self.author_client.post(self.add_url, data=self.form_data)
        self.assertRedirects(response, self.success_url)
        self.assertEqual(Note.objects.count(), notes_count_before + 1)
        new_note = Note.objects.get(title=self.NOTE_TITLE)
        self.assertEqual(new_note.author, self.author)

    def test_anonymous_user_cant_create_note(self):
        notes_count_before = Note.objects.count()
        response = self.anonymous_client.post(
            self.add_url, data=self.form_data)
        login_url = reverse('users:login')
        expected_url = f'{login_url}?next={self.add_url}'
        self.assertRedirects(response, expected_url)
        self.assertEqual(Note.objects.count(), notes_count_before)


class TestNoteSlugValidation(BaseTestCase):
    def test_not_unique_slug(self):
        self.form_data['slug'] = self.note.slug
        response = self.author_client.post(self.add_url, data=self.form_data)
        self.assertFormError(
            form=response.context['form'],
            field='slug',
            errors=(
                f"{self.note.slug} - такой slug уже существует, "
                "придумайте уникальное значение!"
            )
        )

    def test_empty_slug(self):
        notes_count_before = Note.objects.count()
        form_data = self.form_data.copy()
        form_data.pop('slug')
        response = self.author_client.post(self.add_url, data=form_data)
        self.assertRedirects(response, self.success_url)
        self.assertEqual(Note.objects.count(), notes_count_before + 1)
        new_note = Note.objects.get(title=self.NOTE_TITLE)
        self.assertEqual(new_note.author, self.author)


class TestNoteEditDelete(BaseTestCase):
    def test_author_can_edit_note(self):
        response = self.author_client.post(
            self.edit_url, data=self.edit_form_data)
        self.assertRedirects(response, self.success_url)
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, self.edit_form_data['title'])
        self.assertEqual(self.note.text, self.edit_form_data['text'])
        self.assertEqual(self.note.slug, self.edit_form_data['slug'])
        self.assertEqual(self.note.author, self.author)

    def test_author_can_delete_note(self):
        notes_count_before = Note.objects.count()
        response = self.author_client.post(self.delete_url)
        self.assertRedirects(response, self.success_url)
        self.assertEqual(Note.objects.count(), notes_count_before - 1)
