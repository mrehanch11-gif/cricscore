# CricScore – Project Structure aur Flow (Roman Urdu)

Ye file batati hai ke project kis tarah bana hai aur har cheez kaise kaam karti hai.
Project sirf **Python + OOP** par bana hai. Frontend **Tkinter** mein hai, data **JSON files** mein save hota hai.

> Note: Project mein koi team ya player pehle se likha hua (hard-coded) nahi hai.
> Pakistan, India, ali, ahmed, rohit, virat wagaira wahi naam hain jo aap ne khud Manage Teams mein daale hain.
> Ye `data/teams.json` mein save hain. Aap jo bhi team banayenge wahi nazar aayegi.

---

## 1. Folder Structure

```
cricscore/
├── main.py                  -> App yahan se chalti hai (python main.py)
├── requirements.txt         -> Zaroori library: Pillow
├── frontend/                -> Jo user ko nazar aata hai (Tkinter screens)
│   ├── themes.py            -> Saare colours aur fonts (Sir ki requirement)
│   ├── widgets.py           -> Dobara use hone wale buttons, entry boxes, Toast message
│   ├── splash_screen.py     -> Shuru mein background par logo
│   ├── login_screen.py      -> Login
│   ├── register_screen.py   -> Naya account
│   ├── dashboard_screen.py  -> Role ke hisaab se main screen
│   ├── team_screen.py       -> Teams aur players (Manage Teams)
│   ├── match_setup_screen.py-> Naya match banana (Create Match)
│   ├── scoring_screen.py    -> Ball by ball scoring (Score Match)
│   ├── live_score_screen.py -> Chalta hua match dekhna (Live Score)
│   ├── scorecard_screen.py  -> Kisi match ka poora scorecard
│   ├── history_screen.py    -> Purane matches ki list
│   ├── player_stats_screen.py -> Ek player ki progress aur chart
│   └── users_screen.py      -> Users add/delete (sirf Admin)
├── backend/                 -> Asal logic (OOP classes)
│   ├── storage.py           -> JSON file parhna aur save karna
│   ├── user.py              -> User, Admin, Scorer, Viewer
│   ├── auth.py              -> Register, login, password hash, validation
│   ├── player.py            -> Player aur us ke stats
│   ├── team.py              -> Team aur TeamManager
│   ├── delivery.py          -> Ball ki qismein: NormalBall, Wide, NoBall, Wicket
│   └── match.py             -> Innings, Match aur MatchManager
├── assets/                  -> logo, background, icons
└── data/                    -> users.json, teams.json, matches.json, role_codes.json
```

---

## 2. Charon OOP Pillars kahan hain (viva ke liye)

| Pillar | Kahan | Kaise |
|---|---|---|
| Encapsulation | Player, User, Match | Data private (`__runs`) aur sirf `@property` se parha jata hai |
| Inheritance | Admin/Scorer/Viewer ← User, har screen ← tk.Frame | Child class parent ki cheezein le leti hai |
| Polymorphism | `get_menu_items()`, `apply()` | Har role ka alag menu, har ball ka alag asar, method ka naam ek hi |
| Abstraction | `User(ABC)`, `Delivery(ABC)` | Parent sirf batata hai kya karna hai, kaise karna hai child batata hai |

---

## 3. Roles

| Role | Code | Kya kar sakta hai |
|---|---|---|
| Admin | 7861 | Sab kuch: teams, match banana, scoring, users add/delete |
| Scorer | 4422 | Teams/players add, match banana, apne match ki scoring, scorecard, history |
| Viewer | Koi code nahi | Live score, scorecard, history, player stats (sirf dekhna) |

---

## 4. Poora Flow (shuru se aakhir tak)

1. **App khulti hai** -> splash screen par logo -> login screen.
2. **Register** -> naam, username, role, (Admin/Scorer ke liye code), password.
3. **Login** -> role ke hisaab se dashboard.
4. **Manage Teams** -> team ka naam likho, player ka naam likho, player ka role chuno
   (Batsman / Bowler / All-rounder / Wicket-keeper) -> "Add player". Ek team mein 11 tak players.
5. **Create Match** -> Team 1, Team 2 (dropdown mein wahi teams jo Manage Teams mein hain),
   overs, toss winner (naam likhna), toss decision (Bat/Bowl), scorer.
6. **Score Match** -> neeche diya gaya scoring ka tareeqa.
7. **Live Score** -> Viewer chalta hua match dekhta hai, har 3 second baad khud update hota hai.
8. **Scorecard / History / Player Stats** -> match khatam hone ke baad sab yahan nazar aata hai.

---

## 5. Scoring kaise hoti hai (cricket ke asool)

**Step 1 – Match chuno:** dropdown se match, jaise "Pakistan vs India".

**Step 2 – Batting aur bowling:** toss ke hisaab se system khud batata hai:
- Toss jeetne wali team ne **Bat** chuna -> wohi pehle batting karegi.
- Toss jeetne wali team ne **Bowl** chuna -> doosri team pehle batting karegi.

**Step 3 – Openers chuno:**
- Striker aur Non-striker -> **sirf batting team** ke players.
- Bowler -> **sirf bowling team** ka player.
- "Start innings" dabao.

**Step 4 – Har ball par ek button:**

| Button | Kya hota hai |
|---|---|
| 0,1,2,3,4,6 | Itne runs team aur striker ko milte hain, ball gini jaati hai |
| 1 ya 3 run | Striker aur non-striker jagah badal lete hain |
| Wide | Team ko 1 extra run, ball nahi gini jaati |
| No Ball | Team ko 1 extra run, ball nahi gini jaati |
| Wicket (OUT) | Striker out, bowler ko wicket, ball gini jaati hai, phir **naya batsman chuno** |

**Step 5 – Over khatam:** 6 sahi balls ke baad over khatam:
- Striker badal jata hai.
- **Naya bowler chuno** (wohi bowler lagatar 2 over nahi kar sakta).

**Step 6 – Innings khatam:** jab
- sab out ho jayein (players - 1 wickets), ya
- saare overs khatam ho jayein, ya
- doosri innings mein target poora ho jaye.

**Step 7 – Doosri innings:** target = pehli innings ke runs + 1. Teams badal jaati hain, phir Step 3 se dobara.

**Step 8 – Result:** system khud batata hai:
- Chase karne wali team jeeti -> "<Team> won by X wickets"
- Pehle batting wali team jeeti -> "<Team> won by X runs"
- Barabar -> "Match tied"

---

## 6. Data kahan save hota hai

| File | Kya hai |
|---|---|
| users.json | Users (password hash aur salt ke saath, asal password kabhi nahi) |
| teams.json | Teams aur un ke players |
| matches.json | Har match, dono innings, har ball ke baad save |
| role_codes.json | Sirf Admin aur Scorer ke codes |
