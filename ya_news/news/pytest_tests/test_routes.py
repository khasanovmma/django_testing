from http import HTTPStatus

from django.urls import reverse
from pytest_django.asserts import assertRedirects

import pytest


@pytest.mark.django_db
@pytest.mark.parametrize(
    "name, kwargs",
    (
        ("news:home", None),
        ("users:login", None),
        ("users:logout", None),
        ("users:signup", None),
        ("news:detail", pytest.lazy_fixture("slug_for_kwargs")),
    ),
)
def test_pages_availability_for_anonymous_user(client, name, kwargs):
    url = reverse(name, kwargs=kwargs)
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
    "name",
    ("news:edit", "news:delete"),
)
def test_pages_availability_for_different_users(
    parametrized_client, name, comment, expected_status
):
    comment_edit_url = reverse(name, kwargs={"pk": comment.id})
    response = parametrized_client.get(comment_edit_url)
    assert response.status_code == expected_status


@pytest.mark.django_db
@pytest.mark.parametrize(
    "name, kwargs",
    (
        ("news:edit", pytest.lazy_fixture("slug_for_kwargs")),
        ("news:delete", pytest.lazy_fixture("slug_for_kwargs")),
    ),
)
def test_redirects(client, name, kwargs):
    login_url = reverse("users:login")
    url = reverse(name, kwargs=kwargs)
    expected_url = f"{login_url}?next={url}"
    response = client.get(url)
    assertRedirects(response, expected_url)
