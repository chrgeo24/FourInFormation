# Four in Formation

This is a two player strategy game where you play against an AI that I wrote for my Artificial Intelligence class (CPSC 447) at Kutztown University. The computer doesn't use machine learning or any outside libraries. Instead, it looks ahead at the moves that could happen next, scores how good each outcome is, and picks the best one.

## How to Run

All you need is Python 3.

```
python3 play.py
```

The board will open in your browser. You can pick the difficulty and whether you want to go first or second. Press Ctrl+C in the terminal to stop it.

## The Game

The game is played on a 6x6 board and each player gets five pieces. First, the players take turns dropping their pieces onto any open square. Once all ten pieces are down, they take turns sliding one piece to an open square next to it, diagonals included. The first player to get four pieces in a line, a 2x2 square, or a diamond wins.

## How the Computer Thinks

So how does the computer decide where to go? It comes down to two parts, the search and the evaluation function.

**The search.** I started with an algorithm called minimax. It tries every move it could make, then every reply the opponent could make, and so on. It assumes that both players will always make their best move. The problem is that there are around 30 possible moves each turn, so every extra move it looks ahead makes the work about 30 times bigger.

This is where alpha-beta pruning comes in. It works the same way as minimax, but it stops looking at a move as soon as it knows that move can't be better than one it already found. For example, if one reply from the opponent already ruins a plan, there is no reason to check all of the other replies. This makes it much faster without changing the answer.

**The evaluation function.** The computer can't look ahead forever, so at some point it has to stop and judge who is in the better position. I designed mine to score three things:

1. **Center control:** pieces closer to the middle are worth more since more winning shapes go through there.
2. **Shape progress:** the closer a player is to finishing a winning shape, the more points it is worth.
3. **Forks:** there is a big bonus for having two or more squares that would finish a shape, since the opponent can only block one at a time.

## What I Found

For the class I tested both algorithms on 24 different positions, 12 from the drop phase and 12 from the slide phase. These are the averages for one move when looking four moves ahead:

| Phase | Algorithm  | Positions scored |          Time |
| ----- | ---------- | ---------------: | ------------: |
| Drop  | Minimax    |          796,792 | 16.65 seconds |
| Drop  | Alpha-beta |           52,793 |  1.16 seconds |
| Slide | Minimax    |          343,897 |  9.33 seconds |
| Slide | Alpha-beta |           14,673 |  0.47 seconds |

Alpha-beta was about 14 times faster in the drop phase and 20 times faster in the slide phase. On top of that, it chose the same move as minimax in all 96 tests where I ran both, so the extra speed didn't cost anything.

If I kept working on the search, I would have it check the most promising moves first. The assignment had us check moves in number order, so the best move is usually not looked at first and alpha-beta can't skip as much as it could.

## The Front End

The original project only ran in the terminal, where you gave it a position and it printed a move. After that, our professor let us use AI to help build a front end so we could actually play against our own algorithms. I used Claude to build the web page and the small server that connects it to my code. The rules, the search, and the evaluation function are my own work from the class, and that code was not changed for the front end.

Easy, medium, and hard are the same alpha-beta search looking two, three, and four moves ahead.

## The Files

| File          | What it does                                   | Who built it  |
| ------------- | ---------------------------------------------- | ------------- |
| game.py       | The rules, legal moves, and checking for a win | Me            |
| evaluate.py   | Scores how good a position is                  | Me            |
| search.py     | Minimax and alpha-beta                         | Me            |
| play.py       | Connects the web page to the game code         | Built with AI |
| index.html    | The board you see and click on                 | Built with AI |