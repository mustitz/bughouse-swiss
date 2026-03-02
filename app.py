from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Tuple, Optional
import uvicorn
import os

from tournament import BughouseTournament, Match
from schedule import make_schedule

app = FastAPI()

class Player:
    def __init__(self, name, elo):
        self.name = name
        self.elo = elo

class PlayerModel(BaseModel):
    name: str
    elo: int

class MatchModel(BaseModel):
    round: int
    players: Tuple[str, str, str, str]
    result: Tuple[int, int]

class ProcessRequest(BaseModel):
    players: List[PlayerModel]
    history: List[MatchModel]
    qrnd: int
    generate_pairing: bool = False

@app.post("/process")
async def process_tournament(req: ProcessRequest):
    t = BughouseTournament()
    for p in req.players:
        t.add_player(Player(p.name, p.elo))

    t.qrnd = req.qrnd
    for m in req.history:
        # У нас ключі гравців - це їхні імена
        t.history.append(Match(m.round, m.players, m.result))

    standings = []
    for row in t.get_standings():
        standings.append({
            "pos": row.pos,
            "name": row.player.name,
            "elo": row.player.elo,
            "score": row.score,
            "tb": row.tb
        })

    new_pairing = None
    if req.generate_pairing:
        new_pairing = make_schedule(t)

    return {
        "standings": standings,
        "new_pairing": new_pairing
    }

@app.get("/", response_class=HTMLResponse)
async def get_index():
    with open("index.html", "r") as f:
        return f.read()

if __name__ == "__main__":
    print("Starting Bughouse Tournament Server...")
    print("Open http://127.0.0.1:8000 in your browser")
    uvicorn.run(app, host="127.0.0.1", port=8000)
