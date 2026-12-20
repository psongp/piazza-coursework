from datetime import datetime, timedelta, timezone

import jwt

def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_missing_token(client):
    response = client.get("/posts")

    assert response.status_code == 401

def register_and_login(client, email):
    credentials = {
        "email": email,
        "password": "secret123"
    }

    response = client.post("/auth/register", json=credentials)

    assert response.status_code == 201
    assert response.json()["email"] == email
    assert "password" not in response.json()
    assert "password_hash" not in response.json()

    response = client.post("/auth/login", json=credentials)

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def create_post(client, headers, title, topics, expires_at=None):
    if expires_at is None:
        expires_at = datetime.now(timezone.utc) + timedelta(days=1)

    response = client.post(
        "/posts",
        headers=headers,
        json={
            "title": title,
            "body": "Example discussion",
            "topics": topics,
            "expires_at": expires_at.isoformat()
        }
    )

    assert response.status_code == 201

    return response.json()

def test_tc01_to_tc07(client):
    olga = register_and_login(client, "olga@example.com")
    nick = register_and_login(client, "nick@example.com")
    mary = register_and_login(client, "mary@example.com")
    nestor = register_and_login(client, "nestor@example.com")

    response = client.get("/posts")
    assert response.status_code == 401

    create_post(client, olga, "Olga's post", ["Tech"])
    create_post(client, nick, "Nick's post", ["Tech"])
    create_post(client, mary, "Mary's post", ["Tech"])

    response = client.get(
        "/posts",
        params={"topic": "Tech"},
        headers=nestor
    )

    assert response.status_code == 200

    posts = response.json()

    assert len(posts) == 3

    for post in posts:
        assert post["like_count"] == 0
        assert post["dislike_count"] == 0
        assert post["comments"] == []
        assert post["status"] == "Live"


def test_registration_and_login_errors(client):
    register_and_login(client, "olga@example.com")

    response = client.post("/auth/register", json={
        "email": "olga@example.com",
        "password": "secret123"
    })
    assert response.status_code == 409

    response = client.post("/auth/login", json={
        "email": "olga@example.com",
        "password": "incorrect"
    })
    assert response.status_code == 401

    response = client.post("/auth/register", json={
        "email": "invalid-email",
        "password": "secret123"
    })
    assert response.status_code == 422


def test_invalid_and_expired_tokens(client):
    from security import SECRET_KEY, ALGORITHM

    register_and_login(client, "olga@example.com")

    response = client.get(
        "/posts",
        headers={"Authorization": "Bearer invalid-token"}
    )
    assert response.status_code == 401

    expired_token = jwt.encode(
        {
            "sub": "olga@example.com",
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1)
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    response = client.get(
        "/posts",
        headers={"Authorization": f"Bearer {expired_token}"}
    )
    assert response.status_code == 401


def test_post_validation_and_filtering(client):
    headers = register_and_login(client, "olga@example.com")

    post = create_post(
        client, headers, "Multiple topics", ["Tech", "Health"]
    )

    for topic in ["Tech", "Health"]:
        response = client.get(
            "/posts",
            params={"topic": topic},
            headers=headers
        )

        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["id"] == post["id"]

    response = client.get("/posts/9999", headers=headers)
    assert response.status_code == 404

    valid_data = {
        "title": "Example",
        "body": "Example discussion",
        "topics": ["Tech"],
        "expires_at": (
            datetime.now(timezone.utc) + timedelta(days=1)
        ).isoformat()
    }

    invalid_fields = [
        {"title": "   "},
        {"body": ""},
        {"topics": []},
        {"topics": ["Business"]},
        {"expires_at": "2000-01-01T12:00:00Z"},
        {"expires_at": "2099-01-01T12:00:00"}
    ]

    for fields in invalid_fields:
        data = valid_data.copy()
        data.update(fields)

        response = client.post(
            "/posts", json=data, headers=headers
        )

        assert response.status_code == 422

def test_tc08_to_tc20(client, monkeypatch):
    import rules

    now = datetime(2030, 1, 1, tzinfo=timezone.utc)

    monkeypatch.setattr(rules, "utc_now", lambda: now)

    olga = register_and_login(client, "olga@example.com")
    nick = register_and_login(client, "nick@example.com")
    mary = register_and_login(client, "mary@example.com")
    nestor = register_and_login(client, "nestor@example.com")

    tech_expiry = now + timedelta(hours=2)
    health_expiry = now + timedelta(hours=1)

    create_post(client, olga, "Olga's post", ["Tech"], tech_expiry)

    nick_post = create_post(
        client, nick, "Nick's post", ["Tech"], tech_expiry
    )

    mary_post = create_post(
        client, mary, "Mary's post", ["Tech"], tech_expiry
    )

    mary_url = f"/posts/{mary_post['id']}"
    nick_url = f"/posts/{nick_post['id']}"

    # TC08
    for headers in [nick, olga]:
        response = client.put(
            mary_url + "/reaction",
            headers=headers,
            json={"value": "like"}
        )
        assert response.status_code == 200

    # TC09
    response = client.put(
        nick_url + "/reaction",
        headers=nestor,
        json={"value": "like"}
    )
    assert response.status_code == 200

    response = client.put(
        mary_url + "/reaction",
        headers=nestor,
        json={"value": "dislike"}
    )
    assert response.status_code == 200

    # TC10
    response = client.get(mary_url, headers=olga)
    assert response.json()["like_count"] == 2
    assert response.json()["dislike_count"] == 1

    response = client.get(nick_url, headers=olga)
    assert response.json()["like_count"] == 1

    # TC11
    response = client.put(
        mary_url + "/reaction",
        headers=mary,
        json={"value": "like"}
    )
    assert response.status_code == 403

    # TC12
    for headers in [nick, olga]:
        for number in range(2):
            response = client.post(
                mary_url + "/comments",
                headers=headers,
                json={"body": f"Comment {number + 1}"}
            )
            assert response.status_code == 201

    # TC13
    response = client.get(
        "/posts",
        params={"topic": "Tech"},
        headers=nestor
    )
    assert response.status_code == 200

    for post in response.json():
        if post["id"] == mary_post["id"]:
            assert post["like_count"] == 2
            assert post["dislike_count"] == 1
            assert len(post["comments"]) == 4

    # TC14
    health_post = create_post(
        client, nestor, "Health post", ["Health"], health_expiry
    )

    health_url = f"/posts/{health_post['id']}"

    # TC15
    response = client.get(
        "/posts",
        params={"topic": "Health"},
        headers=mary
    )
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == health_post["id"]

    # TC16: immediately before expiry
    now = health_expiry - timedelta(microseconds=1)

    response = client.post(
        health_url + "/comments",
        headers=mary,
        json={"body": "Health discussion"}
    )
    assert response.status_code == 201

    # Expiry boundary
    now = health_expiry

    response = client.get(health_url, headers=mary)
    assert response.status_code == 200
    assert response.json()["status"] == "Expired"

    # TC17: after expiry
    now = health_expiry + timedelta(seconds=1)

    response = client.put(
        health_url + "/reaction",
        headers=mary,
        json={"value": "like"}
    )
    assert response.status_code == 409

    response = client.post(
        health_url + "/comments",
        headers=mary,
        json={"body": "Late comment"}
    )
    assert response.status_code == 409

    # TC18
    response = client.get(health_url, headers=mary)
    assert response.status_code == 200
    assert response.json()["status"] == "Expired"
    assert len(response.json()["comments"]) == 1
    assert response.json()["comments"][0]["body"] == "Health discussion"

    # TC19
    response = client.get(
        "/posts",
        params={"topic": "Sport", "status": "Expired"},
        headers=mary
    )
    assert response.status_code == 200
    assert response.json() == []

    # TC20
    response = client.get(
        "/topics/Tech/most-active",
        headers=nestor
    )
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == mary_post["id"]
    assert response.json()[0]["status"] == "Live"

def test_reaction_and_comment_edges(client, monkeypatch):
    import rules

    now = datetime(2030, 1, 1, tzinfo=timezone.utc)

    monkeypatch.setattr(rules, "utc_now", lambda: now)

    author = register_and_login(client, "olga@example.com")
    reader = register_and_login(client, "nick@example.com")

    expiry = now + timedelta(hours=1)

    post = create_post(client, author, "Test post", ["Tech"], expiry)

    url = f"/posts/{post['id']}"

    for value, likes, dislikes in [
        ("like", 1, 0),
        ("like", 1, 0),
        ("dislike", 0, 1),
        ("like", 1, 0)
    ]:
        response = client.put(
            url + "/reaction",
            headers=reader,
            json={"value": value}
        )

        assert response.status_code == 200
        assert response.json()["like_count"] == likes
        assert response.json()["dislike_count"] == dislikes

    response = client.put(
        url + "/reaction",
        headers=reader,
        json={"value": "love"}
    )
    assert response.status_code == 422

    response = client.post(
        url + "/comments",
        headers=reader,
        json={"body": "   "}
    )
    assert response.status_code == 422

    response = client.post(
        url + "/comments",
        headers=author,
        json={"body": "Author's own comment"}
    )
    assert response.status_code == 201

    response = client.put(
        "/posts/9999/reaction",
        headers=reader,
        json={"value": "like"}
    )
    assert response.status_code == 404

    response = client.post(
        "/posts/9999/comments",
        headers=reader,
        json={"body": "Comment"}
    )
    assert response.status_code == 404

    now = expiry

    response = client.put(
        url + "/reaction",
        headers=reader,
        json={"value": "like"}
    )
    assert response.status_code == 409

    response = client.get(
        "/posts",
        params={"status": "Expired"},
        headers=reader
    )
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["like_count"] == 1
    assert len(response.json()[0]["comments"]) == 1

def test_ranking_edges(client, monkeypatch):
    import rules

    now = datetime(2030, 1, 1, tzinfo=timezone.utc)

    monkeypatch.setattr(rules, "utc_now", lambda: now)

    author = register_and_login(client, "olga@example.com")
    reader = register_and_login(client, "nick@example.com")

    expiry = now + timedelta(hours=2)

    first = create_post(client, author, "First", ["Tech"], expiry)
    create_post(client, author, "Second", ["Tech"], expiry)

    response = client.get("/topics/Tech/most-active", headers=reader)

    assert response.status_code == 200
    assert response.json()[0]["id"] == first["id"]

    now = now + timedelta(minutes=1)

    newest = create_post(client, author, "Newest", ["Tech"], expiry)

    response = client.get("/topics/Tech/most-active", headers=reader)

    assert response.status_code == 200
    assert response.json()[0]["id"] == newest["id"]

    response = client.put(
        f"/posts/{first['id']}/reaction",
        headers=reader,
        json={"value": "like"}
    )
    assert response.status_code == 200

    for number in range(2):
        response = client.post(
            f"/posts/{newest['id']}/comments",
            headers=reader,
            json={"body": f"Comment {number}"}
        )
        assert response.status_code == 201

    response = client.get("/topics/Tech/most-active", headers=reader)

    assert response.status_code == 200
    assert response.json()[0]["id"] == first["id"]

    response = client.get("/topics/Sport/most-active", headers=reader)

    assert response.status_code == 200
    assert response.json() == []

    response = client.get("/topics/Business/most-active", headers=reader)
    assert response.status_code == 422

    response = client.get(
        "/posts",
        params={"status": "Unknown"},
        headers=reader
    )
    assert response.status_code == 422

def test_all_business_endpoints_are_protected(client):
    post_data = {
        "title": "Example",
        "body": "Example discussion",
        "topics": ["Tech"],
        "expires_at": (
            datetime.now(timezone.utc) + timedelta(days=1)
        ).isoformat()
    }

    requests = [
        ("POST", "/posts", post_data),
        ("GET", "/posts", None),
        ("GET", "/posts/1", None),
        ("PUT", "/posts/1/reaction", {"value": "like"}),
        ("POST", "/posts/1/comments", {"body": "Comment"}),
        ("GET", "/topics/Tech/most-active", None)
    ]

    for method, path, data in requests:
        response = client.request(method, path, json=data)

        assert response.status_code == 401

def test_database_persistence(client_for_db, tmp_path):
    db_path = tmp_path / "persistence.db"

    with client_for_db(db_path) as client:
        author = register_and_login(client, "olga@example.com")
        reader = register_and_login(client, "nick@example.com")

        post = create_post(
            client, author, "Persistent post", ["Tech", "Health"]
        )

        post_id = post["id"]

        response = client.put(
            f"/posts/{post_id}/reaction",
            headers=reader,
            json={"value": "like"}
        )
        assert response.status_code == 200

        response = client.post(
            f"/posts/{post_id}/comments",
            headers=reader,
            json={"body": "Persistent comment"}
        )
        assert response.status_code == 201

    # First application and database engine are now closed.

    with client_for_db(db_path) as client:
        response = client.post("/auth/login", json={
            "email": "nick@example.com",
            "password": "secret123"
        })

        assert response.status_code == 200

        token = response.json()["access_token"]

        response = client.get(
            f"/posts/{post_id}",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200

        post = response.json()

        assert post["id"] == post_id
        assert post["author"] == "olga@example.com"
        assert post["title"] == "Persistent post"
        assert set(post["topics"]) == {"Tech", "Health"}
        assert post["like_count"] == 1
        assert post["dislike_count"] == 0
        assert len(post["comments"]) == 1
        assert post["comments"][0]["body"] == "Persistent comment"