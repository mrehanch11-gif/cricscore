# CricScore - Cricket Match Scorer (OOP Lab Project)

Python + Tkinter desktop app jo local cricket match ka ball-by-ball score rakhti hai.

## Flow
Login screen -> (account nahi?) "Register" link -> Register -> Login -> Role ke hisaab se Dashboard

## Roles (role code data/role_codes.json mein fixed hai)
- Admin: teams banana, new match create karna, users dekhna/delete karna, sab kuch dekhna
- Scorer: assigned match ka ball-by-ball scoring
- Viewer: sirf live scorecard aur match history dekhna

## Run
python main.py

## Structure
- frontend/  -> Tkinter screens (har screen ek class)
- backend/   -> OOP logic (users, players, teams, match, file handling)
- assets/    -> backgrounds, icons, logo
- data/      -> JSON files
