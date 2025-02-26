from http import HTTPStatus

from django.test import Client, TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from notes.models import Note

User = get_user_model()


class RoutesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create(username="Автор")
        cls.author_client = Client()
        cls.author_client.force_login(cls.author)
        cls.not_author = User.objects.create(username="Не автор")
        cls.not_author_client = Client()
        cls.not_author_client.force_login(cls.not_author)
        cls.anonymous_user = Client()

        cls.note = Note.objects.create(
            title="Заголовок",
            text="Текст заметки",
            slug="note-slug",
            author=cls.author,
        )
        cls.note_slug = {"slug": cls.note.slug}

    def test_pages_availability(self):
        urls = ("notes:home", "users:login", "users:logout", "users:signup")
        for name in urls:
            with self.subTest(name=name):
                url = reverse(name)
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_availability_pages_for_authenticated_user(self):
        urls = ("notes:list", "notes:success", "notes:add")
        for name in urls:
            with self.subTest(name=name):
                url = reverse(name)
                response = self.author_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_pages_note_accessible_only_to_author(self):

        urls = (
            ("notes:detail", self.note_slug),
            ("notes:edit", self.note_slug),
            ("notes:delete", self.note_slug),
        )
        for name, kwargs in urls:
            with self.subTest(name=name):
                response = self.author_client.get(reverse(name, kwargs=kwargs))
                self.assertEqual(response.status_code, HTTPStatus.OK)

        for name, kwargs in urls:
            with self.subTest(name=name):
                response = self.not_author_client.get(
                    reverse(
                        name,
                        kwargs=kwargs,
                    )
                )
                self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)

    def test_anonymous_user_redirects(self):
        urls = [
            ("notes:list", None),
            ("notes:success", None),
            ("notes:add", None),
            ("notes:detail", self.note_slug),
            ("notes:edit", self.note_slug),
            ("notes:delete", self.note_slug),
        ]
        for name, kwargs in urls:
            with self.subTest(name=name):
                reversed_url = reverse(name, kwargs=kwargs)
                response = self.anonymous_user.get(reversed_url)
                redirect_url = f"{reverse('users:login')}?next={reversed_url}"
                self.assertRedirects(response, redirect_url)
