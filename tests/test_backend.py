"""Test authentication, teams, matches, and JSON storage."""

import hashlib
import os
import shutil
import tempfile
import unittest

from backend.auth import AuthManager
from backend.delivery import NormalBall, NoBall, Wicket, Wide
from backend.match import MatchManager
from backend.storage import Storage
from backend.team import Team, TeamManager
from backend.user import Viewer


# BackendTests runs each test against a temporary copy of the data files.
class BackendTests(unittest.TestCase):
    # This method copies project data and creates isolated managers.
    def setUp(self):
        project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        source_data = os.path.join(project_folder, "data")
        self.__temporary = tempfile.TemporaryDirectory()
        self.__backup_data = os.path.join(self.__temporary.name, "original_data")
        self.__test_data = os.path.join(self.__temporary.name, "data")
        shutil.copytree(source_data, self.__backup_data)
        shutil.copytree(self.__backup_data, self.__test_data)
        self.storage = Storage(self.__test_data)
        self.storage.save("users.json", [])
        self.storage.save("teams.json", [])
        self.storage.save("matches.json", [])
        self.auth = AuthManager(self.storage)
        self.team_manager = TeamManager(self.storage)
        self.match_manager = MatchManager(self.storage, self.team_manager)

    # This method restores the copied files and removes temporary data.
    def tearDown(self):
        shutil.rmtree(self.__test_data)
        shutil.copytree(self.__backup_data, self.__test_data)
        self.__temporary.cleanup()

    # This test checks username and password validation.
    def test_username_and_password_validation(self):
        self.assertEqual(self.auth.validate_username("user_1"), (True, ""))
        self.assertFalse(self.auth.validate_username("12345")[0])
        self.assertEqual(self.auth.validate_password("Pass1234"), (True, ""))
        self.assertFalse(self.auth.validate_password("password")[0])

    # This test rejects an incorrect Admin role code.
    def test_wrong_role_code(self):
        success, message = self.auth.register(
            "Admin Demo", "admin_demo", "Admin", "wrong", "Admin@123", "Admin@123"
        )
        self.assertFalse(success)
        self.assertEqual(message, "Invalid role code.")

    # This test registers a Viewer without a role code and logs in.
    def test_viewer_registers_without_code_and_password_is_hashed(self):
        success, message = self.auth.register(
            "Viewer Demo", "viewer_demo", "Viewer", "", "Viewer@123", "Viewer@123"
        )
        self.assertTrue(success, message)
        user = self.auth.login("viewer_demo", "Viewer@123")
        self.assertIsInstance(user, Viewer)
        record = self.storage.load("users.json")[0]
        self.assertNotEqual(record["password_hash"], "Viewer@123")
        self.assertEqual(record["hash_type"], "pbkdf2_sha256")

    # This test confirms accounts with the earlier SHA-256 format still work.
    def test_legacy_sha256_password_login(self):
        salt = "old_salt"
        password_hash = hashlib.sha256((salt + "OldPass123").encode("utf-8")).hexdigest()
        self.storage.save("users.json", [{
            "full_name": "Old User",
            "username": "old_user",
            "password_hash": password_hash,
            "salt": salt,
            "role": "Viewer",
        }])
        self.assertIsInstance(self.auth.login("old_user", "OldPass123"), Viewer)

    # This test enforces the maximum of eleven players per team.
    def test_team_maximum_eleven_players(self):
        team = Team("Pakistan")
        names = [
            "Player One", "Player Two", "Player Three", "Player Four",
            "Player Five", "Player Six", "Player Seven", "Player Eight",
            "Player Nine", "Player Ten", "Player Eleven",
        ]
        for name in names:
            success, message = team.add_player(name, "Batsman")
            self.assertTrue(success, message)
        success, message = team.add_player("Player Twelve", "Batsman")
        self.assertFalse(success)
        self.assertIn("11", message)

    # This test scores, saves, and reloads a complete one-over match.
    def test_full_one_over_match_and_save_load(self):
        pakistan = Team("Pakistan")
        pakistan.add_player("Batter One", "Batsman")
        pakistan.add_player("Batter Two", "Batsman")
        pakistan.add_player("Batter Three", "Batsman")
        india = Team("India")
        india.add_player("India One", "Batsman")
        india.add_player("India Two", "Batsman")
        india.add_player("India Three", "Batsman")
        self.team_manager.save(pakistan)
        self.team_manager.save(india)

        match = self.match_manager.create_match("Pakistan", "India", 1, "Pakistan", "Bat", "scorer")
        match.start_innings("Batter One", "Batter Two", "India One")
        match.add_delivery(NormalBall(4))
        match.add_delivery(Wide())
        match.add_delivery(NoBall())
        match.add_delivery(Wicket())
        self.assertTrue(match.set_new_batsman("Batter Three"))
        match.add_delivery(NormalBall(1))
        match.add_delivery(NormalBall(0))
        match.add_delivery(NormalBall(0))
        match.add_delivery(NormalBall(0))
        self.assertTrue(match.innings_finished())
        self.assertEqual(match.innings_list[0].runs, 7)

        match.start_second_innings("India One", "India Two", "Batter One")
        for number in range(6):
            match.add_delivery(NormalBall(0))
        self.assertEqual(match.result, "Pakistan won by 7 runs")
        self.match_manager.save(match)

        loaded = self.match_manager.get(match.match_id)
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded.status, "completed")
        self.assertEqual(loaded.result, "Pakistan won by 7 runs")

    # This test preserves a broken JSON file before returning an empty list.
    def test_broken_json_is_backed_up(self):
        path = os.path.join(self.__test_data, "users.json")
        with open(path, "w", encoding="utf-8") as data_file:
            data_file.write("{broken json")
        self.assertEqual(self.storage.load("users.json"), [])
        backup_path = os.path.join(self.__test_data, "users.broken.json")
        self.assertTrue(os.path.exists(backup_path))


if __name__ == "__main__":
    unittest.main()
