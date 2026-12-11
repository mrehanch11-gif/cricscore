# team.py
# Team class - players ki list, team ka naam

from .player import Player
from .storage import Storage


# Team stores a name and its player roster.
class Team:
    # This method creates a team with an empty roster.
    def __init__(self, name):
        self.__name = name
        self.__players = []

    # This property returns the team name.
    @property
    def name(self):
        return self.__name

    # This property returns the team's player list.
    @property
    def players(self):
        return self.__players

    # This method validates a name and adds a new player.
    def add_player(self, name, role="Batsman"):
        if not isinstance(name, str) or not name.strip():
            return False, "Enter a player name."
        for character in name:
            if not character.isalpha() and character != " ":
                return False, "Player names can contain only letters and spaces."
        for player in self.__players:
            if player.name.lower() == name.strip().lower():
                return False, "That player already exists."
        if len(self.__players) >= 11:
            return False, "A team cannot have more than 11 players."
        self.__players.append(Player(name.strip(), role))
        return True, ""

    # This method removes a player by name.
    def remove_player(self, name):
        player = self.get_player(name)
        if player is None:
            return False
        self.__players.remove(player)
        return True

    # This method finds a player by name.
    def get_player(self, name):
        for player in self.__players:
            if player.name.lower() == str(name).lower():
                return player
        return None

    # This method converts the team and players to saved data.
    def to_dict(self):
        player_data = []
        for player in self.__players:
            player_data.append(player.to_dict())
        return {"name": self.__name, "players": player_data}

    # This static method restores a team and its players.
    @staticmethod
    def from_dict(data):
        team = Team(data.get("name", ""))
        for player_data in data.get("players", []):
            team.__players.append(Player.from_dict(player_data))
        return team


# TeamManager loads and saves teams through Storage.
class TeamManager:
    # This method creates a manager with JSON storage.
    def __init__(self, storage=None):
        if storage is None:
            self.__storage = Storage()
        else:
            self.__storage = storage

    # This method returns all saved teams.
    def load_all(self):
        records = self.__storage.load("teams.json")
        teams = []
        if not isinstance(records, list):
            return teams
        for record in records:
            if isinstance(record, dict):
                teams.append(Team.from_dict(record))
        return teams

    # This method finds a team by name.
    def get(self, name):
        for team in self.load_all():
            if team.name.lower() == str(name).lower():
                return team
        return None

    # This method adds or updates a team in the JSON file.
    def save(self, team):
        teams = self.load_all()
        found = False
        for index in range(len(teams)):
            if teams[index].name.lower() == team.name.lower():
                teams[index] = team
                found = True
                break
        if not found:
            teams.append(team)
        records = []
        for saved_team in teams:
            records.append(saved_team.to_dict())
        self.__storage.save("teams.json", records)

    # This method deletes a team by name.
    def delete(self, name):
        teams = self.load_all()
        kept_teams = []
        deleted = False
        for team in teams:
            if team.name.lower() == str(name).lower():
                deleted = True
            else:
                kept_teams.append(team)
        if deleted:
            records = []
            for team in kept_teams:
                records.append(team.to_dict())
            self.__storage.save("teams.json", records)
        return deleted
