from django.test import Client, TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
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
            slug="note-slug",
            author=cls.author,
        )

    def test_page_note_list_in_object_list(self):
        response = self.author_client.get(reverse("notes:list"))
        self.assertIn("object_list", response.context)

    def test_page_note_not_in_other_author_list(self):
        response_author_page = self.author_client.get(reverse("notes:list"))
        response_not_author_page = self.not_author_client.get(
            path=reverse("notes:list"),
        )

        self.assertNotIn(
            response_author_page.context["object_list"],
            response_not_author_page.context["object_list"],
        )

    def test_create_and_edit_pages_have_forms(self):
        create_response = self.author_client.get(reverse("notes:add"))
        edit_response = self.author_client.get(
            reverse("notes:edit", kwargs={"slug": self.note.slug})
        )
        self.assertIn("form", create_response.context)
        self.assertIsInstance(create_response.context["form"], NoteForm)
        self.assertIn("form", edit_response.context)
        self.assertIsInstance(edit_response.context["form"], NoteForm)
