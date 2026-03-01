from time import time

class BughouseError(Exception): pass
class PlayerError(BughouseError): pass
class DuplicatePlayerError(PlayerError): pass
class UnknownPlayerError(PlayerError): pass

class PairingError(BughouseError): pass
class AlreadyPairedError(PairingError): pass
class NotPairedError(PairingError): pass

class RoundError(BughouseError): pass
class RoundNotFinishedError(RoundError): pass

class GameError(BughouseError): pass
class GameNotFoundError(GameError): pass

def player_key(player):
    if isinstance(player, str):
        return player
    name = getattr(player, 'name', None)
    if isinstance(name, str):
        return name
    return f"ID-{id(player)}"

def is_the_same_game(g1, g2):
    a1, b1 = sorted(g1[:2]), sorted(g1[2:])
    a2, b2 = sorted(g2[:2]), sorted(g2[2:])
    return (a1 == a2 and b1 == b2) or (a1 == b2 and b1 == a2)

class Match:
    def __init__(self, rnd_num, players, result):
        self.round = rnd_num
        self.players = players
        self.result = result
        self.ts = time()

class BughouseTournament:
    def __init__(self):
        self.players = {}
        self.history = []
        self.paired = set()
        self.rnd = []
        self.qrnd = 0

    def add_player(self, player):
        key = player_key(player)
        if key in self.players:
            raise DuplicatePlayerError(f"Player with key {key} already exists")
        self.players[key] = player

    def _player_key(self, player, paired):
        key = player_key(player)
        if key not in self.players:
            raise UnknownPlayerError(f"Unknow player with key {key}")
        if paired != (key in self.paired):
            if paired:
                raise NotPairedError(f"Player with key {key} unpaired")
            else:
                raise AlreadyPairedError(f"Player with key {key} already paired")
        return key

    def _add_game(self, *args):
        if len(args) != 4:
            raise GameError(f"Expected 4 players for pairing, not {len(args)}")
        game = tuple(self._player_key(p, False) for p in args)
        self.rnd.append(game)
        self.paired.update(game)

    def new_round(self, schedule):
        if self.rnd:
            raise RoundNotFinishedError("The previous round is not finished")
        self.qrnd += 1
        self.paired = set()
        for game in schedule:
            self._add_game(*game)

    def add_result(self, p1, p2, p3, p4, v1, v2):
        keys = tuple(self._player_key(p, True) for p in (p1, p2, p3, p4))

        found_idx = -1
        for i, rnd_game in enumerate(self.rnd):
            if is_the_same_game(keys, rnd_game):
                found_idx = i
                break

        if found_idx == -1:
            raise GameNotFoundError(f"Game {keys} is not found in current round!")

        self.history.append(Match(self.qrnd, keys, (v1, v2)))
        self.rnd.pop(found_idx)
        self.paired.difference_update(keys)
