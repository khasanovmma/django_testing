from django.test import Client, TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from pytils.translit import slugify

from notes.models import Note

User = get_user_model()


class NoteCreateTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username="Автор")
        cls.author_client = Client()
        cls.author_client.force_login(cls.author)
        cls.note_slug_data = {
            "slug": "new-note-slug",
        }
        cls.create_note_data = {
            "title": "Новая заметка",
            "text": "Текст новой заметки",
        }
        cls.create_note_data_with_slug = {
            **cls.create_note_data,
            **cls.note_slug_data,
        }
        cls.note_create_url = reverse("notes:add")

    def test_authenticated_user_can_create_note(self):
        """Аутентифицированный пользователь может создать заметку."""
        self.author_client.post(
            self.note_create_url,
            self.create_note_data_with_slug,
        )
        self.assertEqual(Note.objects.count(), 1)
        note = Note.objects.first()
        self.assertIsNotNone(note)
        self.assertEqual(note.title, self.create_note_data_with_slug["title"])
        self.assertEqual(note.text, self.create_note_data_with_slug["text"])
        self.assertEqual(note.slug, self.create_note_data_with_slug["slug"])
        self.assertEqual(note.author, self.author)

    def test_anonymous_user_cant_create_note(self):
        """Анонимный пользователь не может создать заметку."""
        self.client.post(self.note_create_url, self.create_note_data)
        self.assertEqual(Note.objects.count(), 0)

    def test_cant_create_duplicate_note_slug(self):
        """Нельзя создать заметку с уже существующим slug."""
        note = Note.objects.create(
            author=self.author,
            **self.create_note_data_with_slug,
        )
        self.author_client.post(
            self.note_create_url,
            self.create_note_data_with_slug,
        )
        self.assertEqual(Note.objects.count(), 1)
        self.assertEqual(note.title, self.create_note_data_with_slug["title"])
        self.assertEqual(note.text, self.create_note_data_with_slug["text"])
        self.assertEqual(note.slug, self.create_note_data_with_slug["slug"])
        self.assertEqual(note.author, self.author)

    def test_generate_auto_not_slug(self):
        """
        Если slug не передан, он должен автоматически генерироваться
        из заголовка.
        """
        self.author_client.post(
            self.note_create_url,
            self.create_note_data,
        )
        note = Note.objects.get(title=self.create_note_data["title"])
        self.assertEqual(note.slug, slugify(self.create_note_data["title"]))


class NoteUpdateDeleteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username="Автор")
        cls.author_client = Client()
        cls.author_client.force_login(cls.author)
        cls.not_author = User.objects.create(username="Не автор")
        cls.not_author_client = Client()
        cls.not_author_client.force_login(cls.not_author)
        cls.create_note_data = {
            "title": "Новая заметка",
            "text": "Текст новой заметки",
            "slug": "new-note-slug",
        }
        cls.note = Note.objects.create(
            author=cls.author,
            **cls.create_note_data,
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
        self.not_author_client.post(
            self.note_update_url,
            self.update_note_data,
        )
        note = Note.objects.get(id=self.note.id)
        self.assertEqual(note.title, self.create_note_data["title"])
        self.assertEqual(note.text, self.create_note_data["text"])
        self.assertEqual(note.slug, self.create_note_data["slug"])

    def test_author_can_delete_note(self):
        """Автор может удалить свою заметку."""
        self.author_client.post(self.note_delete_url)
        self.assertEqual(Note.objects.count(), 0)

    def test_other_author_cant_delete_other_note(self):
        """Другой пользователь не может удалить чужую заметку."""
        self.not_author_client.post(self.note_delete_url)
        note_count = Note.objects.count()
        self.assertEqual(note_count, 1)
