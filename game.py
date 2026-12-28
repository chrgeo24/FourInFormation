#################################################################################
# Filename:         game.py
# Purpose:          The rulebook. This file knows what the board looks like,
#                   which moves are allowed, and when someone has won. It does
#                   not know anything about strategy.
#
# The game:         Two players, Black and Red, share a 6x6 board. Each drops
#                   five pieces, then they take turns sliding one piece at a
#                   time. The first to get four pieces into a winning shape wins.
#################################################################################

#a built-in Python tool that lists every way to pick a few items from a group
from itertools import combinations

#the basic facts of the game, named once here so the rest of the code reads clearly
BOARD_SIZE = 6                              #the board is 6 squares wide and 6 tall
NUM_SQUARES = BOARD_SIZE * BOARD_SIZE       #36 squares, numbered 1 to 36
PIECES_PER_PLAYER = 5                       #each player gets five pieces

#short labels for the two players
BLACK = "B"
RED = "R"

#a piece that has not been dropped yet is stored as position 0
UNPLACED = 0

#a full position is 11 values: whose turn it is, 5 Black pieces, 5 Red pieces
STATE_FIELDS = 1 + 2 * PIECES_PER_PLAYER

# What it does: tells us who plays next.
# Takes:        the current player.
# Gives back:   the other player.
def opponent(player):
    return RED if player == BLACK else BLACK

# What it does: reads a position written as a line of text and turns it into
#               a form the program can work with. It also checks the text for
#               mistakes, so bad input is caught here and not later on.
# Takes:        a line such as "B 0 0 0 6 15 0 0 0 12 22" (whose turn it is,
#               then Black's five pieces, then Red's five pieces).
# Gives back:   the position, as (player to move, Black's pieces, Red's pieces).
def parse_state(line):
    #split the line into its separate values and make sure there are exactly 11
    fields = line.split()
    if len(fields) != STATE_FIELDS:
        raise ValueError(f"Expected {STATE_FIELDS} fields, got {len(fields)}")

    #the first value says whose turn it is, and it has to be Black or Red
    player = fields[0]
    if player not in (BLACK, RED):
        raise ValueError(f"Unknown player: {player!r}")

    #the other ten values are piece positions, and each has to be on the board
    positions = [int(field) for field in fields[1:]]
    for position in positions:
        if position < UNPLACED or position > NUM_SQUARES:
            raise ValueError(f"Position out of range: {position}")

    #two pieces can never sit on the same square
    placed = [position for position in positions if position != UNPLACED]
    if len(placed) != len(set(placed)):
        raise ValueError("Two pieces share a square")

    #sort each player's pieces so the same board is always written the same way
    black = tuple(sorted(positions[:PIECES_PER_PLAYER]))
    red = tuple(sorted(positions[PIECES_PER_PLAYER:]))
    return (player, black, red)

#it takes four pieces in the right shape to win
WIN_SIZE = 4

#the six winning patterns. Each one is written as steps (down, across) from a
#starting square, so one pattern can be tried from anywhere on the board
WIN_SHAPE_OFFSETS = (
    ((0, 0), (0, 1), (0, 2), (0, 3)),       #four across
    ((0, 0), (1, 0), (2, 0), (3, 0)),       #four down
    ((0, 0), (1, 1), (2, 2), (3, 3)),       #diagonal going down and right
    ((0, 0), (1, -1), (2, -2), (3, -3)),    #diagonal going down and left
    ((0, 0), (0, 1), (1, 0), (1, 1)),       #2x2 square
    ((0, 0), (1, -1), (1, 1), (2, 0)),      #diamond around one square
)

#the eight directions a piece can slide: up, down, left, right and diagonals
NEIGHBOR_STEPS = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))

#Helper: turns a row and column into a square number from 1 to 36, or gives
#back nothing if that spot is off the edge of the board
def _square(row, col):
    if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
        return row * BOARD_SIZE + col + 1
    return None

#Helper: works out which squares touch each square on the board
def _build_neighbors():
    #start with a blank entry, because our squares are numbered from 1, not 0
    neighbors = [()]
    #visit every square on the board
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            #look one step in all eight directions
            around = [_square(row + d_row, col + d_col) for d_row, d_col in NEIGHBOR_STEPS]
            #keep only the squares that are really on the board
            neighbors.append(tuple(sorted(s for s in around if s is not None)))
    return tuple(neighbors)

#Helper: lists every possible winning set of four squares
def _build_winning_shapes():
    shapes = set()
    #try all six patterns starting from every square
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            for offsets in WIN_SHAPE_OFFSETS:
                squares = [_square(row + d_row, col + d_col) for d_row, d_col in offsets]
                #keep the shape only if all four squares fit on the board
                if None not in squares:
                    shapes.add(tuple(sorted(squares)))
    return frozenset(shapes)

#Do both of those jobs once, when the program starts, and save the answers.
#The computer looks at thousands of positions per move, so looking an answer up
#is much faster than working it out again every time
NEIGHBORS = _build_neighbors()

WINNING_SHAPES = _build_winning_shapes()

# What it does: tells us which half of the game the current player is in.
# Takes:        a position.
# Gives back:   True if they still have a piece to drop, False if all five are
#               on the board and they have to slide one.
def is_drop_phase(state):
    player, black, red = state
    #look at the pieces of whoever's turn it is
    own = black if player == BLACK else red
    #any piece still marked 0 has not been dropped yet
    return UNPLACED in own

# What it does: lists every move the current player is allowed to make.
# Takes:        a position.
# Gives back:   a list of moves, each written as (from square, to square).
#               A drop is written as coming from square 0.
def legal_moves(state):
    player, black, red = state
    own = black if player == BLACK else red
    #a square is taken if either player has a piece on it
    occupied = set(black) | set(red)

    #dropping: a new piece can go on any empty square
    if UNPLACED in own:
        return [(UNPLACED, target) for target in range(1, NUM_SQUARES + 1)
                if target not in occupied]

    #sliding: any piece can move to an empty square that touches it
    return [(source, target) for source in own
            for target in NEIGHBORS[source] if target not in occupied]

# What it does: plays one move and shows the board that results. The old
#               position is left alone, which lets the computer try out a move
#               without having to undo it afterward.
# Takes:        a position and a move.
# Gives back:   the new position, with the other player up next.
def apply_move(state, move):
    player, black, red = state
    source, target = move
    #copy the current player's pieces
    own = list(black if player == BLACK else red)
    #swap the piece's old square for its new one
    own[own.index(source)] = target
    #put the pieces back in order
    own = tuple(sorted(own))

    #hand the turn to the other player
    if player == BLACK:
        return (RED, own, red)
    return (BLACK, black, own)

#Helper: checks one player for a win. It tries every group of four out of their
#five pieces and asks if any group is on the list of winning shapes
def _has_won(pieces):
    return any(four in WINNING_SHAPES for four in combinations(pieces, WIN_SIZE))

# What it does: checks whether the game has been won.
# Takes:        a position.
# Gives back:   the winning player, or nothing if nobody has won yet.
def winner(state):
    _, black, red = state
    if _has_won(black):
        return BLACK
    if _has_won(red):
        return RED
    return None