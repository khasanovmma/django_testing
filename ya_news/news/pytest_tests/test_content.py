from datetime import timedelta

from django.conf import settings
from django.urls import reverse
from django.utils import timezone

import pytest

from news.models import Comment, News


@pytest.mark.django_db
def test_news_limit_on_homepage(client):
    num_news = 12
    for i in range(num_news):
        News.objects.create(
            title=f"Новость {i}",
            text=f"Текст новости {i}",
            date=timezone.now() - timedelta(days=i),
        )
    response = client.get(reverse("news:home"))
    news_list = response.context["object_list"]
    assert len(news_list) == settings.NEWS_COUNT_ON_HOME_PAGE


@pytest.mark.django_db
def test_news_ordering_on_homepage(client):
    News.objects.create(
        title="Старая новость",
        text="Текст",
        date=timezone.now() - timedelta(days=1),
    )
    News.objects.create(
        title="Свежая новость",
        text="Текст",
        date=timezone.now(),
    )
    response = client.get(reverse("news:home"))
    news_list = response.context["object_list"]
    assert list(News.objects.all()) == list(news_list)


def test_news_ordering_on_homepage(author, author_client, news):
    Comment.objects.create(
        news=news, text="Первый коммент", created=timezone.now(), author=author
    )
    Comment.objects.create(
        news=news,
        text="Второй коммент",
        created=timezone.now() + timedelta(days=1),
        author=author,
    )
    response = author_client.get(
        reverse(
            "news:detail",
            kwargs={"pk": news.id},
        )
    )
    news = response.context["news"]
    assert list(news.comment_set.all()) == list(news.comment_set.all())


@pytest.mark.django_db
@pytest.mark.parametrize(
    "name, kwargs",
    [("news:detail", pytest.lazy_fixture("slug_for_kwargs"))],
)
def test_form_anonymus_user(name, kwargs, client, comment_form_data):
    url = reverse(name, kwargs=kwargs)
    response = client.get(url)
    assert "form" not in response.context
