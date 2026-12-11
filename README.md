# CricScore

CricScore is a Python and Tkinter app for creating cricket matches and tracking scores.

## Features

- Create teams with player roles.
- Create matches and assign a scorer.
- Score matches ball by ball.
- View live scores, scorecards, match history, and player statistics.
- Manage user accounts and matches as an administrator.

## Roles

| Role | Main actions | Registration code |
|---|---|---|
| Admin | Manage teams, matches, users, and scoring | `7861` |
| Scorer | Manage teams, create assigned matches, and score matches | `4422` |
| Viewer | View live scores, scorecards, history, and player stats | No code |

## Demo accounts

| Role | Username | Password |
|---|---|---|
| Admin | `admin_demo` | `Admin@123` |
| Scorer | `scorer_demo` | `Scorer@123` |
| Viewer | `viewer_demo` | `Viewer@123` |

## Install and run

Install the required package:

```text
pip install -r requirements.txt
```

Start the app:

```text
python main.py
```

## Folder structure

```text
backend/       Account, player, team, match, and storage classes
frontend/      Tkinter screens, widgets, and theme values
assets/        App logo, backgrounds, and icons
data/          JSON files for users, teams, matches, and role codes
main.py        Starts the application
requirements.txt  Required Python packages
```

## OOP pillars

- **Abstraction:** `User` and `Delivery` are abstract classes.
- **Inheritance:** `Admin`, `Scorer`, and `Viewer` inherit from `User`.
- **Polymorphism:** Each user role overrides `get_menu_items()`; delivery types override `apply()`.
- **Encapsulation:** Classes keep data in private attributes and use `@property` getters where needed.
