import argparse
import json
import os
from getpass import getpass
from pathlib import Path

from auth import hash_password


TEACHERS_FILE = Path(__file__).with_name("teachers.json")


def main() -> None:
    parser = argparse.ArgumentParser(description="Add a teacher login account.")
    parser.add_argument("username", help="Teacher username")
    args = parser.parse_args()

    username = args.username.strip()
    if not username:
        parser.error("username cannot be empty")

    password = getpass("Password: ")
    if not password:
        parser.error("password cannot be empty")
    if len(password) < 12:
        parser.error("password must be at least 12 characters")
    if password != getpass("Confirm password: "):
        parser.error("passwords do not match")

    if TEACHERS_FILE.exists():
        try:
            data = json.loads(TEACHERS_FILE.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            parser.error(f"could not read {TEACHERS_FILE}: {error}")
    else:
        data = {"teachers": []}

    if not isinstance(data, dict) or not isinstance(data.get("teachers"), list):
        parser.error(f"{TEACHERS_FILE} must contain a teachers list")
    if any(
        isinstance(teacher, dict) and teacher.get("username") == username
        for teacher in data["teachers"]
    ):
        parser.error(f"teacher {username!r} already exists")

    data["teachers"].append({"username": username, **hash_password(password)})
    TEACHERS_FILE.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    os.chmod(TEACHERS_FILE, 0o600)
    print(f"Added teacher account {username!r} to {TEACHERS_FILE}.")


if __name__ == "__main__":
    main()
