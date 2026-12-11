# player.py
# Player class (encapsulation: private runs, balls, wickets)


# Player stores batting and bowling statistics for one person.
class Player:
    # This method creates a player with zero statistics.
    def __init__(self, name, role="Batsman"):
        self.__name = name
        self.__role = role
        self.__runs = 0
        self.__balls = 0
        self.__fours = 0
        self.__sixes = 0
        self.__is_out = False
        self.__balls_bowled = 0
        self.__runs_conceded = 0
        self.__wickets = 0

    # This property returns the player's name.
    @property
    def name(self):
        return self.__name

    # This property returns the player's team role.
    @property
    def role(self):
        return self.__role

    # This property returns the player's batting runs.
    @property
    def runs(self):
        return self.__runs

    # This property returns the player's balls faced.
    @property
    def balls(self):
        return self.__balls

    # This property returns the player's fours.
    @property
    def fours(self):
        return self.__fours

    # This property returns the player's sixes.
    @property
    def sixes(self):
        return self.__sixes

    # This property reports whether the player is out.
    @property
    def is_out(self):
        return self.__is_out

    # This property returns the player's legal balls bowled.
    @property
    def balls_bowled(self):
        return self.__balls_bowled

    # This property returns the player's runs conceded.
    @property
    def runs_conceded(self):
        return self.__runs_conceded

    # This property returns the player's wickets.
    @property
    def wickets(self):
        return self.__wickets

    # This property calculates the batting strike rate.
    @property
    def strike_rate(self):
        if self.__balls == 0:
            return 0
        return round(self.__runs * 100 / self.__balls, 2)

    # This property formats the player's bowling overs.
    @property
    def overs_text(self):
        return str(self.__balls_bowled // 6) + "." + str(self.__balls_bowled % 6)

    # This property calculates the bowling economy rate.
    @property
    def economy(self):
        if self.__balls_bowled == 0:
            return 0
        return round(self.__runs_conceded * 6 / self.__balls_bowled, 2)

    # This method adds batting runs and boundary counts.
    def add_batting_runs(self, runs):
        self.__runs += runs
        if runs == 4:
            self.__fours += 1
        elif runs == 6:
            self.__sixes += 1

    # This method records one ball faced.
    def add_ball_faced(self):
        self.__balls += 1

    # This method marks the batter out.
    def mark_out(self):
        self.__is_out = True

    # This method updates bowling figures for a delivery.
    def add_bowling(self, runs, legal_ball, wicket):
        self.__runs_conceded += runs
        if legal_ball:
            self.__balls_bowled += 1
        if wicket:
            self.__wickets += 1

    # This method converts the player to a JSON-ready dictionary.
    def to_dict(self):
        return {
            "name": self.__name,
            "role": self.__role,
            "runs": self.__runs,
            "balls": self.__balls,
            "fours": self.__fours,
            "sixes": self.__sixes,
            "is_out": self.__is_out,
            "balls_bowled": self.__balls_bowled,
            "runs_conceded": self.__runs_conceded,
            "wickets": self.__wickets,
        }

    # This static method restores a player from saved data.
    @staticmethod
    def from_dict(data):
        player = Player(data.get("name", ""), data.get("role", "Batsman"))
        player.__runs = data.get("runs", 0)
        player.__balls = data.get("balls", 0)
        player.__fours = data.get("fours", 0)
        player.__sixes = data.get("sixes", 0)
        player.__is_out = data.get("is_out", False)
        player.__balls_bowled = data.get("balls_bowled", 0)
        player.__runs_conceded = data.get("runs_conceded", 0)
        player.__wickets = data.get("wickets", 0)
        return player
