# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Teacher sign-in and student registration management

## Getting Started

1. Install the dependencies:

   ```
   pip install fastapi uvicorn
   ```

2. From the repository root, add at least one teacher account and start the app:

   ```
   python src/create_teacher.py teachername
   uvicorn app:app --app-dir src --reload
   ```

3. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## Teacher Accounts

Teacher passwords are never stored as plain text. From the repository root, add
an account with:

```
python src/create_teacher.py teachername
```

The script prompts for the password twice and stores a salted PBKDF2 hash in
`src/teachers.json`; passwords must be at least 12 characters. This local
credential file is excluded from Git. The
checked-in `src/teachers.example.json` shows its expected structure; do not
commit real teacher credentials or password hashes.

The browser uses an HTTP-only, SameSite=Strict session cookie. Sessions are
stored in memory and expire after eight hours; restarting the server logs out
all teachers. For HTTPS deployments, set `COOKIE_SECURE=true`. The in-memory
session store is intended for this single-process demo and must be replaced
with shared persistent sessions before running multiple server workers.

## API Endpoints

| Method | Endpoint                                                          | Description                                                           |
| ------ | ----------------------------------------------------------------- | --------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get activities and current participants; public                      |
| POST   | `/auth/login`                                                     | Sign in as a teacher                                                  |
| GET    | `/auth/me`                                                        | Get the current teacher session                                       |
| POST   | `/auth/logout`                                                    | End the current teacher session                                       |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Sign up a student; requires teacher login                             |
| DELETE | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Unregister a student; requires teacher login                        |

Students can still view activities and participants without signing in.
Only authenticated teachers can add or remove participants. The API also
enforces each activity's configured participant limit.

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

All data is stored in memory, which means data will be reset when the server restarts.
