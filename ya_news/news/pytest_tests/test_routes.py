from http import HTTPStatus

from pytest_django.asserts import assertRedirects
import pytest


@pytest.mark.django_db
@pytest.mark.parametrize(
    "url",
    (
        pytest.lazy_fixture("home_url"),
        pytest.lazy_fixture("login_url"),
        pytest.lazy_fixture("logout_url"),
        pytest.lazy_fixture("signup_url"),
        pytest.lazy_fixture("news_detail_url"),
    ),
)
def test_pages_availability_for_anonymous_user(client, url):
    """
    Проверяет, что анонимный пользователь может получить доступ
    к страницам: главной, входа, выхода, регистрации и деталям новости.
    """
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.parametrize(
    "parametrized_client, expected_status",
    (
        (pytest.lazy_fixture("not_author_client"), HTTPStatus.NOT_FOUND),
        (pytest.lazy_fixture("author_client"), HTTPStatus.OK),
    ),
)
@pytest.mark.parametrize(
    "url",
    (
        pytest.lazy_fixture("update_comment_url"),
        pytest.lazy_fixture("delete_comment_url"),
    ),
)
def test_pages_availability_for_different_users(
    parametrized_client, url, expected_status
):
    """
    Проверяет, что авторизованный автор комментария
    имеет доступ к редактированию и удалению комментария,
    а другие пользователи получают ошибку 404.
    """
    response = parametrized_client.get(url)
    assert response.status_code == expected_status


@pytest.mark.django_db
@pytest.mark.parametrize(
    "url",
    (
        pytest.lazy_fixture("update_comment_url"),
        pytest.lazy_fixture("delete_comment_url"),
    ),
)
def test_redirects(client, url, login_url):
    """
    Проверяет, что неавторизованный пользователь
    перенаправляется на страницу входа при попытке
    редактирования или удаления комментария.
    """
    expected_url = f"{login_url}?next={url}"
    response = client.get(url)
    assertRedirects(response, expected_url)
