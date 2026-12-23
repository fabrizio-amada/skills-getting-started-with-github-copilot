import pytest


def test_unregister_removes_all_matching_entries(api):
    # Arrange
    client, activities = api
    email = "student+art@example.com"
    activities["Art Club"]["participants"] = [
        email,
        "other@example.com",
        email,
    ]
    expected_participants = ["other@example.com"]

    # Act
    response = client.delete(
        "/activities/Art%20Club/signup", params={"email": email}
    )
    participants = client.get("/activities").json()["Art Club"]["participants"]

    # Assert
    assert response.status_code == 200
    assert participants == expected_participants


def test_unregister_allows_signup_again(api):
    # Arrange
    client, activities = api
    email = "student+art@example.com"
    activities["Art Club"]["participants"] = [
        email,
        "other@example.com",
        email,
    ]
    expected_participants = ["other@example.com", email]

    # Act
    unregister_response = client.delete(
        "/activities/Art%20Club/signup", params={"email": email}
    )
    signup_response = client.post(
        "/activities/Art%20Club/signup", params={"email": email}
    )
    participants = client.get("/activities").json()["Art Club"]["participants"]

    # Assert
    assert unregister_response.status_code == 200
    assert signup_response.status_code == 200
    assert participants == expected_participants


@pytest.mark.parametrize(
    ("path", "email"),
    [
        ("/activities/Unknown/signup", "student+art@example.com"),
        ("/activities/Art%20Club/signup", "missing@example.com"),
    ],
)
def test_unknown_activity_or_participant_returns_not_found(api, path, email):
    # Arrange
    client, activities = api
    activities["Art Club"]["participants"] = [
        "student+art@example.com",
        "other@example.com",
        "student+art@example.com",
    ]
    expected_participants = [
        "student+art@example.com",
        "other@example.com",
        "student+art@example.com",
    ]

    # Act
    response = client.delete(path, params={"email": email})

    # Assert
    assert response.status_code == 404
    assert activities["Art Club"]["participants"] == expected_participants
