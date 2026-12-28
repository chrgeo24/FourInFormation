#################################################################################
# Filename:         play.py
# Purpose:          The messenger. It connects the board you see in the browser
#                   (index.html) to the game code. When you click, the page sends
#                   your move here, this file checks it against the rules, asks
#                   the search for the computer's reply, and sends that back.
#
#                   It makes no game decisions itself. The rules come from
#                   game.py, the choices from search.py, the scoring from
#                   evaluate.py.
#################################################################################

#HOW TO RUN: python3 play.py    (Ctrl+C to stop)

#tools that come with Python, so there is nothing extra to install
import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import combinations
from pathlib import Path

#the three files that make up the game itself
from game import (parse_state, legal_moves, apply_move, winner, is_drop_phase,
                  BLACK, WIN_SIZE, WINNING_SHAPES)
from search import alphabeta
from evaluate import evaluate

#the address of the game. 127.0.0.1 means "this computer only", so nobody else
#on the network can reach it
HOST = "127.0.0.1"
PORT = 8447

#where to find the web page that draws the board
PAGE = Path(__file__).resolve().parent / "index.html"

#how many moves ahead the computer looks on easy, medium and hard
DEPTHS = (2, 3, 4)

#Helper: writes a position as a line of text, so it can be sent to the page
def _format_state(state):
    player, black, red = state
    return " ".join([player] + [str(square) for square in black + red])

#Helper: finds the winning squares, so the page can highlight them
def _winning_squares(state, won_by):
    #nobody has won, so there is nothing to highlight
    if won_by is None:
        return []
    #look at the winner's pieces
    pieces = state[1] if won_by == BLACK else state[2]
    squares = set()
    #check every group of four and keep the ones that form a winning shape
    for four in combinations(pieces, WIN_SIZE):
        if four in WINNING_SHAPES:
            squares.update(four)
    return sorted(squares)

# What it does: gathers everything the page needs to draw the board.
# Takes:        a position, and the move that led to it (if there was one).
# Gives back:   a labeled bundle of information, ready to send to the page.
def describe(state, move=None):
    won_by = winner(state)
    return {
        #the position, as text
        "state": _format_state(state),
        #whose turn it is
        "turn": state[0],
        #where Black's pieces are
        "black": state[1],
        #where Red's pieces are
        "red": state[2],
        #still dropping pieces, or sliding now?
        "dropping": is_drop_phase(state),
        #the moves allowed next
        "legal": [] if won_by else legal_moves(state),
        #who won, if anyone
        "winner": won_by,
        #the squares to highlight
        "winning_squares": _winning_squares(state, won_by),
        #the move that was just made
        "move": move,
    }

# What it does: handles one request from the page. There are three kinds: set
#               up the board, play the person's move, or make the computer's move.
# Takes:        which kind of request it is, and the details sent with it.
# Gives back:   the updated board, or an error if the request makes no sense.
def answer(path, data):
    #read the position the page sent us
    state = parse_state(data["state"])
    #request 1: just show this position
    if path == "/api/position":
        return describe(state)
    #no more moves once somebody has won
    if winner(state) is not None:
        raise ValueError("The game is over")

    #request 2: the person made a move, so check that the rules allow it
    if path == "/api/play":
        move = tuple(data["move"])
        if move not in legal_moves(state):
            raise ValueError("That move is not legal")
    #request 3: the computer's turn, so let the search choose a move
    elif path == "/api/computer":
        if data["depth"] not in DEPTHS:
            raise ValueError("Unknown difficulty")
        move = alphabeta(state, data["depth"], evaluate)["move"]
    #anything else is not something we know how to do
    else:
        raise ValueError("Unknown request")
    #make the move and send back the new board
    return describe(apply_move(state, move), move)

#Handles the back and forth with the browser
class Handler(BaseHTTPRequestHandler):
    #Helper: sends a reply to the browser
    def _send(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    #the browser is asking for the page, so send it the board
    def do_GET(self):
        if self.path == "/":
            self._send(200, "text/html; charset=utf-8", PAGE.read_bytes())
        else:
            self._send(404, "text/plain", b"Not found")

    #the page is sending us a move or a request
    def do_POST(self):
        try:
            #read the message, work out the answer, and mark it as successful
            length = int(self.headers.get("Content-Length", 0))
            result, status = answer(self.path, json.loads(self.rfile.read(length))), 200
        #if the message was bad, send back an error and keep running
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            result, status = {"error": str(error)}, 400
        self._send(status, "application/json", json.dumps(result).encode())

    #by default every request is printed in the terminal, and this turns that off
    def log_message(self, *args):
        pass

# What it does: starts the game. Opens the board in the browser, then keeps
#               running until you press Ctrl+C.
def main():
    #start the server at the usual address
    try:
        server = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError:
        #something else is using that address, so let the computer pick a free one
        server = ThreadingHTTPServer((HOST, 0), Handler)
    #do not let unfinished requests keep the program open after we stop it
    server.daemon_threads = True
    #tell the person where the game is
    url = f"http://{HOST}:{server.server_address[1]}/"
    print(f"Game running at {url}")
    print("Press Ctrl+C to stop.")
    #give the server a moment to start, then open the browser
    threading.Timer(0.3, webbrowser.open, [url]).start()
    #wait for requests until Ctrl+C is pressed
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")

#start the game when this file is run directly
if __name__ == "__main__":
    main()