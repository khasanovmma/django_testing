from django.urls import reverse
import pytest
from pytest_django.asserts import assertFormError

from news.models import Comment
from news.forms import BAD_WORDS, WARNING


@pytest.mark.django_db
def test_anonymous_user_cant_create_comment(client, news, comment_form_data):
    url = reverse("news:detail", kwargs={"pk": news.id})
    client.post(url, data=comment_form_data)
    assert Comment.objects.count() == 0


@pytest.mark.django_db
def test_user_can_create_comment(
    author_client, author, news, comment_form_data, news_detail_url
):

    response = author_client.post(news_detail_url, data=comment_form_data)
    assert response.url == f"{news_detail_url}#comments"
    assert Comment.objects.count() == 1
    comment = Comment.objects.get()
    assert comment.text == comment_form_data["text"]
    assert comment.news == news
    assert comment.author == author


@pytest.mark.parametrize("bad_word", BAD_WORDS)
def test_user_cant_use_bad_words(
    author_client,
    bad_word,
    news_detail_url,
):
    bad_word_data = {"text": f"Неправильной комментарий. {bad_word}"}
    response = author_client.post(news_detail_url, data=bad_word_data)
    assertFormError(response, "form", "text", WARNING)
    assert Comment.objects.count() == 0


@pytest.mark.django_db
def test_author_can_delete_comment(author_client, delete_comment_url):
    author_client.delete(delete_comment_url)
    assert Comment.objects.count() == 0


@pytest.mark.django_db
def test_user_cant_delete_comment_of_another_user(
    not_author_client, delete_comment_url
):
    not_author_client.delete(delete_comment_url)
    assert Comment.objects.count() == 1


@pytest.mark.django_db
def test_author_can_edit_comment(
    author_client,
    update_comment_url,
    update_text_data,
    comment,
    news,
    author,
):
    author_client.post(update_comment_url, data=update_text_data)
    comment.refresh_from_db()
    assert comment.text == update_text_data["text"]
    assert comment.news == news
    assert comment.author == author


@pytest.mark.django_db
def test_user_cant_edit_comment_of_another_user(
    not_author_client,
    update_comment_url,
    update_text_data,
    comment_id_data,
    create_comment_data,
):

    not_author_client.post(update_comment_url, data=update_text_data)
    comment = Comment.objects.get(**comment_id_data)
    assert comment.text == create_comment_data["text"]
    assert comment.news == create_comment_data["news"]
    assert comment.author == create_comment_data["author"]
