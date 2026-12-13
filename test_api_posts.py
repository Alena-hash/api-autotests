import pytest
import requests

BASE_URL = "https://" + ".".join(["jsonplaceholder", "typicode", "com"])
TIMEOUT = 10


def test_get_posts_list():
    response = requests.get(f"{BASE_URL}/posts", timeout=TIMEOUT)

    assert response.status_code == 200, f"Ожидали 200, получили {response.status_code}"
    assert response.elapsed.total_seconds() < 5.0, "Сервер отвечает слишком долго"

    data = response.json()
    assert isinstance(data, list), "Ответ должен быть списком"
    assert len(data) == 100, f"Ожидали 100 постов, пришло {len(data)}"

    first_post = data[0]
    assert isinstance(first_post["userId"], int)
    assert isinstance(first_post["id"], int)
    assert isinstance(first_post["title"], str)
    assert isinstance(first_post["body"], str)


def test_create_post():
    payload = {
        "title": "Тестовый заголовок QA",
        "body": "Проверяем создание записи через API",
        "userId": 1,
    }
    response = requests.post(f"{BASE_URL}/posts", json=payload, timeout=TIMEOUT)

    assert response.status_code == 201, "Пост не создался (ожидали статус 201)"

    data = response.json()
    assert data["title"] == payload["title"]
    assert data["body"] == payload["body"]
    assert "id" in data, "Сервер не вернул ID созданного поста"


def test_update_post_put():
    post_id = 1
    payload = {
        "id": post_id,
        "title": "Обновлённый заголовок (PUT)",
        "body": "Полностью обновлённый текст поста",
        "userId": 1,
    }
    response = requests.put(f"{BASE_URL}/posts/{post_id}", json=payload, timeout=TIMEOUT)

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["body"] == payload["body"]


def test_partial_update_post_patch():
    post_id = 1
    payload = {"title": "Точечное изменение только заголовка"}
    response = requests.patch(f"{BASE_URL}/posts/{post_id}", json=payload, timeout=TIMEOUT)

    assert response.status_code == 200
    assert response.json()["title"] == payload["title"]


def test_delete_post():
    post_id = 1
    response = requests.delete(f"{BASE_URL}/posts/{post_id}", timeout=TIMEOUT)

    assert response.status_code == 200


@pytest.mark.parametrize("invalid_id", [0, 99999, "abc"])
def test_get_nonexistent_post(invalid_id):
    response = requests.get(f"{BASE_URL}/posts/{invalid_id}", timeout=TIMEOUT)

    assert response.status_code == 404, f"Для ID {invalid_id} ожидали 404, получили {response.status_code}"


def test_get_comments_by_post_id():
    target_post_id = 1
    response = requests.get(f"{BASE_URL}/comments", params={"postId": target_post_id}, timeout=TIMEOUT)

    assert response.status_code == 200
    comments = response.json()
    assert len(comments) > 0, "Список комментариев не должен быть пустым"

    for comment in comments:
        assert comment["postId"] == target_post_id, "Вернулся комментарий от чужого поста"
        assert "@" in comment["email"], f"Некорректный формат email: {comment['email']}"


def test_get_user_nested_structure():
    user_id = 1
    response = requests.get(f"{BASE_URL}/users/{user_id}", timeout=TIMEOUT)

    assert response.status_code == 200
    user = response.json()

    assert user["id"] == user_id
    assert "address" in user and isinstance(user["address"], dict)
    assert "geo" in user["address"]
    assert "lat" in user["address"]["geo"] and "lng" in user["address"]["geo"]
    assert "company" in user and "name" in user["company"]
