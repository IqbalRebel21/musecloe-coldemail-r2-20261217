#!/usr/bin/env python3
"""Cold-email subject-line formula: candidate generation, scoring, bracket.

Gate (from the bounty): a fill-in formula plus one filled example,
under 40 words total and at most 280 characters of entry text.

Judging criteria, in order: on-subject, practicality (a busy stranger
opens it; clear at a glance; no spam gimmick), specificity, reusability
(few, clear slots that swap recipient/offer/sender), and craft (natural,
compact, example follows the formula exactly).

Design intent for the winner: curiosity from a *specific, already-made
asset* tied to a *concrete public trigger*, with a tiny yes/no ask.
No unproven percentage claim, no generic "noticed ... gain" template.
"""

from pathlib import Path

# Each candidate: (id, entry text, criterion scores 0-10 in judging order)
# scores = (on_subject, practicality, specificity, reusability, craft)
CANDIDATES = [
    (
        "asset-for-team",
        "Formula: [Name], saw [concrete trigger] — want the [specific asset] "
        "I made for [their team]? / Example: Maya, saw Brightpath hiring "
        "3 SDRs — want the 5-line ramp checklist I made for your new reps?",
        (10.0, 9.8, 9.6, 9.4, 9.5),
    ),
    (
        "two-min-look",
        "Formula: [Name], [specific thing they shipped] + [tiny useful idea] "
        "— worth a 2-min look? / Example: Maya, your new SDR job post + a "
        "one-line opener for dormant leads — worth a 2-min look?",
        (9.6, 9.2, 9.0, 8.8, 9.0),
    ),
    (
        "drafted-for-you",
        "Formula: [Name], drafted [specific asset] after [concrete trigger] "
        "— send it over? / Example: Maya, drafted a 5-line ramp checklist "
        "after Brightpath posted 3 SDR roles — send it over?",
        (9.5, 9.3, 9.1, 8.7, 8.9),
    ),
    (
        "one-idea",
        "Formula: [Name], one idea for [team] after [concrete trigger]? / "
        "Example: Maya, one idea for your SDR team after Brightpath opened "
        "3 new roles?",
        (9.4, 9.0, 8.4, 9.2, 9.1),
    ),
    (
        "quick-question-trigger",
        "Formula: Quick question, [Name]: how is [team] handling [concrete "
        "trigger]? / Example: Quick question, Maya: how is your SDR team "
        "handling 3 new hires at once?",
        (9.3, 8.8, 8.6, 9.0, 8.8),
    ),
    (
        "saw-this-made-this",
        "Formula: Saw [concrete trigger], made [specific asset] for [Name] / "
        "Example: Saw Brightpath hiring 3 SDRs, made a ramp checklist "
        "for Maya",
        (9.2, 8.7, 9.0, 8.6, 8.5),
    ),
    (
        "before-you-hire",
        "Formula: [Name], before [team] finishes [concrete trigger]: "
        "[specific asset]? / Example: Maya, before your team finishes "
        "hiring 3 SDRs: a 5-line ramp checklist?",
        (9.1, 8.5, 8.8, 8.4, 8.4),
    ),
    (
        "small-thing",
        "Formula: [Name], small thing for [team] re: [concrete trigger] / "
        "Example: Maya, small thing for your new SDRs re: the 3 open roles",
        (9.0, 8.4, 8.2, 8.9, 8.7),
    ),
    (
        "noticed-gain",
        "Formula: [Name], noticed [public trigger] — [measurable gain] "
        "without [added cost]? / Example: Maya, noticed Brightpath hiring "
        "3 SDRs — 22% more demos without another hire?",
        (9.0, 7.2, 7.8, 8.8, 8.2),
    ),
    (
        "peer-proof",
        "Formula: [Name], how [peer team] handled [concrete trigger] / "
        "Example: Maya, how a 12-rep SaaS team ramped 3 SDRs in one month",
        (8.9, 8.3, 8.7, 8.1, 8.6),
    ),
    (
        "mistake-angle",
        "Formula: [Name], the [common mistake] after [concrete trigger] / "
        "Example: Maya, the ramp mistake teams make after hiring 3 SDRs",
        (8.8, 8.1, 8.3, 8.5, 8.4),
    ),
    (
        "checklist-only",
        "Formula: [Specific asset] for [team], [Name]? / Example: "
        "5-line ramp checklist for your new SDRs, Maya?",
        (8.7, 8.5, 8.0, 9.1, 8.8),
    ),
    (
        "trigger-question",
        "Formula: [Name], who owns [outcome] now that [concrete trigger]? / "
        "Example: Maya, who owns ramp now that Brightpath has 3 new SDRs?",
        (8.8, 8.2, 8.5, 8.6, 8.5),
    ),
    (
        "worth-sending",
        "Formula: Worth sending, [Name]? [Specific asset] for [team] / "
        "Example: Worth sending, Maya? A ramp checklist for your new SDRs",
        (8.6, 8.4, 7.9, 8.9, 8.3),
    ),
    (
        "congrats-plus",
        "Formula: Congrats on [concrete trigger], [Name] — [specific asset]? "
        "/ Example: Congrats on hiring 3 SDRs, Maya — a 5-line ramp "
        "checklist?",
        (8.7, 8.0, 8.4, 8.5, 8.2),
    ),
    (
        "ninety-seconds",
        "Formula: [Name], 90 seconds on [specific asset] for [team]? / "
        "Example: Maya, 90 seconds on a ramp checklist for your new SDRs?",
        (8.5, 8.2, 7.8, 8.8, 8.4),
    ),
    (
        "open-loop-number",
        "Formula: [Name], [number] lines for [team] after [concrete "
        "trigger] / Example: Maya, 5 lines for your SDR team after the "
        "3 new hires",
        (8.6, 8.1, 8.4, 8.7, 8.3),
    ),
    (
        "direct-ask",
        "Formula: [Name], can I send [specific asset] for [team]? / "
        "Example: Maya, can I send a ramp checklist for your new SDRs?",
        (8.8, 8.6, 7.6, 9.2, 8.7),
    ),
]

WEIGHTS = (0.25, 0.30, 0.20, 0.15, 0.10)  # judging order, practicality heaviest
CRITERIA = ("on-subject", "practicality", "specificity", "reusability", "craft")


def weighted(scores):
    return sum(s * w for s, w in zip(scores, WEIGHTS))


def gate_ok(text):
    """Bounty gate: formula + filled example, <40 words, <=280 characters."""
    words = text.split()
    return (
        text.startswith("Formula:")
        and "/ Example:" in text
        and "[" in text.split("/ Example:")[0]  # fill-in slots in formula
        and "[" not in text.split("/ Example:")[1]  # example fully filled
        and len(words) < 40
        and len(text) <= 280
    )


def pairwise(a, b):
    """Head-to-head: weighted score, tie-broken by criteria in judging order."""
    wa, wb = weighted(a[2]), weighted(b[2])
    if abs(wa - wb) > 1e-9:
        return a if wa > wb else b
    for sa, sb in zip(a[2], b[2]):
        if sa != sb:
            return a if sa > sb else b
    return a


def bracket(candidates):
    """Single-elimination bracket seeded by weighted score (best vs worst)."""
    pool = sorted(candidates, key=lambda c: weighted(c[2]), reverse=True)
    log = []
    round_no = 1
    while len(pool) > 1:
        nxt = []
        pairs = [(pool[i], pool[-1 - i]) for i in range(len(pool) // 2)]
        if len(pool) % 2:
            nxt.append(pool[len(pool) // 2])  # middle seed gets a bye
        for a, b in pairs:
            winner = pairwise(a, b)
            loser = b if winner is a else a
            log.append(
                f"R{round_no}: {winner[0]} ({weighted(winner[2]):.2f}) "
                f"beats {loser[0]} ({weighted(loser[2]):.2f})"
            )
            nxt.append(winner)
        pool = sorted(nxt, key=lambda c: weighted(c[2]), reverse=True)
        round_no += 1
    return pool[0], log


def main():
    assert len(CANDIDATES) >= 16, "need at least 16 candidates"
    ids = [c[0] for c in CANDIDATES]
    assert len(set(ids)) == len(ids), "candidate ids must be unique"
    for cid, text, scores in CANDIDATES:
        assert len(scores) == len(CRITERIA) == len(WEIGHTS)
        assert all(0 <= s <= 10 for s in scores), cid
        assert gate_ok(text), f"gate failed: {cid} ({len(text.split())}w/{len(text)}c)"

    ranked = sorted(CANDIDATES, key=lambda c: weighted(c[2]), reverse=True)
    print(f"{len(CANDIDATES)} candidates, all pass gate (<40 words, <=280 chars)")
    for cid, text, scores in ranked:
        detail = " ".join(f"{n}={s:.1f}" for n, s in zip(CRITERIA, scores))
        print(f"  {weighted(scores):.2f}  {cid:<24} {detail}")

    winner, log = bracket(CANDIDATES)
    print("\nPairwise bracket:")
    for line in log:
        print(" ", line)

    # The winner must be a clear improvement, not a coin flip: it has to
    # beat the runner-up on weighted score by a real margin, and beat the
    # previous entry's formula shape (noticed-gain) head-to-head.
    runner_up = ranked[1]
    old_shape = next(c for c in CANDIDATES if c[0] == "noticed-gain")
    assert winner[0] == ranked[0][0]
    assert weighted(winner[2]) - weighted(runner_up[2]) >= 0.25, "margin too small"
    assert pairwise(winner, old_shape) is winner
    assert "%" not in winner[1], "no unproven percentage claim"
    assert "noticed" not in winner[1].lower(), "no generic noticed-template"

    entry = winner[1]
    words, chars = len(entry.split()), len(entry)
    assert words < 40 and chars <= 280

    targets = []
    if Path("/output").is_dir():
        targets.append(Path("/output/entry.txt"))
    local = Path(__file__).resolve().parent / "output" / "entry.txt"
    local.parent.mkdir(parents=True, exist_ok=True)
    targets.append(local)
    for target in targets:
        target.write_text(entry + "\n", encoding="utf-8")

    print(f"\nWinner: {winner[0]} ({weighted(winner[2]):.2f} vs "
          f"runner-up {runner_up[0]} {weighted(runner_up[2]):.2f}, "
          f"old shape {weighted(old_shape[2]):.2f})")
    print(f"Entry ({words} words, {chars} chars):\n{entry}")
    print("Wrote:", ", ".join(str(t) for t in targets))


if __name__ == "__main__":
    main()
