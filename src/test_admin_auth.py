import unittest
from unittest.mock import patch

from fastapi import HTTPException

import app
from auth import hash_password, verify_password


class PasswordVerificationTests(unittest.TestCase):
    def test_password_hash_verifies_only_the_original_password(self):
        account = {"username": "teacher", **hash_password("correct horse battery")}

        self.assertTrue(verify_password("correct horse battery", account))
        self.assertFalse(verify_password("wrong password", account))

    def test_malformed_password_hash_is_rejected(self):
        self.assertFalse(verify_password("password", {"salt": "invalid"}))


class TeacherSessionTests(unittest.TestCase):
    def test_missing_and_expired_sessions_are_rejected(self):
        with self.assertRaises(HTTPException) as missing:
            app.require_teacher(None)
        self.assertEqual(missing.exception.status_code, 401)

        token = "expired-test-session"
        app.teacher_sessions[token] = ("teacher", 99)
        with patch("app.time.time", return_value=100):
            with self.assertRaises(HTTPException) as expired:
                app.require_teacher(token)
        self.assertEqual(expired.exception.status_code, 401)
        self.assertNotIn(token, app.teacher_sessions)

    def test_signup_and_unregister_routes_require_teacher_dependency(self):
        protected_paths = {
            "/activities/{activity_name}/signup",
            "/activities/{activity_name}/unregister",
        }
        protected_routes = {
            route.path: route
            for route in app.app.routes
            if getattr(route, "path", None) in protected_paths
        }

        self.assertEqual(set(protected_routes), protected_paths)
        for route in protected_routes.values():
            self.assertIn(
                app.require_teacher,
                [dependency.call for dependency in route.dependant.dependencies],
            )

    def test_signup_rejects_a_full_activity(self):
        activity = app.activities["Chess Club"]
        original_participants = activity["participants"][:]
        activity["participants"][:] = [
            f"student{index}@mergington.edu"
            for index in range(activity["max_participants"])
        ]
        try:
            with self.assertRaises(HTTPException) as error:
                app.signup_for_activity(
                    "Chess Club", "additional@mergington.edu", "teacher"
                )
            self.assertEqual(error.exception.status_code, 400)
            self.assertEqual(len(activity["participants"]), activity["max_participants"])
        finally:
            activity["participants"][:] = original_participants


if __name__ == "__main__":
    unittest.main()
