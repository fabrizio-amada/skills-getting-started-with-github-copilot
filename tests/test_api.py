def test_root_redirects_to_static_index(api):
    # Arrange
    client, _ = api
    follow_redirects = False

    # Act
    response = client.get("/", follow_redirects=follow_redirects)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_current_activity_data(api):
    # Arrange
    client, _ = api
    expected_activities = {
        "Art Club": {
            "description": "Explore drawing and painting",
            "schedule": "Tuesdays",
            "max_participants": 10,
            "participants": ["existing@example.com"],
        }
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected_activities


def test_signup_adds_student_to_activity(api):
    # Arrange
    client, _ = api
    email = "student@example.com"
    expected_message = {"message": f"Signed up {email} for Art Club"}
    expected_participants = ["existing@example.com", email]

    # Act
    response = client.post(
        "/activities/Art%20Club/signup",
        params={"email": email},
    )
    participants = client.get("/activities").json()["Art Club"]["participants"]

    # Assert
    assert response.status_code == 200
    assert response.json() == expected_message
    assert participants == expected_participants


def test_signup_for_unknown_activity_returns_not_found(api):
    # Arrange
    client, _ = api
    email = "student@example.com"

    # Act
    response = client.post(
        "/activities/Unknown/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_duplicate_signup_returns_bad_request_without_changing_participants(api):
    # Arrange
    client, activities = api
    email = "existing@example.com"
    expected_participants = ["existing@example.com"]

    # Act
    response = client.post(
        "/activities/Art%20Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Student already signed up for this activity"
    )
    assert activities["Art Club"]["participants"] == expected_participants
