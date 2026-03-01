import sys
import random
from tournament import BughouseTournament
from schedule import make_schedule

class Player:
    def __init__(self, name, elo):
        self.name = name
        self.elo = elo
    def __repr__(self):
        return f"{self.name}"

def fight(e1, e2):
    prob = 1.0 / (1.0 + 10**((e2 - e1) / 400.0))
    w1, w2 = 0, 0
    while w1 < 2 and w2 < 2:
        if random.random() < prob:
            w1 += 1
        else:
            w2 += 1
    return w1, w2

def pp_standings(t):
    print("\n  #  Name    ELO   Pts  TB")
    print("=" * 26)
    for row in t.get_standings():
        p = row.player
        print(f"{row.pos:>3}. {p.name:<7} {p.elo:<5} {row.score:>3} {row.tb:>3}")

def launch(qp, qr):
    ratings = sorted([random.randint(1200, 2000) for _ in range(qp)], reverse=True)
    players = [Player(f"P{i+1:02}", ratings[i]) for i in range(qp)]

    t = BughouseTournament()
    for p in players:
        t.add_player(p)

    for r in range(1, qr + 1):
        games = make_schedule(t)
        if not games:
            break
        t.new_round(games)

        active = set()
        for g in games:
            active.update(g)
        byes = [k for k in t.players if k not in active]

        print(f"\n--- Round {r} ---")
        for g in games:
            p1, p2, p3, p4 = [t.players[k] for k in g]
            v1, v2 = fight(p1.elo + p2.elo, p3.elo + p4.elo)
            t.add_result(p1, p2, p3, p4, v1, v2)
            print(f"{p1.name}+{p2.name} vs {p3.name}+{p4.name} : {v1}-{v2}")

        if byes:
            print(f"BYE: {', '.join(byes)}")

        pp_standings(t)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 simulation.py <players> <rounds>")
    else:
        launch(int(sys.argv[1]), int(sys.argv[2]))
