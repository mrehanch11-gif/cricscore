# match.py
# Innings aur Match class - score, overs, target, result

from datetime import datetime

from .storage import Storage
from .team import Team, TeamManager


# Innings stores the score and active players for one innings.
class Innings:
    # This method creates an empty innings for two teams.
    def __init__(self, batting_team, bowling_team):
        self.__batting_team = batting_team
        self.__bowling_team = bowling_team
        self.__runs = 0
        self.__wickets = 0
        self.__legal_balls = 0
        self.__striker = None
        self.__non_striker = None
        self.__bowler = None
        self.__previous_bowler = None
        self.__this_over = []
        self.__new_batsman_needed = False
        self.__new_bowler_needed = False

    # This property returns the batting team.
    @property
    def batting_team(self):
        return self.__batting_team

    # This property returns the bowling team.
    @property
    def bowling_team(self):
        return self.__bowling_team

    # This property returns the innings runs.
    @property
    def runs(self):
        return self.__runs

    # This property returns the innings wickets.
    @property
    def wickets(self):
        return self.__wickets

    # This property returns the number of legal balls.
    @property
    def legal_balls(self):
        return self.__legal_balls

    # This property formats legal balls as overs and balls.
    @property
    def overs_text(self):
        return str(self.__legal_balls // 6) + "." + str(self.__legal_balls % 6)

    # This property calculates the current run rate.
    @property
    def run_rate(self):
        if self.__legal_balls == 0:
            return 0
        return round(self.__runs * 6 / self.__legal_balls, 2)

    # This property returns the striker.
    @property
    def striker(self):
        return self.__striker

    # This property returns the non-striker.
    @property
    def non_striker(self):
        return self.__non_striker

    # This property returns the current bowler.
    @property
    def bowler(self):
        return self.__bowler

    # This property returns the previous over's bowler.
    @property
    def previous_bowler(self):
        return self.__previous_bowler

    # This property returns the labels in the current over.
    @property
    def this_over(self):
        return self.__this_over

    # This method selects the opening batters and bowler.
    def start(self, striker_name, non_striker_name, bowler_name):
        self.__striker = self.__batting_team.get_player(striker_name)
        self.__non_striker = self.__batting_team.get_player(non_striker_name)
        self.__bowler = self.__bowling_team.get_player(bowler_name)
        if self.__striker is None or self.__non_striker is None or self.__bowler is None:
            raise ValueError("Selected player was not found in the correct team.")
        if self.__striker is self.__non_striker:
            raise ValueError("The batters must be different players.")

    # This method applies one delivery and tracks over completion.
    def add_delivery(self, delivery):
        if self.__new_batsman_needed:
            raise ValueError("Select the next batsman first.")
        if self.__new_bowler_needed:
            raise ValueError("Select a new bowler before the next over.")
        delivery.apply(self)
        self.__this_over.append(delivery.label)
        if self.__legal_balls > 0 and self.__legal_balls % 6 == 0:
            self.swap_strike()
            self.__previous_bowler = self.__bowler
            self.__new_bowler_needed = True
            self.__this_over.clear()

    # This method adds team runs to the innings.
    def add_runs(self, runs):
        self.__runs += runs

    # This method adds one wicket to the innings.
    def add_wicket(self):
        self.__wickets += 1

    # This method adds one legal ball to the innings.
    def add_legal_ball(self):
        self.__legal_balls += 1

    # This method marks that the dismissed batter needs replacement.
    def require_new_batsman(self):
        self.__new_batsman_needed = True

    # This method swaps the two batters.
    def swap_strike(self):
        self.__striker, self.__non_striker = self.__non_striker, self.__striker

    # This method reports whether a new batter is required.
    def needs_new_batsman(self):
        return self.__new_batsman_needed

    # This method replaces the dismissed batter with a team player.
    def set_new_batsman(self, name):
        player = self.__batting_team.get_player(name)
        if player is None or player is self.__striker or player is self.__non_striker:
            return False
        if self.__striker.is_out:
            self.__striker = player
        elif self.__non_striker.is_out:
            self.__non_striker = player
        else:
            return False
        self.__new_batsman_needed = False
        return True

    # This method replaces either active batter with an unused player.
    def replace_batsman(self, old_name, new_name):
        old_player = self.__batting_team.get_player(old_name)
        new_player = self.__batting_team.get_player(new_name)
        if old_player is None or new_player is None or old_player is new_player:
            raise ValueError("Choose an active batter and a different player.")
        if new_player is self.__striker or new_player is self.__non_striker or new_player.is_out:
            raise ValueError("Choose a player who has not batted and is not out.")
        if new_player.runs != 0 or new_player.balls != 0:
            raise ValueError("Choose a player who has not batted and is not out.")
        if old_player is self.__striker:
            self.__striker = new_player
        elif old_player is self.__non_striker:
            self.__non_striker = new_player
        else:
            raise ValueError("The selected batter is not currently batting.")
        self.__new_batsman_needed = False

    # This method reports whether a new bowler is required.
    def needs_new_bowler(self):
        return self.__new_bowler_needed

    # This method selects the next bowler, excluding the previous bowler.
    def set_new_bowler(self, name):
        player = self.__bowling_team.get_player(name)
        if player is None or player is self.__previous_bowler:
            return False
        self.__bowler = player
        self.__new_bowler_needed = False
        return True

    # This method converts the innings into saved data.
    def to_dict(self):
        striker_name = ""
        non_striker_name = ""
        bowler_name = ""
        previous_bowler_name = ""
        if self.__striker is not None:
            striker_name = self.__striker.name
        if self.__non_striker is not None:
            non_striker_name = self.__non_striker.name
        if self.__bowler is not None:
            bowler_name = self.__bowler.name
        if self.__previous_bowler is not None:
            previous_bowler_name = self.__previous_bowler.name
        return {
            "batting_team": self.__batting_team.name,
            "bowling_team": self.__bowling_team.name,
            "runs": self.__runs,
            "wickets": self.__wickets,
            "legal_balls": self.__legal_balls,
            "striker": striker_name,
            "non_striker": non_striker_name,
            "bowler": bowler_name,
            "previous_bowler": previous_bowler_name,
            "this_over": list(self.__this_over),
            "new_batsman_needed": self.__new_batsman_needed,
            "new_bowler_needed": self.__new_bowler_needed,
        }

    # This static method restores an innings using its match teams.
    @staticmethod
    def from_dict(data, teams):
        batting_team = teams.get(data.get("batting_team"))
        bowling_team = teams.get(data.get("bowling_team"))
        innings = Innings(batting_team, bowling_team)
        innings.__runs = data.get("runs", 0)
        innings.__wickets = data.get("wickets", 0)
        innings.__legal_balls = data.get("legal_balls", 0)
        innings.__striker = batting_team.get_player(data.get("striker", ""))
        innings.__non_striker = batting_team.get_player(data.get("non_striker", ""))
        innings.__bowler = bowling_team.get_player(data.get("bowler", ""))
        innings.__previous_bowler = bowling_team.get_player(data.get("previous_bowler", ""))
        innings.__this_over = data.get("this_over", [])
        innings.__new_batsman_needed = data.get("new_batsman_needed", False)
        innings.__new_bowler_needed = data.get("new_bowler_needed", False)
        return innings


# Match stores both teams, toss details, innings, and the result.
class Match:
    # This method creates a new upcoming match.
    def __init__(self, match_id, team1, team2, overs, toss_winner, toss_decision, scorer_username):
        self.__match_id = match_id
        self.__team1 = team1
        self.__team2 = team2
        self.__overs = overs
        self.__toss_winner = toss_winner
        self.__toss_decision = toss_decision
        self.__scorer_username = scorer_username
        self.__date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.__status = "upcoming"
        self.__innings_list = []
        self.__current_innings = None
        self.__target = None
        self.__result = ""

    # This property returns the match ID.
    @property
    def match_id(self):
        return self.__match_id

    # This property returns the first team.
    @property
    def team1(self):
        return self.__team1

    # This property returns the second team.
    @property
    def team2(self):
        return self.__team2

    # This property returns the overs limit.
    @property
    def overs(self):
        return self.__overs

    # This property returns the toss winner.
    @property
    def toss_winner(self):
        return self.__toss_winner

    # This property returns the toss decision.
    @property
    def toss_decision(self):
        return self.__toss_decision

    # This property returns the scorer username.
    @property
    def scorer_username(self):
        return self.__scorer_username

    # This method assigns a scorer to the match.
    def set_scorer(self, username):
        self.__scorer_username = username

    # This property returns the match date.
    @property
    def date(self):
        return self.__date

    # This property returns the match status.
    @property
    def status(self):
        return self.__status

    # This property returns all match innings.
    @property
    def innings_list(self):
        return self.__innings_list

    # This property returns the active innings.
    @property
    def current_innings(self):
        return self.__current_innings

    # This property returns the second-innings target.
    @property
    def target(self):
        return self.__target

    # This property returns the match result.
    @property
    def result(self):
        return self.__result

    # This method returns the first batting and bowling teams from the toss.
    def get_first_batting_teams(self):
        toss_team = self.__team1
        other_team = self.__team2
        if self.__toss_winner.lower() == self.__team2.name.lower():
            toss_team = self.__team2
            other_team = self.__team1
        if self.__toss_decision.lower() == "bat":
            return toss_team, other_team
        return other_team, toss_team

    # This method reloads saved teams before the match begins.
    def reload_teams(self, team1, team2):
        if self.__innings_list:
            raise ValueError("Teams can only be reloaded before the match starts.")
        team_manager = TeamManager()
        match_manager = MatchManager(team_manager=team_manager)
        saved_team1 = team_manager.get(team1)
        saved_team2 = team_manager.get(team2)
        if saved_team1 is None or saved_team2 is None:
            raise ValueError("Both teams must still exist.")
        self.__team1 = match_manager.fresh_team(saved_team1)
        self.__team2 = match_manager.fresh_team(saved_team2)

    # This method starts the innings selected by the toss.
    def start_innings(self, striker, non_striker, bowler):
        if self.__status == "completed" or self.__current_innings is not None:
            raise ValueError("This match cannot start another first innings.")
        batting_team, bowling_team = self.get_first_batting_teams()
        innings = Innings(batting_team, bowling_team)
        innings.start(striker, non_striker, bowler)
        self.__current_innings = innings
        self.__innings_list.append(innings)
        self.__status = "live"

    # This method applies a delivery and updates match completion.
    def add_delivery(self, delivery):
        if self.__current_innings is None:
            raise ValueError("Start an innings before scoring.")
        self.__current_innings.add_delivery(delivery)
        self.is_finished()

    # This method reports whether the striker needs replacing.
    def needs_new_batsman(self):
        if self.__current_innings is None:
            return False
        return self.__current_innings.needs_new_batsman()

    # This method replaces the dismissed striker.
    def set_new_batsman(self, name):
        return self.__current_innings.set_new_batsman(name)

    # This method replaces one of the active batters with an unused player.
    def replace_batsman(self, old_name, new_name):
        if self.__current_innings is None:
            raise ValueError("Start an innings before changing batters.")
        self.__current_innings.replace_batsman(old_name, new_name)

    # This method reports whether a new bowler is required.
    def needs_new_bowler(self):
        if self.__current_innings is None:
            return False
        return self.__current_innings.needs_new_bowler()

    # This method selects a bowler for the next over.
    def set_new_bowler(self, name):
        return self.__current_innings.set_new_bowler(name)

    # This method checks if the current innings has ended.
    def innings_finished(self):
        innings = self.__current_innings
        if innings is None:
            return False
        last_wicket = max(0, len(innings.batting_team.players) - 1)
        if innings.wickets >= last_wicket:
            return True
        if innings.legal_balls >= self.__overs * 6:
            return True
        if len(self.__innings_list) == 2 and self.__target is not None and innings.runs >= self.__target:
            return True
        return False

    # This method creates the chase innings and sets its target.
    def start_second_innings(self, striker, non_striker, bowler):
        if len(self.__innings_list) != 1:
            raise ValueError("The first innings must finish before the chase.")
        first_innings = self.__innings_list[0]
        self.__target = first_innings.runs + 1
        first_batting_team, first_bowling_team = self.get_first_batting_teams()
        batting_team = first_bowling_team
        bowling_team = first_batting_team
        innings = Innings(batting_team, bowling_team)
        innings.start(striker, non_striker, bowler)
        self.__current_innings = innings
        self.__innings_list.append(innings)
        self.__status = "live"

    # This method sets the final result when the match is over.
    def is_finished(self):
        if self.__status == "completed":
            return True
        if len(self.__innings_list) < 2 or not self.innings_finished():
            return False
        first_innings = self.__innings_list[0]
        second_innings = self.__innings_list[1]
        if second_innings.runs >= self.__target:
            remaining = len(second_innings.batting_team.players) - 1 - second_innings.wickets
            self.__result = second_innings.batting_team.name + " won by " + str(max(0, remaining)) + " wickets"
        elif second_innings.runs == first_innings.runs:
            self.__result = "Match tied"
        else:
            run_margin = first_innings.runs - second_innings.runs
            self.__result = first_innings.batting_team.name + " won by " + str(run_margin) + " runs"
        self.__status = "completed"
        return True

    # This method converts the match and innings to saved data.
    def to_dict(self):
        innings_records = []
        for innings in self.__innings_list:
            innings_records.append(innings.to_dict())
        current_index = -1
        if self.__current_innings is not None:
            current_index = self.__innings_list.index(self.__current_innings)
        return {
            "match_id": self.__match_id,
            "team1": self.__team1.to_dict(),
            "team2": self.__team2.to_dict(),
            "overs": self.__overs,
            "toss_winner": self.__toss_winner,
            "toss_decision": self.__toss_decision,
            "scorer_username": self.__scorer_username,
            "date": self.__date,
            "status": self.__status,
            "innings_list": innings_records,
            "current_innings_index": current_index,
            "target": self.__target,
            "result": self.__result,
        }

    # This static method restores a match and its innings from saved data.
    @staticmethod
    def from_dict(data):
        team1 = Team.from_dict(data.get("team1", {}))
        team2 = Team.from_dict(data.get("team2", {}))
        match = Match(
            data.get("match_id", ""),
            team1,
            team2,
            data.get("overs", 1),
            data.get("toss_winner", ""),
            data.get("toss_decision", "Bat"),
            data.get("scorer_username", ""),
        )
        match.__date = data.get("date", match.__date)
        match.__status = data.get("status", "upcoming")
        match.__target = data.get("target")
        match.__result = data.get("result", "")
        teams = {team1.name: team1, team2.name: team2}
        for innings_data in data.get("innings_list", []):
            match.__innings_list.append(Innings.from_dict(innings_data, teams))
        current_index = data.get("current_innings_index", -1)
        if 0 <= current_index < len(match.__innings_list):
            match.__current_innings = match.__innings_list[current_index]
        return match


# MatchManager creates and stores matches in JSON.
class MatchManager:
    # This method creates match and team storage managers.
    def __init__(self, storage=None, team_manager=None):
        if storage is None:
            self.__storage = Storage()
        else:
            self.__storage = storage
        if team_manager is None:
            self.__team_manager = TeamManager()
        else:
            self.__team_manager = team_manager

    # This method creates a match from saved teams and stores it.
    def create_match(self, team1_name, team2_name, overs, toss_winner, toss_decision, scorer_username):
        if team1_name.lower() == team2_name.lower():
            raise ValueError("Choose two different teams.")
        original_team1 = self.__team_manager.get(team1_name)
        original_team2 = self.__team_manager.get(team2_name)
        if original_team1 is None or original_team2 is None:
            raise ValueError("Both teams must exist.")
        team1 = self.fresh_team(original_team1)
        team2 = self.fresh_team(original_team2)
        match_id = self.next_match_id()
        match = Match(match_id, team1, team2, int(overs), toss_winner, toss_decision, scorer_username)
        self.save(match)
        return match

    # This method creates a copy of a team with clean match statistics.
    def fresh_team(self, original_team):
        team = Team(original_team.name)
        for player in original_team.players:
            team.add_player(player.name, player.role)
        return team

    # This method chooses the next sequential match ID.
    def next_match_id(self):
        largest = 0
        for match in self.load_all():
            try:
                number = int(match.match_id[1:])
            except (ValueError, TypeError):
                number = 0
            if number > largest:
                largest = number
        return "M" + str(largest + 1).zfill(3)

    # This method loads all saved matches.
    def load_all(self):
        records = self.__storage.load("matches.json")
        matches = []
        if not isinstance(records, list):
            return matches
        for record in records:
            if isinstance(record, dict):
                matches.append(Match.from_dict(record))
        return matches

    # This method finds a saved match by ID.
    def get(self, match_id):
        for match in self.load_all():
            if str(match.match_id) == str(match_id):
                return match
        return None

    # This method adds or updates one saved match.
    def save(self, match):
        matches = self.load_all()
        found = False
        for index in range(len(matches)):
            if matches[index].match_id == match.match_id:
                matches[index] = match
                found = True
                break
        if not found:
            matches.append(match)
        records = []
        for saved_match in matches:
            records.append(saved_match.to_dict())
        self.__storage.save("matches.json", records)

    # This method deletes a match by its ID.
    def delete(self, match_id):
        matches = self.load_all()
        kept_matches = []
        deleted = False
        for match in matches:
            if str(match.match_id) == str(match_id):
                deleted = True
            else:
                kept_matches.append(match)
        if deleted:
            records = []
            for match in kept_matches:
                records.append(match.to_dict())
            self.__storage.save("matches.json", records)
        return deleted

    # This method returns a player's figures from each match played.
    def get_player_history(self, player_name):
        history = []
        search_name = str(player_name).lower()
        for match in self.load_all():
            runs = 0
            balls = 0
            wickets = 0
            played = False
            for innings in match.innings_list:
                for player in innings.batting_team.players:
                    if player.name.lower() == search_name:
                        played = True
                        runs += player.runs
                        balls += player.balls
                for player in innings.bowling_team.players:
                    if player.name.lower() == search_name:
                        played = True
                        wickets += player.wickets
            if played:
                title = match.team1.name + " vs " + match.team2.name
                history.append({"date": match.date, "match_title": title, "runs": runs, "balls": balls, "wickets": wickets})
        return history
