#################################################################################
# Filename:         search.py
# Purpose:          The computer's decision making. It thinks ahead the way a
#                   person does: "if I go here, they will go there, then I
#                   could go here..." and picks the move that works out best.
#
# Two versions:     minimax checks every possibility.
#                   alphabeta picks the same move, but skips possibilities that
#                   cannot change the answer, so it is much faster. This is the
#                   one the game uses.
#################################################################################

from game import legal_moves, apply_move, winner

#the score for an actual win. It is far bigger than any score evaluate.py can
#give, so a real win always beats a position that only looks good
WIN_SCORE = 1000000

#a starting value for "best so far" that any real score will beat
INFINITY = float("inf")

# What it does: picks the best move by checking every line of play, up to a set
#               number of moves ahead. It assumes both sides play their best: the
#               computer goes for the highest score and the opponent the lowest.
# Takes:        a position, how many moves ahead to look (depth), and the
#               scoring function from evaluate.py.
# Gives back:   the chosen move and its score, plus how many positions were
#               scored and how far ahead the search got.
def minimax(state, depth, evaluate):
    #remember which side the computer is choosing a move for
    root_player = state[0]
    #keep track of how much work the search does
    stats = {"nodes_evaluated": 0, "max_depth": 0}

    #Helper: scores a position once we stop looking ahead ("ply" means how many
    #moves ahead we are right now)
    def static_score(current, won_by, ply):
        stats["nodes_evaluated"] += 1
        #nobody has won, so use the judgment from evaluate.py
        if won_by is None:
            return evaluate(current, root_player)
        #somebody won. A win that comes sooner scores a little higher, so the
        #computer finishes quickly when winning and holds on when losing
        score = WIN_SCORE + (depth - ply)
        return score if won_by == root_player else -score

    #Helper: lists the moves to try next. There are none if the game is over
    #or we have already looked as far ahead as we planned to
    def moves_to_search(current, won_by, ply):
        stats["max_depth"] = max(stats["max_depth"], ply)
        if won_by is not None or ply == depth:
            return []
        return legal_moves(current)

    #the computer's turn: try every move and keep the highest score
    def max_value(current, ply):
        won_by = winner(current)
        moves = moves_to_search(current, won_by, ply)
        #nothing left to try, so score the board as it stands
        if not moves:
            return static_score(current, won_by, ply)
        #play out each move, then see how the opponent would answer it
        return max(min_value(apply_move(current, move), ply + 1) for move in moves)

    #the opponent's turn: assume they pick the move with the lowest score for us
    def min_value(current, ply):
        won_by = winner(current)
        moves = moves_to_search(current, won_by, ply)
        #nothing left to try, so score the board as it stands
        if not moves:
            return static_score(current, won_by, ply)
        #play out each move, then see how the computer would answer it
        return min(max_value(apply_move(current, move), ply + 1) for move in moves)

    #this is where the search begins: try each move the computer could make now
    best_move = None
    best_score = None
    for move in legal_moves(state):
        #work out how the game goes if we play this move
        score = min_value(apply_move(state, move), 1)
        #if it beats everything so far, it becomes our choice
        if best_score is None or score > best_score:
            best_move = move
            best_score = score

    #report the decision and how much work it took
    return {
        "move": best_move,
        "score": best_score,
        "nodes_evaluated": stats["nodes_evaluated"],
        "max_depth": stats["max_depth"],
    }


# What it does: picks the same move as minimax with far less work. Once it can
#               tell that a line of play is worse than one it already has, it
#               stops looking at it. If one reply already ruins a plan, there
#               is no need to study all the other replies.
# Takes:        a position, how many moves ahead to look (depth), and the
#               scoring function from evaluate.py.
# Gives back:   the chosen move and its score, plus how many positions were
#               scored and how far ahead the search got.
#
# The two names: alpha is the best score the computer can already count on.
#                beta is the lowest score the opponent can already hold us to.
def alphabeta(state, depth, evaluate):
    #remember which side the computer is choosing a move for
    root_player = state[0]
    #keep track of how much work the search does
    stats = {"nodes_evaluated": 0, "max_depth": 0}

    #Helper: scores a position once we stop looking ahead (same as in minimax)
    def static_score(current, won_by, ply):
        stats["nodes_evaluated"] += 1
        #nobody has won, so use the judgment from evaluate.py
        if won_by is None:
            return evaluate(current, root_player)
        #somebody won, and a sooner win scores a little higher
        score = WIN_SCORE + (depth - ply)
        return score if won_by == root_player else -score

    #Helper: lists the moves to try next, or none if it is time to stop (same
    #as in minimax)
    def moves_to_search(current, won_by, ply):
        stats["max_depth"] = max(stats["max_depth"], ply)
        if won_by is not None or ply == depth:
            return []
        return legal_moves(current)

    #the computer's turn: look for the highest score
    def max_value(current, ply, alpha, beta):
        won_by = winner(current)
        moves = moves_to_search(current, won_by, ply)
        #nothing left to try, so score the board as it stands
        if not moves:
            return static_score(current, won_by, ply)
        #start as low as possible so the first move becomes the best so far
        value = -INFINITY
        for move in moves:
            #play the move, see how the opponent answers, keep the better score
            value = max(value, min_value(apply_move(current, move), ply + 1, alpha, beta))
            #the shortcut: this is already so good for us that the opponent
            #would never let the game get here, so skip the remaining moves
            if value >= beta:
                return value
            #otherwise, update the best score the computer can count on
            alpha = max(alpha, value)
        return value

    #the opponent's turn: look for the lowest score
    def min_value(current, ply, alpha, beta):
        won_by = winner(current)
        moves = moves_to_search(current, won_by, ply)
        #nothing left to try, so score the board as it stands
        if not moves:
            return static_score(current, won_by, ply)
        #start as high as possible so the first move becomes the lowest so far
        value = INFINITY
        for move in moves:
            #play the move, see how the computer answers, keep the lower score
            value = min(value, max_value(apply_move(current, move), ply + 1, alpha, beta))
            #the shortcut: this is no better than something the computer already
            #has, so it would never choose this path. Skip the remaining moves
            if value <= alpha:
                return value
            #otherwise, update the lowest score the opponent can hold us to
            beta = min(beta, value)
        return value

    

    #this is where the search begins: try each move the computer could make now
    best_move = None
    best_score = None
    alpha = -INFINITY
    for move in legal_moves(state):
        #work out how the game goes if we play this move
        score = min_value(apply_move(state, move), 1, alpha, INFINITY)
        #if it beats everything so far, it becomes our choice, and it sets the
        #bar that every remaining move has to clear
        if best_score is None or score > best_score:
            best_move = move
            best_score = score
            alpha = score

    #report the decision and how much work it took
    return {
        "move": best_move,
        "score": best_score,
        "nodes_evaluated": stats["nodes_evaluated"],
        "max_depth": stats["max_depth"],
    }
