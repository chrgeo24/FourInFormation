#################################################################################
# Filename:         evaluate.py                                           
# Purpose:          The evaluation funciton the search uses to score a position
#                   it cannot search any deeper. Scores center control progress
#                   toward winnign shapes and forks                                     
#################################################################################

from game import BOARD_SIZE, NUM_SQUARES, WIN_SIZE, BLACK, WINNING_SHAPES

CENTER_WEIGHT = 2
SHAPE_WEIGHTS = (0, 1, 5, 25, 25)
FORK_BONUS = 100
FORK_THREATS = 2

#A private helper that builds the CENTER_RING table
def _build_center_ring():
    rings = [0]
    for square in range(1, NUM_SQUARES + 1): 
        row = (square - 1) // BOARD_SIZE
        col = (square - 1) % BOARD_SIZE
        rings.append(min(row, col, BOARD_SIZE - 1 - row, BOARD_SIZE - 1 - col))
    return tuple(rings)

#A private helper that builds the SHAPES_THROUGH table
def _build_shapes_through():
    through = [[] for _ in range(NUM_SQUARES + 1)]
    for shape in sorted(WINNING_SHAPES):
        for square in shape:
            through[square].append(shape)
    return tuple(tuple(shapes) for shapes in through)

CENTER_RING = _build_center_ring()

SHAPES_THROUGH = _build_shapes_through()

#A private helper that maps each winning shape the 
#pieces touch to how many of its squares they hold
def _shape_counts(pieces):
    counts = {}
    for square in pieces:
        for shape in SHAPES_THROUGH[square]:
            counts[shape] = counts.get(shape, 0) + 1
    return counts

#A private helper that produces one side's 
#score, given both sides' shape counts
def _side_score(pieces, own_counts, other_counts):
    score = 0
    for square in pieces:
        score += CENTER_WEIGHT * CENTER_RING[square]

    finishing_squares = set()
    for shape, count in own_counts.items():
        if shape in other_counts:
            continue
        score += SHAPE_WEIGHTS[count]
        if count == WIN_SIZE - 1:
            for square in shape:
                if square not in pieces:
                    finishing_squares.add(square)

    if len(finishing_squares) >= FORK_THREATS:
        score += FORK_BONUS
    return score

# Description: estimate how good a position is for one player. The score is
#   that player's total minus the opponent's, where each side's total is
#   CENTER_WEIGHT per ring for every piece, plus SHAPE_WEIGHTS for every
#   winning shape the other side has no piece in, plus FORK_BONUS if the
#   side has a fork.
# Parameters:
#   state (tuple): the position to score, (player, black, red) as returned
#       by game.parse_state.
#   player (str): BLACK or RED, the side the score is for. This is the
#       player the search is choosing a move for, which is not always the
#       player to move in state.
# Return Value: int - positive if the position favors player, negative if it
#   favors the opponent, 0 if even. Always far inside search.WIN_SCORE.
def evaluate(state, player):
    _, black, red = state
    black_counts = _shape_counts(black)
    red_counts = _shape_counts(red)
    difference = (_side_score(black, black_counts, red_counts)
                - _side_score(red, red_counts, black_counts))
    return difference if player == BLACK else -difference