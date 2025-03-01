from django.conf import settings
import pytest

from news.forms import CommentForm


@pytest.mark.django_db
def test_news_limit_on_homepage(client, home_url, create_multiple_news):
    response = client.get(home_url)
    assert "object_list" in response.context
    news_list = response.context["object_list"]
    assert news_list.count() == settings.NEWS_COUNT_ON_HOME_PAGE


@pytest.mark.django_db
def test_news_ordering_on_homepage(client, home_url, create_multiple_news):
    response = client.get(home_url)
    assert "object_list" in response.context
    news_list = list(response.context["object_list"])
    sorted_news_list = sorted(
        news_list,
        key=lambda news: news.date,
        reverse=True,
    )
    assert news_list == sorted_news_list


def test_comment_ordering_on_homepage(
    author_client, news_detail_url, create_multiple_comment
):

    response = author_client.get(news_detail_url)
    news = response.context["news"]
    comment_list = list(news.comment_set.all())
    sorted_comment_list = sorted(
        news.comment_set.all(),
        key=lambda comment: comment.created,
    )
    assert comment_list == sorted_comment_list


@pytest.mark.django_db
def test_form_anonymus_user(client, news_detail_url):
    response = client.get(news_detail_url)
    assert "form" not in response.context


def test_logged_client_has_form(author_client, news_detail_url):
    response = author_client.get(news_detail_url)
    form_in_context = response.context.get("form")
    assert isinstance(form_in_context, CommentForm)
