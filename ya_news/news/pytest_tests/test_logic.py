from django.urls import reverse
import pytest

from news.models import Comment
from news.forms import BAD_WORDS, WARNING


@pytest.mark.django_db
def test_anonymous_user_cant_create_comment(client, news, comment_text_data):
    url = reverse("news:detail", kwargs={"pk": news.id})
    client.post(url, data=comment_text_data)
    assert Comment.objects.count() == 0


@pytest.mark.django_db
def test_user_can_create_comment(
    author_client,
    author,
    news,
    comment_text_data,
):
    url = reverse("news:detail", kwargs={"pk": news.id})
    response = author_client.post(url, data=comment_text_data)
    assert response.url == f"{url}#comments"
    assert Comment.objects.count() == 1
    comment = Comment.objects.get()
    assert comment.text == comment_text_data["text"]
    assert comment.news == news
    assert comment.author == author


@pytest.mark.django_db
def test_user_cant_use_bad_words(author_client, news):
    url = reverse("news:detail", kwargs={"pk": news.id})
    for bad_word in BAD_WORDS:
        bad_words_data = {"text": f"Какой-то текст, {bad_word}, еще текст"}
        response = author_client.post(url, data=bad_words_data)
        assert WARNING in response.context["form"].errors["text"]
        assert Comment.objects.count() == 0


@pytest.mark.django_db
def test_author_can_delete_comment(author_client, comment):
    url = reverse("news:delete", kwargs={"pk": comment.id})
    author_client.delete(url)
    assert Comment.objects.count() == 0


@pytest.mark.django_db
def test_user_cant_delete_comment_of_another_user(not_author_client, comment):
    url = reverse("news:delete", kwargs={"pk": comment.id})
    not_author_client.delete(url)
    assert Comment.objects.count() == 1


@pytest.mark.django_db
def test_author_can_edit_comment(author_client, comment):
    url = reverse("news:edit", kwargs={"pk": comment.id})
    new_text = "Обновлённый комментарий"
    author_client.post(url, data={"text": new_text})
    comment.refresh_from_db()
    assert comment.text == new_text


@pytest.mark.django_db
def test_user_cant_edit_comment_of_another_user(not_author_client, comment):
    url = reverse("news:edit", kwargs={"pk": comment.id})
    new_text = "Обновлённый комментарий"
    not_author_client.post(url, data={"text": new_text})
    comment.refresh_from_db()
    assert comment.text == "Текст комментария"


@pytest.mark.django_db
def test_comment_deleted_from_page(author_client, comment, client):
    delete_url = reverse("news:delete", kwargs={"pk": comment.id})
    news_url = reverse("news:detail", kwargs={"pk": comment.news.id})
    author_client.delete(delete_url)
    response = client.get(news_url)
    assert comment.text not in response.content.decode()


@pytest.mark.django_db
def test_comment_not_created_with_empty_text(author_client, news):
    url = reverse("news:detail", kwargs={"pk": news.id})
    author_client.post(url, data={"text": ""})
    assert Comment.objects.count() == 0
