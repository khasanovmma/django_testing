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
        cls.note_data_slug = {"slug": "test-slug"}
        cls.note = Note.objects.create(
            title="Заголовок",
            text="Текст заметки",
            author=cls.author,
            **cls.note_data_slug,
        )
        cls.note_detail_url = reverse(
            "notes:detail",
            kwargs=cls.note_data_slug,
        )
        cls.note_update_url = reverse(
            "notes:edit",
            kwargs=cls.note_data_slug,
        )
        cls.note_delete_url = reverse(
            "notes:delete",
            kwargs=cls.note_data_slug,
        )
        cls.note_list_url = reverse("notes:list")
        cls.home_url = reverse("notes:home")
        cls.login_url = reverse("users:login")
        cls.logout_url = reverse("users:logout")
        cls.signup_url = reverse("users:signup")
        cls.note_success_url = reverse("notes:success")
        cls.note_create_url = reverse("notes:add")

    def test_pages_availability(self):
        """
        Проверяет доступность страниц для неавторизованного пользователя.

        Ожидаемый результат: страницы доступны (HTTP 200 OK).
        """
        urls = (
            self.home_url,
            self.login_url,
            self.logout_url,
            self.signup_url,
        )
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_availability_pages_for_authenticated_user(self):
        """
        Проверяет доступность страниц для авторизованного пользователя.

        Ожидаемый результат: страницы доступны (HTTP 200 OK).
        """
        urls = (
            self.note_list_url,
            self.note_success_url,
            self.note_create_url,
        )
        for url in urls:
            with self.subTest(url=url):
                response = self.author_client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_pages_note_accessible_only_to_author(self):
        """
        Проверяет доступность страниц заметки только для её автора.

        - Автор должен иметь доступ (HTTP 200 OK).
        - Не автор должен получать ошибку (HTTP 404 Not Found).
        """
        urls = (
            self.note_detail_url,
            self.note_update_url,
            self.note_delete_url,
        )
        clients_statuses = (
            (self.author_client, HTTPStatus.OK),
            (self.not_author_client, HTTPStatus.NOT_FOUND),
        )

        for client, status in clients_statuses:
            for url in urls:
                with self.subTest(client=client, url=url):
                    response = client.get(url)
                    self.assertEqual(response.status_code, status)

    def test_anonymous_user_redirects(self):
        """
        Проверяет, что анонимный пользователь перенаправляется на страницу
        входа при попытке доступа к защищённым страницам.

        Ожидаемый результат: редирект на страницу входа с параметром next.
        """
        urls = [
            self.note_list_url,
            self.note_success_url,
            self.note_create_url,
            self.note_detail_url,
            self.note_update_url,
            self.note_delete_url,
        ]
        for reversed_url in urls:
            with self.subTest(reversed_url=reversed_url):
                response = self.client.get(reversed_url)
                redirect_url = f"{self.login_url}?next={reversed_url}"
                self.assertRedirects(response, redirect_url)
