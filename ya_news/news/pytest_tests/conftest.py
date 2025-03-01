from django.urls import reverse
import pytest

from django.test.client import Client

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
def news_id_data(news):
    return {"pk": news.id}


@pytest.fixture
def comment_text_data():
    return {"text": "Текст комментария"}


@pytest.fixture
def comment(news, author, comment_text_data):
    return Comment.objects.create(
        news=news,
        author=author,
        **comment_text_data,
    )


@pytest.fixture
def comment_id_data(comment):
    return {"pk": comment.id}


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
def detail_url(news_id_data):
    return reverse("news:detail", kwargs=news_id_data)


@pytest.fixture
def update_comment_url(comment_id_data):
    return reverse("news:edit", kwargs=comment_id_data)


@pytest.fixture
def delete_comment_url(comment_id_data):
    return reverse("news:delete", kwargs=comment_id_data)
