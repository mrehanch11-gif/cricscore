# delivery.py
# Delivery (abstract) -> NormalBall, Wide, NoBall, Wicket (abstraction + polymorphism: apply())

from abc import ABC, abstractmethod


# Delivery defines how one type of ball changes an innings.
class Delivery(ABC):
    # This abstract method applies a delivery to an innings.
    @abstractmethod
    def apply(self, innings):
        raise NotImplementedError

    # This abstract property returns the short ball label.
    @property
    @abstractmethod
    def label(self):
        raise NotImplementedError


# NormalBall records a legal delivery with batter runs.
class NormalBall(Delivery):
    # This method stores the batter's runs for the ball.
    def __init__(self, runs):
        self.__runs = runs

    # This property returns the batter's runs.
    @property
    def runs(self):
        return self.__runs

    # This property returns the number of runs as a label.
    @property
    def label(self):
        return str(self.__runs)

    # This method updates runs, batter figures, and strike rotation.
    def apply(self, innings):
        innings.add_runs(self.__runs)
        innings.striker.add_batting_runs(self.__runs)
        innings.striker.add_ball_faced()
        innings.add_legal_ball()
        innings.bowler.add_bowling(self.__runs, True, False)
        if self.__runs % 2 == 1:
            innings.swap_strike()


# Wide records an extra run without a legal ball.
class Wide(Delivery):
    # This property returns the wide label.
    @property
    def label(self):
        return "Wd"

    # This method adds one team and bowler run.
    def apply(self, innings):
        innings.add_runs(1)
        innings.bowler.add_bowling(1, False, False)


# NoBall records an extra run without a legal ball.
class NoBall(Delivery):
    # This property returns the no-ball label.
    @property
    def label(self):
        return "Nb"

    # This method adds one team and bowler run.
    def apply(self, innings):
        innings.add_runs(1)
        innings.bowler.add_bowling(1, False, False)


# Wicket records a legal ball and dismisses the striker.
class Wicket(Delivery):
    # This property returns the wicket label.
    @property
    def label(self):
        return "W"

    # This method updates the batter, bowler, and innings wickets.
    def apply(self, innings):
        innings.striker.add_ball_faced()
        innings.striker.mark_out()
        innings.add_wicket()
        innings.add_legal_ball()
        innings.bowler.add_bowling(0, True, True)
        innings.require_new_batsman()
