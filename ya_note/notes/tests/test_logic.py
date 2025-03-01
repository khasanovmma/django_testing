from django.test import Client, TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from pytils.translit import slugify

from notes.models import Note
from notes.forms import WARNING

User = get_user_model()


class NoteCreateTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username="Автор")
        cls.author_client = Client()
        cls.author_client.force_login(cls.author)
        cls.note_form_data = {
            "title": "Новая заметка",
            "text": "Текст новой заметки",
            "slug": "new-note-slug",
        }
        cls.note_create_url = reverse("notes:add")
        cls.note = Note.objects.create(author=cls.author, **cls.note_form_data)

    def test_authenticated_user_can_create_note(self):
        """Аутентифицированный пользователь может создать заметку."""
        self.author_client.post(
            self.note_create_url,
            self.note_form_data,
        )
        self.assertEqual(Note.objects.count(), 1)
        note = Note.objects.first()
        self.assertEqual(note.title, self.note_form_data["title"])
        self.assertEqual(note.text, self.note_form_data["text"])
        self.assertEqual(note.slug, self.note_form_data["slug"])
        self.assertEqual(note.author, self.author)

    def test_anonymous_user_cant_create_note(self):
        """Анонимный пользователь не может создать заметку."""
        note_count_before = Note.objects.count()
        self.client.post(self.note_create_url, self.note_form_data)
        note_count_after = Note.objects.count()
        self.assertEqual(note_count_before, note_count_after)

    def test_cant_create_duplicate_note_slug(self):
        """Нельзя создать заметку с уже существующим slug."""
        self.note_form_data["slug"] = self.note.slug
        response = self.author_client.post(
            self.note_create_url,
            self.note_form_data,
        )
        self.assertFormError(
            response,
            "form",
            "slug",
            f"{self.note.slug}{WARNING}",
        )

    def test_generate_auto_not_slug(self):
        """
        Если slug не передан, он должен автоматически генерироваться
        из заголовка.
        """
        Note.objects.all().delete()
        del self.note_form_data["slug"]
        self.author_client.post(
            self.note_create_url,
            self.note_form_data,
        )
        note = Note.objects.get()
        self.assertEqual(note.slug, slugify(self.note_form_data["title"]))


class NoteUpdateDeleteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username="Автор")
        cls.author_client = Client()
        cls.author_client.force_login(cls.author)
        cls.not_author = User.objects.create(username="Не автор")
        cls.not_author_client = Client()
        cls.not_author_client.force_login(cls.not_author)
        cls.note_form_data = {
            "title": "Новая заметка",
            "text": "Текст новой заметки",
            "slug": "new-note-slug",
        }
        cls.note = Note.objects.create(
            author=cls.author,
            **cls.note_form_data,
        )
        cls.note_update_url = reverse(
            "notes:edit",
            kwargs={"slug": cls.note.slug},
        )
        cls.update_note_data = {
            "title": "Измененная заметка",
            "text": "Измененный текст заметки",
            "slug": "update-note-slug",
        }
        cls.note_delete_url = reverse(
            "notes:delete",
            kwargs={"slug": cls.note.slug},
        )

    def test_author_can_update_note(self):
        """Автор может обновить свою заметку."""
        self.author_client.post(self.note_update_url, self.update_note_data)
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, self.update_note_data["title"])
        self.assertEqual(self.note.text, self.update_note_data["text"])
        self.assertEqual(self.note.slug, self.update_note_data["slug"])

    def test_other_author_cant_update_other_note(self):
        """Другой пользователь не может изменить чужую заметку."""
        note_before = Note.objects.get(id=self.note.id)
        self.not_author_client.post(
            self.note_update_url,
            self.update_note_data,
        )
        note_after = Note.objects.get(id=self.note.id)
        self.assertEqual(note_after.title, note_before.title)
        self.assertEqual(note_after.text, note_before.text)
        self.assertEqual(note_after.slug, note_before.slug)

    def test_author_can_delete_note(self):
        """Автор может удалить свою заметку."""
        self.author_client.post(self.note_delete_url)
        self.assertEqual(Note.objects.count(), 0)

    def test_other_author_cant_delete_other_note(self):
        """Другой пользователь не может удалить чужую заметку."""
        self.not_author_client.post(self.note_delete_url)
        note_count = Note.objects.count()
        self.assertEqual(note_count, 1)
