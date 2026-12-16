"""Belief engine: one probability per player, updated line by line in log-odds.

    belief_new = belief_old + alpha * (logit(p_line) - logit(base_rate))

p_line is the classifier's probability that the line came from a wolf and
base_rate is the share of wolf lines in the training data. Their log-odds
difference is the line's log likelihood ratio: how much more often wolves say
a line like this than an average player does. alpha < 1 damps it, because
lines in one game are not independent evidence.
"""
import numpy as np

# Keeps logit finite when a classifier outputs exactly 0 or 1.
EPS = 1e-6


def logit(p):
    p = np.clip(np.asarray(p, dtype=float), EPS, 1 - EPS)
    return np.log(p) - np.log1p(-p)


def sigmoid(x):
    x = np.asarray(x, dtype=float)
    return 0.5 * (1 + np.tanh(0.5 * x))  # stable for large |x|


def p_line_from_ratio(ratio, base_rate):
    """p_line for a line that wolves say `ratio` times as often (in odds) as
    the average line. Used by the tests and by the demo's explanations."""
    return sigmoid(logit(base_rate) + np.log(ratio))


def line_evidence(p_line, base_rate):
    """Log likelihood ratio of one line: logit(p_line) - logit(base_rate)."""
    return logit(p_line) - logit(base_rate)


def update(belief, p_line, base_rate, alpha=1.0):
    """One update of a single player's probability."""
    return sigmoid(logit(belief) + alpha * line_evidence(p_line, base_rate))


def run_game(prior, n_players, speakers, p_lines, base_rate, alpha,
             targets=None, p_targets=None, target_alpha=0.0):
    """Probability that each player is a wolf after every line.

    Returns an array of shape (n_lines + 1, n_players); row 0 is the prior and
    row t is the belief after reading lines 1..t (nothing later is used).

    Version 1 moves only the speaker. If `targets` is given (Phase 4), line t
    also moves each player in targets[t] by
    target_alpha * (logit(p_targets[t]) - logit(base_rate)).
    """
    state = np.full(n_players, float(logit(prior)))
    out = np.empty((len(p_lines) + 1, n_players))
    out[0] = sigmoid(state)
    ev = line_evidence(p_lines, base_rate) if len(p_lines) else np.array([])
    tev = None
    if targets is not None and p_targets is not None and len(p_targets):
        tev = line_evidence(p_targets, base_rate)
    for t in range(len(p_lines)):
        state[speakers[t]] += alpha * ev[t]
        if tev is not None:
            for j in targets[t]:
                if j != speakers[t]:
                    state[j] += target_alpha * tev[t]
        out[t + 1] = sigmoid(state)
    return out
