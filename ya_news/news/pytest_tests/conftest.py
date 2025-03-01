from datetime import timedelta

from django.conf import settings
from django.test.client import Client
from django.urls import reverse
from django.utils import timezone
import pytest

from news.models import Comment, News


@pytest.fixture
def author(django_user_model):
    return django_user_model.objects.create(username="Автор")


@pytest.fixture
def author_client(author):
    client = Client()
    client.force_login(author)
    return client


@pytest.fixture
def not_author(django_user_model):
    return django_user_model.objects.create(username="Не автор")


@pytest.fixture
def not_author_client(not_author):
    client = Client()
    client.force_login(not_author)
    return client


@pytest.fixture
def news():
    return News.objects.create(title="Заголовок", text="Текст")


@pytest.fixture
def comment_form_data():
    return {"text": "Текст коомментария из формы"}


@pytest.fixture
def comment(author, news):
    return Comment.objects.create(
        author=author,
        news=news,
        text="Текст комментария",
    )


@pytest.fixture
def home_url():
    return reverse("news:home")


@pytest.fixture
def login_url():
    return reverse("users:login")


@pytest.fixture
def logout_url():
    return reverse("users:logout")


@pytest.fixture
def signup_url():
    return reverse("users:signup")


@pytest.fixture
def news_detail_url(news):
    return reverse("news:detail", kwargs={"pk": news.id})


@pytest.fixture
def update_comment_url(comment):
    return reverse("news:edit", kwargs={"pk": comment.id})


@pytest.fixture
def delete_comment_url(comment):
    return reverse("news:delete", kwargs={"pk": comment.id})


@pytest.fixture
def create_multiple_news():
    num_news = settings.NEWS_COUNT_ON_HOME_PAGE + 1
    for i in range(num_news):
        News.objects.create(
            title=f"Новость {i}",
            text=f"Текст новости {i}",
            date=timezone.now() - timedelta(days=i),
        )


@pytest.fixture
def create_multiple_comment(news, author):
    num_comments = 3
    for i in range(num_comments):
        Comment.objects.create(
            news=news,
            text=f"Коммент {i}",
            created=timezone.now() - timedelta(days=i),
            author=author,
        )
