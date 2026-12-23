import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregistrationTests(unittest.TestCase):
    def setUp(self):
        self.activities_patch = patch.dict(
            activities,
            {
                "Art Club": {
                    "description": "Art",
                    "schedule": "Tuesday",
                    "max_participants": 10,
                    "participants": [
                        "student+art@example.com",
                        "other@example.com",
                        "student+art@example.com",
                    ],
                }
            },
            clear=True,
        )
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = TestClient(app)

    def test_unregister_removes_all_matching_entries_and_allows_signup_again(self):
        response = self.client.delete(
            "/activities/Art%20Club/signup", params={"email": "student+art@example.com"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.client.get("/activities").json()["Art Club"]["participants"],
            ["other@example.com"],
        )
        signup = self.client.post(
            "/activities/Art%20Club/signup", params={"email": "student+art@example.com"}
        )
        self.assertEqual(signup.status_code, 200)

    def test_unknown_activity_or_participant_returns_not_found(self):
        for path, email in (
            ("/activities/Unknown/signup", "student+art@example.com"),
            ("/activities/Art%20Club/signup", "missing@example.com"),
        ):
            with self.subTest(path=path):
                response = self.client.delete(path, params={"email": email})
                self.assertEqual(response.status_code, 404)
        self.assertEqual(len(activities["Art Club"]["participants"]), 3)


if __name__ == "__main__":
    unittest.main()
