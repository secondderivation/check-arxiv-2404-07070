# Model-independent cosmographic constraints from DESI 2024

[2404.07070v1](https://arxiv.org/abs/2404.07070v1) · Review 0.1.0-rc2

**Reproduced in scope.** All 18 central values in Table 1 reproduce. For wCDM, the printed Planck snap uncertainty falls below the range obtained by first-order error propagation.

**Limit:** The range assumes the printed marginal errors. Four Planck inputs remain untraced, and use of the snap uncertainty in a fit is undocumented.

## Checked scope

- The closed forms for q0, j0 and s0 (Eqs. 6, 8, 11), the worked examples (Eqs. 7, 9, 12) and all 18 Table 1 centres reproduce in two independent derivations; the centres are functions of the central inputs, not posterior medians. The Planck-labelled wCDM snap uncertainty ±0.230 lies below the first-order envelope \[0.267, 0.324\] obtained from the printed marginal input errors under any input correlation: a conditional discrepancy for the theoretical snap uncertainty. No documented use of that width as a fitting input and no demonstrated change to the headline was found; a correction would only widen the interval. Eight of twelve measured inputs trace to DESI 2024 VI and Planck 2018 VI; four Planck entries remain untraced.

Not checked: The range assumes the printed marginal errors. Four Planck inputs remain untraced, and use of the snap uncertainty in a fit is undocumented.

## Review record

| Claim | Method | Outcome / adequacy | Evidence |
|---|---|---|---|
| C1: Eqs. (6), (8), (11) — Scoped analytic identities. | independent\_derivation | held:reproduced / pass | [EVIDENCE.md](EVIDENCE.md), [reference/c1_algebra.json](reference/c1_algebra.json) |
| C2: Eqs. (7), (9), (12) and Table 1 — 18 centres and worked examples. | independent\_implementation | held:reproduced / pass | [EVIDENCE.md](EVIDENCE.md), [reference/c2_c3_table1.json](reference/c2_c3_table1.json) |
| C3: Table 1, Planck wCDM snap — Planck/wCDM snap ±0.230 below 0.267–0.324 for printed marginal errors with first-order propagation. | independent\_implementation | held:discrepancy / pass | [EVIDENCE.md](EVIDENCE.md), [reference/c2_c3_table1.json](reference/c2_c3_table1.json) |
| C4: Table 1 input values — Eight traced inputs; four Planck entries unresolved. | source\_check | held:updated / pass | [EVIDENCE.md](EVIDENCE.md) |
| C5: Section 3 and Tables 4–6 — Qualitative use documented; row, agreement statistic and fit implementation unresolved. | source\_check | held:updated / pass | [EVIDENCE.md](EVIDENCE.md) |

[Protocol and provenance](PROTOCOL.md). This review record is retrospective.

## Review provenance

Claude performed the initial check. Codex carried out a separate review with the first-pass results withheld. Recorded model, token and time coverage is supplied in PROVENANCE.json.

Tools: Anthropic Claude (first pass; exact model and reasoning unrecorded); OpenAI Codex (independent calculation: gpt-6.2-astra, high reasoning); Python. Human involvement: The project owner selected the scientific scope and route.

## Replay

~~~sh
python3 reproduce.py
~~~

Python 3.14. Install the pinned dependencies with python3 -m pip install -r requirements.txt in a virtual environment. Replays c1 algebra, c2 c3 table1. Other saved results and documentary checks are supplied as supporting evidence.
