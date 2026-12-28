#################################################################################
# Filename:         evaluate.py
# Purpose:          The computer's judgment. It cannot look ahead to the end of
#                   every game, so at some point it has to stop and ask "who
#                   looks better off here?" This file answers with a score.
#
# How it scores:    1. Pieces near the center are worth more.
#                   2. Being closer to finishing a winning shape is worth more.
#                   3. Threatening to win in two places at once earns a bonus.
#################################################################################

from game import BOARD_SIZE, NUM_SQUARES, WIN_SIZE, BLACK, WINNING_SHAPES

#points for each step a piece sits in from the edge of the board
CENTER_WEIGHT = 2

#points for having 0, 1, 2, 3 or 4 pieces of a winning shape in place. Each
#extra piece is worth five times more, so one nearly finished shape matters
#more than several that have barely been started
SHAPE_WEIGHTS = (0, 1, 5, 25, 25)

#extra points for a fork, meaning two or more squares that would each finish a
#shape. The opponent can only block one of them per turn
FORK_BONUS = 100
FORK_THREATS = 2

#Helper: works out how far each square is from the edge of the board.
#Edge squares get 0, the next ring in gets 1, and the middle four get 2
def _build_center_ring():
    #a blank entry comes first, because our squares are numbered from 1, not 0
    rings = [0]
    for square in range(1, NUM_SQUARES + 1): 
        #turn the square number back into a row and a column
        row = (square - 1) // BOARD_SIZE
        col = (square - 1) % BOARD_SIZE
        #the distance to the closest of the four edges is the ring number
        rings.append(min(row, col, BOARD_SIZE - 1 - row, BOARD_SIZE - 1 - col))
    return tuple(rings)

#Helper: for each square, lists all the winning shapes that use it
def _build_shapes_through():
    #start with an empty list for every square
    through = [[] for _ in range(NUM_SQUARES + 1)]
    #add each winning shape to the list of all four squares it covers
    for shape in sorted(WINNING_SHAPES):
        for square in shape:
            through[square].append(shape)
    return tuple(tuple(shapes) for shapes in through)

#do both of those jobs once at the start and save the answers, to keep scoring fast
CENTER_RING = _build_center_ring()

SHAPES_THROUGH = _build_shapes_through()

#Helper: for one player, counts how many pieces they already have in each
#winning shape they have started
def _shape_counts(pieces):
    counts = {}
    for square in pieces:
        #this piece adds one to every shape that uses its square
        for shape in SHAPES_THROUGH[square]:
            counts[shape] = counts.get(shape, 0) + 1
    return counts

#Helper: adds up the total score for one player
def _side_score(pieces, own_counts, other_counts):
    #part 1: points for being near the center
    score = 0
    for square in pieces:
        score += CENTER_WEIGHT * CENTER_RING[square]

    #part 2: points for progress toward each winning shape
    finishing_squares = set()
    for shape, count in own_counts.items():
        #if the opponent has a piece in this shape it is blocked, so skip it
        if shape in other_counts:
            continue
        #more pieces in place means more points
        score += SHAPE_WEIGHTS[count]
        #if only one piece is missing, remember the square that would finish it
        if count == WIN_SIZE - 1:
            for square in shape:
                if square not in pieces:
                    finishing_squares.add(square)

    #part 3: a bonus if there are at least two different squares that would finish a shape
    if len(finishing_squares) >= FORK_THREATS:
        score += FORK_BONUS
    return score

# What it does: scores a position from one player's point of view.
# Takes:        a position, and the player we are scoring it for.
# Gives back:   a number. Above zero is good for that player, below zero is
#               good for the opponent, and zero is even.
def evaluate(state, player):
    _, black, red = state
    #see how far along each player is on every winning shape
    black_counts = _shape_counts(black)
    red_counts = _shape_counts(red)
    #Black's score minus Red's score tells us who is ahead, and by how much
    difference = (_side_score(black, black_counts, red_counts)
                - _side_score(red, red_counts, black_counts))
    #if we are scoring for Red, flip the sign so a positive number still means good
    return difference if player == BLACK else -difference