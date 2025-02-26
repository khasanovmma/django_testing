from django.test import Client, TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from notes.models import Note
from pytils.translit import slugify

User = get_user_model()


class NoteCreateTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username="Автор")
        cls.author_client = Client()
        cls.author_client.force_login(cls.author)
        cls.anonymous_user = Client()

    def test_authenticated_user_can_create_note(self):
        self.author_client.post(
            reverse("notes:add"), {"title": "New Note", "text": "Content"}
        )
        self.assertEqual(Note.objects.count(), 1)

    def test_anonymous_user_cant_create_note(self):
        self.client.logout()
        self.anonymous_user.post(
            reverse("notes:add"), {"title": "Anon Note", "text": "Content"}
        )
        self.assertEqual(Note.objects.count(), 0)

    def test_cant_create_duplicate_note_slug(self):
        Note.objects.create(
            title="Заголовок",
            text="Текст заметки",
            slug="test-slug",
            author=self.author,
        )
        self.author_client.post(
            reverse("notes:add"),
            {
                "title": "Заголовок2",
                "text": "Текст заметк2",
                "slug": "test-slug",
            },
        )
        self.assertEqual(Note.objects.count(), 1)

    def test_generate_auto_not_slug(self):
        self.author_client.post(
            reverse("notes:add"),
            {"title": "Заголовок", "text": "Текст заметк"},
        )
        note = Note.objects.first()
        self.assertEqual(note.slug, slugify("Заголовок"))


class NoteUpdateTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username="Автор")
        cls.author_client = Client()
        cls.author_client.force_login(cls.author)
        cls.not_author = User.objects.create(username="Не автор")
        cls.not_author_client = Client()
        cls.not_author_client.force_login(cls.not_author)
        cls.anonymous_user = Client()

    def test_author_can_update_note(self):
        note = Note.objects.create(
            title="Заголовок Test",
            text="Текст заметки Test",
            author=self.author,
        )
        self.author_client.post(
            reverse("notes:edit", kwargs={"slug": note.slug}),
            {
                "title": "Заголовок Test Updated",
                "text": "Текст заметки Test Updated",
            },
        )
        note.refresh_from_db()
        self.assertEqual(note.title, "Заголовок Test Updated")
        self.assertEqual(note.text, "Текст заметки Test Updated")

    def test_anonymus_and_author_users_cant_update_note(self):
        note = Note.objects.create(
            title="Заголовок Test",
            text="Текст заметки Test",
            author=self.author,
        )
        self.anonymous_user.post(
            reverse("notes:edit", kwargs={"slug": note.slug}),
            {
                "title": "Заголовок Anonymous User",
                "text": "Текст заметки Test Anonymous User",
            },
        )
        note.refresh_from_db()
        self.assertNotEqual(note.title, "Заголовок Anonymous User")

        self.not_author_client.post(
            reverse("notes:edit", kwargs={"slug": note.slug}),
            {
                "title": "Заголовок Test Not Author",
                "text": "Текст заметки Test Not Author",
            },
        )
        note.refresh_from_db()
        self.assertNotEqual(note.title, "Заголовок Test Not Author")


class NoteDeleteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username="Автор")
        cls.author_client = Client()
        cls.author_client.force_login(cls.author)
        cls.not_author = User.objects.create(username="Не автор")
        cls.not_author_client = Client()
        cls.not_author_client.force_login(cls.not_author)
        cls.anonymous_user = Client()

    def test_author_can_delete_note(self):
        note = Note.objects.create(
            title="Test Note", text="Content", author=self.author
        )
        self.author_client.post(
            reverse(
                "notes:delete",
                kwargs={"slug": note.slug},
            )
        )
        self.assertEqual(Note.objects.count(), 0)

    def test_anonymus_and_author_users_cant_delete_note(self):
        note = Note.objects.create(
            title="Заголовок Test",
            text="Текст заметки Test",
            author=self.author,
        )

        self.anonymous_user.post(
            reverse(
                "notes:delete",
                kwargs={"slug": note.slug},
            )
        )
        note.refresh_from_db()
        note_count = Note.objects.count()
        self.assertEqual(note_count, 1)

        self.not_author_client.post(
            reverse("notes:delete", kwargs={"slug": note.slug}),
        )
        note.refresh_from_db()
        note_count = Note.objects.count()
        self.assertEqual(note_count, 1)
