from django.contrib.auth import get_user_model
from django.urls import reverse
from django.test import Client, TestCase

from notes.models import Note
from notes.forms import NoteForm

User = get_user_model()


class ContentTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username="Автор")
        cls.author_client = Client()
        cls.author_client.force_login(cls.author)
        cls.not_author = User.objects.create(username="Не автор")
        cls.not_author_client = Client()
        cls.not_author_client.force_login(cls.not_author)
        cls.note = Note.objects.create(
            title="Заголовок",
            text="Текст заметки",
            author=cls.author,
            slug="test-slug",
        )
        cls.note_update_url = reverse(
            "notes:edit",
            kwargs={
                "slug": cls.note.slug,
            },
        )
        cls.note_list_url = reverse("notes:list")
        cls.note_create_url = reverse("notes:add")

    def test_note_visibility_in_list(self):
        """
        Проверяет, что:
        1. Отдельная заметка передаётся на страницу со списком заметок.
        2. В список заметок одного пользователя не попадают заметки другого
        пользователя.
        """
        clients_expected = (
            (self.author_client, True),
            (self.not_author_client, False),
        )

        for client, expected in clients_expected:
            with self.subTest(client=client):
                response = client.get(self.note_list_url)
                note_in_list = self.note in response.context["object_list"]
                self.assertIs(note_in_list, expected)

    def test_create_and_edit_pages_have_forms(self):
        """
        Проверяет, что страницы создания и редактирования заметок содержат
        форму NoteForm.
        """
        urls = (
            self.note_create_url,
            self.note_update_url,
        )

        for url in urls:
            with self.subTest(url=url):
                response = self.author_client.get(url)
                self.assertIn("form", response.context)
                self.assertIsInstance(response.context["form"], NoteForm)
