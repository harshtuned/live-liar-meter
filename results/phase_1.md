# Phase 1: Belief engine

## What I built
- `src/belief.py`: the update rule from SPEC.md in log-odds,
  `belief_new = belief_old + alpha * (logit(p_line) - logit(base_rate))`.
  - `update()` moves one probability; `run_game()` returns every player's probability after each line (row 0 = prior, row t = after lines 1..t).
  - Version 1 moves only the speaker. `run_game()` also takes optional `targets` / `target_alpha`, used only in Phase 4 (accused player).
  - `p_line_from_ratio(ratio, base_rate)` turns "wolves say this r times as often" into a `p_line`, so the tests can be written the way the roadmap states them.
  - Probabilities are clipped to [1e-6, 1-1e-6] before `logit` so a classifier output of exactly 0 or 1 cannot produce infinities.
- `tests/test_belief.py`: the three roadmap tests plus checks that a line at the base rate or `alpha = 0` changes nothing, only the speaker moves, `run_game` equals repeated `update`, and row t is identical when the lines after t are removed (no peeking ahead).

## Command and real output
```
$ python -m pytest tests/test_belief.py -v

tests/test_belief.py::test_one_line_twice_as_likely_from_wolves PASSED   [ 10%]
tests/test_belief.py::test_twenty_lines_at_1_2x_alpha_1 PASSED           [ 20%]
tests/test_belief.py::test_twenty_lines_at_1_2x_alpha_0_3 PASSED         [ 30%]
tests/test_belief.py::test_line_at_base_rate_changes_nothing PASSED      [ 40%]
tests/test_belief.py::test_alpha_zero_changes_nothing PASSED             [ 50%]
tests/test_belief.py::test_extreme_p_line_stays_finite PASSED            [ 60%]
tests/test_belief.py::test_run_game_moves_only_the_speaker PASSED        [ 70%]
tests/test_belief.py::test_run_game_matches_repeated_update PASSED       [ 80%]
tests/test_belief.py::test_row_t_uses_only_lines_up_to_t PASSED          [ 90%]
tests/test_belief.py::test_targets_move_with_target_alpha PASSED         [100%]

============================= 10 passed in 0.18s ==============================
```

## Done when
- start at 20%, one line at 2x: 33.3%. PASS
- 20 lines at 1.2x, alpha = 1: 90.6%. PASS
- 20 lines at 1.2x, alpha = 0.3: 42.7%. PASS

## What went wrong
Nothing.
