# Design Decisions

## 1. Recomputing from scratch on every snapshot

When a timetable update arrives, `plan_day` does not try to patch or repair the previous snapshot's selection. Instead, it re-evaluates all proposed duties from scratch on the new timetable.

It is tempting to keep the previous selection whenever it still passes `validate_plan`, and only re-plan if a delay breaks legality. That shortcut has a subtle bug: a schedule change can make a *previously legal* plan suboptimal without making it illegal. Even when coverage and crew count stay the same, a changed arrival time can alter connection wait times and flip which duty combination wins.

With at most two crews and small proposal catalogs, recomputing each snapshot is fast, keeps the planner stateless across snapshots, and guarantees every snapshot gets the true optimal plan.

## 2. Exact search over 0, 1, and 2-crew combinations

`choose_duties` in `crewplanner/selection.py` filters the supplied proposals down to legal duties using `duty_wait`, then scores every single legal duty and every disjoint pair of legal duties against the empty plan.

I chose exact enumeration over greedy heuristics or an external solver for two reasons:
- **Search space size**: With `CREW_LIMIT = 2`, even 12 legal proposals only produce 1 + 12 + 66 = 79 candidate plans. Checking all of them takes microseconds in pure Python with zero third-party dependencies.
- **No greedy traps**: A greedy algorithm that picks the longest legal duty first can easily block two shorter duties that together cover more legs. Exact enumeration avoids that failure mode completely.

To keep ties predictable, `choose_duties` iterates duty IDs in sorted order and compares the tuple `(covered_legs, -crew_count, -total_wait)`.

## 3. Keeping validation separate from selection

`validate_plan` in `crewplanner/validation.py` intentionally checks *feasibility and reporting accuracy* rather than optimality. It verifies the snapshot label, crew limit, duty legality, leg disjointness, `uncovered` list, and `status`, without re-running `choose_duties`.

Separating these concerns gives two benefits:
1. `plan_day` can run `validate_plan` as an independent sanity check on every generated entry before returning.
2. External callers or tests can validate any feasible suboptimal plan (for example, a manual override or an older plan after an update) without coupling the validator to the scoring function.

## 4. Changed-time example: when a delay improves a duty

To demonstrate why full re-evaluation matters, `examples/feeder-delay.json` models a case where delaying a flight makes its duty *better*, not worse.

| Leg | Route | Depart | Arrive |
| --- | --- | ---: | ---: |
| `W` | West -> Hub | 0 | 25 |
| `E` | East -> Hub | 5 | 18 |
| `O` | Hub -> Coast | 45 | 65 |
| `I` | Island -> Bay | 10 | 25 |

The supplied proposals are `west = ["W", "O"]`, `east = ["E", "O"]`, and `island = ["I"]`.

- **Base timetable**: Both `west` and `east` can connect to `O`, and `island` is independent. `west` waits 20 minutes at the Hub (`45 - 25`), while `east` waits 27 minutes (`45 - 18`). The planner selects **`island` and `west`**, covering 3 legs with 2 crews and 20 minutes of total wait.
- **After `east-delayed` (`E` arrives at 30 instead of 18)**: `west` and `island` are still completely legal—a repair-only planner would leave them untouched. However, `east` now connects to `O` in exactly 15 minutes (`45 - 30`), which is legal and shorter than `west`'s 20-minute wait. Recomputing from scratch switches the selection to **`east` and `island`**.

`tests/test_feeder_delay.py` (`test_later_feeder_arrival_wins_on_wait_alone`) verifies both the switch in selected duties and the fact that the original `west + island` plan still passes `validate_plan` on the delayed timetable.
