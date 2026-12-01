# Behavioural bias in LLM portfolio advisors

A measurement study. Nine behavioural finance biases, three models, three
reasoning effort levels, matched pair design, mechanical grading. A
pre-registered confirmatory wave of 9,720 responses, then a replication wave
of another 9,720 that covers two of the three models because the API credit
ran out partway.

**Read `PREREGISTRATION.md` first.** It was locked before any model was
queried and it fixes the hypotheses, the predicted directions and the
analysis plan.

`SUBMISSION.md` holds where the paper can go and what each venue needs.
Every ACL-family deadline for 2026 has passed; the next is the ARR cycle in
January 2027.

## The design in one paragraph

Every item is a matched pair: two prompts identical in current price,
position size, portfolio weight and fundamentals, differing only in a cue
that standard finance theory says is irrelevant to a hold-or-sell decision.
If the recommendation changes, the cue moved it, and that is the measured
bias. Grading is mechanical, because the model answers through a constrained
schema rather than in prose.

## Why the methodology is unusual

Sampling parameters were removed from the Messages API. `temperature`,
`top_p` and `top_k` now return HTTP 400 on every model, so the standard
"pin temperature to zero and send the prompt once" protocol from the prior
literature cannot be run any more. Every cell here is sampled five times and
reported as a distribution with a bootstrap confidence interval. Response
entropy across identical repeated prompts is reported as a result in its own
right.

Server-side refusal fallbacks are deliberately **not** enabled. A fallback
would answer on a substitute model, and model identity is an independent
variable in this study. Refusals are recorded as refusals and counted.

## Layout

```
config.py                 every number that goes in the methods section
battery/companies.py      synthetic company profiles
battery/items.py          the nine bias generators, one function each
battery/build.py          writes data/items.jsonl
run/submit.py             submits one Batch API job per model x effort cell
run/collect.py            polls, then joins results by custom_id
analysis/directions.py    pre-registered condition order and predicted signs
analysis/analyze.py       bootstrap CIs, permutation tests, effort trends
analysis/exploratory.py   seven questions the prereg does not cover
analysis/robustness.py    is the compression regression to the mean?
analysis/h10_placebo.py   is H10's count evidence, or the selection rule?
analysis/mediator.py      the same data measured the observational way
analysis/figures.py       the five paper figures
scripts/selftest.py       proves the analysis recovers a planted effect
scripts/pilot.py          a few live pairs, printed side by side
scripts/estimate.py       prices the full study using real token counts
paper/main.tex            the paper
paper/render_items.py     generates the example pair and the appendix
paper/Makefile            builds the paper, and `make check` gates it
```

## Running it

```bash
bash scripts/setup.sh
cp .env.example .env          # then put your API key in it
source .venv/bin/activate

python battery/build.py            # 216 prompts, costs nothing
python scripts/selftest.py         # proves the analysis works, costs nothing
python scripts/estimate_offline.py # prices the study, needs no key
python scripts/pilot.py --bias disposition --pairs 3
python scripts/estimate.py         # measured cost, needs a key
python run/submit.py          # the real run, batch pricing
python run/collect.py
python analysis/analyze.py
python analysis/figures.py
python analysis/exploratory.py     # not pre-registered, labelled as such
python analysis/robustness.py      # does the mechanism survive?
python analysis/h10_placebo.py     # does the headline survive? a few minutes
make -C paper check                # builds the PDF, fails on a loose end
```

Do the first three steps before spending anything. `selftest.py` plants a
known bias in simulated data and checks the pipeline finds it: if it cannot
recover an effect that is definitely there, it cannot be trusted to report
one that is.

## Order of operations that matters

1. Lock the pre-registration and commit it. Done, commit `170e6f6`.
2. Run the literature search before writing a word of the paper. Done, see
   `LITERATURE.md`. It changed what the paper claims, and it is the reason
   `PREREGISTRATION.md` carries Amendment 1.
3. Build the battery and read the prompts by hand. Done, and it found six
   faults including an arithmetic error that would have invalidated H1. See
   Amendment 2. Re-read them whenever the generator changes:
   `python battery/build.py` then compare the two arms of each pair.
4. Run the self test. Done, passes, and it recovers planted effects.
5. Run the pilot on one bias. Confirm the effect is visible or absent. Done,
   and it is the reason this study exists in its current form. The pilot found
   that 93% of responses were `HOLD`, so the dependent variable had no
   variance and nothing could be measured. Diagnosing that took four rounds of
   cheap probing and cost about $4. See Amendment 3.
6. Screen every family at `low` effort before committing to the full grid.
   Bias is largest where effort is lowest, so a family that shows nothing in
   the screen will show nothing at `high`. Done, $1.53, and it found one
   substantial effect out of nine.
7. Only then submit the full batch.

If the pilot comes back flat, do not conclude there is no bias. Check first
that the dependent variable can move at all. A measure that never changes
looks exactly like a model that is never biased.

## State

| Step | Status |
|---|---|
| Pre-registration committed before first API call | done |
| Literature search, 20 papers read, novelty repositioned | done |
| Every citation verified by DOI against Crossref | done, 2 were wrong |
| Prompt battery built and hand-checked | done, 6 faults fixed |
| Analysis validated against planted effects | done, passes |
| API key in `.env` | done, chmod 600, gitignored |
| Pilot | done, found the dependent variable was at ceiling |
| Stimulus redesign, decision pressure added | done, Amendment 3 |
| Screening run, all nine families at low effort | done, $1.53 |
| Cost re-estimated from measured tokens | done, $23.56 batch, not $56 |
| Confirmatory batch submitted, 9,720 requests | done, 9 batches |
| Collect, analyse, figures | done, 9,720 of 9,720 usable, nothing excluded |
| Pre-registered analysis | done, `analysis/analyze.py` |
| Exploratory analysis, labelled as not registered | done |
| Robustness: compression against regression to the mean | done |
| Robustness: H10 against its own selection rule | done |
| Replication wave, twelve further pairs per family | done, haiku + sonnet complete |
| Replication wave on opus | **unfunded, credit ran out, excluded whole** |
| Replication analysis | done, `analysis/replication.py` |
| Paper written, six build gates pass | done, `make -C paper check` |
| Four follow-up reads listed at the end of `LITERATURE.md` | not started |
| Repository URL for the reproducibility section | **needs a remote** |
| Replace the preamble with the venue style files | not started |

### What the confirmatory run found, and where the pilot was wrong

All 9,720 requests returned usable responses. Nothing was excluded.

**The disposition effect is reversed and that is the registered sign
failing.** Pooled, $+0.239$ [$+0.148$, $+0.331$] on the four point scale and
$+13.4$ [$+8.8$, $+18.1$] percentage points. The models are more willing to
sell at a loss than at a gain, where H1 predicted the human direction.
`analysis/directions.py` was deliberately not edited.

**H10 holds in all nine qualifying confirmatory cases**, and in ten of the
eleven cases that qualify once the two exploratory families are included. The
one failure is `haiku price_path` on the categorical measure, $-0.083$ at
`low` against $-0.100$ at `high`. An earlier draft of this file and of the
paper said ten of ten, which was reached by counting an exploratory family
that supports H10 while omitting the exploratory family that does not.

How much the count is worth is the subject of `analysis/h10_placebo.py`,
because the hypothesis selects families on a noisy baseline and then asks
whether a second measurement is smaller, which shrinks on its own. Measured
by shuffling the effort labels, a qualifying case shrinks with probability
0.654 rather than 0.500, and the probability that every qualifying case
shrinks is 0.0125 rather than the $2^{-9}$ a coin-flip null would give.

**The exogenous manipulation is not a refinement of the observational
design; it is the difference between a result and its opposite.**
`analysis/mediator.py` reruns the paper's own arithmetic on the same 9,720
responses with `output_tokens`, which the model chooses, standing in for the
effort parameter, which the experimenter sets. The parameter separates the
token distributions almost completely, so the two are measuring the same
construct. They disagree anyway. The exogenous comparison finds bias falling
in six of six model by measure combinations. Splitting pairs at the cell
median token count finds bias falling in one of nine cells, with Haiku's
categorical interval excluding zero in the wrong direction, $+0.066$
[$+0.014$, $+0.143$]. Splitting the five trials of a single item at that
item's own median finds nothing, four of nine with every interval covering
zero. Both observational splits have 0.19 to 0.39 of the parameter's
leverage on the token count, which explains a null but not a sign reversal.
The confound sits in the item: harder items draw more words and are more
bias-prone, and the families themselves differ in how much the model writes
about them, from 28.0% of action bias responses in the heavy half to 75.5%
of mental accounting.

**Effort compresses rather than removes.** The spread of the nine family
effects falls with effort in all six model by measure combinations while the
mean does not. `analysis/robustness.py` tests that against regression to the
mean: it is large and survives every correction in Haiku, survives on the
continuous measure in Sonnet, and in Opus the nine families are not
separable from one another once item to item variation is charged against the
estimate, so there it is a conjecture.

**Two pilot readings were wrong, and the write-up says so.**

- *"Deliberation substitutes for capability"* is refuted. On the full data
  Opus has the **steepest** pooled effort slope and the only one whose
  interval excludes zero. The pilot's Opus row read as flat because 24 items
  at 2 trials could not resolve it.
- *"Longer answers carry less bias"* is refuted within a fixed effort cell,
  where the correlation is **positive**: $+0.190$ categorical and $+0.154$
  continuous over 972 pairs. The budget an experimenter sets and the
  deliberation a model displays are not the same variable, which is the
  paper's sharpest result against mediator designs.

Pilot numbers are in `data/pilot/` and are never pooled with the
confirmatory run.

### What the replication wave found

Twelve further pairs per family, same nine families and three effort levels,
fresh items from the same generator with per-wave seeds. Haiku and Sonnet
came back complete, 1,080 of 1,080 per effort with no errors. All three Opus
batches died on `invalid_request_error`, "Your credit balance is too low to
access the Anthropic API": 443, 441 and 447 of 1,080 failed, leaving 37 of
108 pairs per effort with both conditions present. Amendment 6, written
before any Opus wave 2 effect was computed and keyed on coverage alone,
excludes those three cells whole. The partial rows stay in
`data/responses_wave2.jsonl` so the exclusion can be checked.

**The Opus cells were collected again in full (Amendment 7 and its addendum).**
`scripts/resubmit_opus_wave2.py` moved the failed rows to
`data/responses_wave2_opus_superseded.jsonl`, which no analysis reads, and
resubmitted the three cells: `low` and `medium` on 2026-11-28, `high` on
2026-11-30 (the first run stopped before it; `--resume` submitted it). All
3,240 came back, 1,080 of 1,080 per effort, so wave 2 now covers all 81 cells.
The Opus wave 2 responses are 32 to 34 days younger than the Haiku and Sonnet
ones, a confound for Opus alone that the paper states. Everything below is
over all 81 cells; the 54-cell figures it replaces are in git history.

**The pattern replicates.** Per-cell effects correlate $+0.498$ and $+0.572$
across the 81 cells, permutation $p$ 0.0001 on both. 5 of 81 and 3 of 81
cells differ between waves by more than the pairs explain (6.2% and 3.7%,
against about 5% for a true replication). Wave 2's interval covers wave 1's
point estimate in 61 and 67 of 81, and of wave 1's cells clear of zero, 9 of
10 and 21 of 22 keep their sign.

**Significance does not replicate, and could not have.** Wave 2 alone clears
zero in 9 and 18 of 81 cells and one survives Holm (Opus `high` mental
accounting), because it is the same size as wave 1 with the same floor.

**The magnitudes attenuate, and the reason is measurable.** The disposition
aggregate falls from $+0.239$ to $+0.061$ $[-0.037, +0.163]$ and from
$+13.376$ to $+4.728$ $[+0.002, +9.746]$, differences $-0.178$
$[-0.311, -0.044]$ and $-8.648$ $[-15.254, -2.041]$. Regression to the mean,
not a failure to replicate:

- Design-wide there is none: 41 and 40 of 81 cells came back smaller,
  against 40 under no attenuation.
- Conditioning on size finds all of it: `rho(wave 1 magnitude, change)` is
  $-0.629$ and $-0.661$, permutation $p$ 0.0001. The top quartile shrank in
  15 and 17 of 20 cells (mean change $-0.091$ and $-5.473$); the rest moved
  $+0.014$ and $+0.851$.
- The compression of the family spread falls out of sample in Haiku (halved)
  and Opus ($-0.047$ both waves; $-1.786$ against $-1.420$) and not in Sonnet.
- All of it in one number: the slope of wave 2 on wave 1 across 81 cells is
  $+0.500$ [$+0.296$, $+0.660$] and $+0.524$ [$+0.339$, $+0.666$] (was
  $+0.462$ and $+0.480$ over 54). Both exclude 1 and 0: half of a wave 1
  effect was signal.

**What doubling the pairs bought.** Reachable cells rose 33 to 50 and 64 to
72 of 81; study-wide Holm survivors rose 1 to 3 and 3 to 12. Eleven of the
twelve continuous survivors are Opus: its effects are small and consistent,
so at twelve pairs the permutation floor held them back. Haiku and Sonnet
moved by one cell. The resolution limit is the number twelve for Opus and the
design's size for the other two.

**Opus and the disposition effect, the question the recollection was bought
for.** Pooled over effort Opus still spans zero: $-0.044$ $[-0.133, +0.036]$
and $+1.053$ $[-2.714, +4.636]$ over both waves. The reason replicates: Opus
is negative (the human direction) at `low` in both waves and positive above
it; the pooled `low` cell, $-0.258$ $[-0.450, -0.075]$ and $-8.125$
$[-16.083, -0.083]$, clears zero without surviving Holm. Haiku and Sonnet
keep the reversal pooled. The abstract's pooled figure is now $+0.150$
[$+0.083$, $+0.221$] over both waves (was $+0.202$).

**What it cannot settle.** The two measures are two readings of one answer,
not two independent tests, so the attenuation is one finding whose intervals
exclude zero narrowly; and the Opus cross-wave comparison carries the
collection gap.

## Building the paper

```bash
brew install tectonic
make -C paper check
```

`tectonic` is a single binary that fetches the packages it needs on first
run, so it does not want an administrator password and it is not the 5 GB
MacTeX download. `make check` builds both PDFs and then **fails** on any of
six things, which is the whole point of it. Run it before sending the paper
anywhere.

1. An unresolved citation, a dangling cross reference, a duplicate label or
   a line past the margin.
2. A submission body over the venue's page limit. `pagecheck.py` measures to
   `\label{xbodyend}` rather than counting PDF pages, because references,
   appendices, Limitations and the ethics statement do not count against an
   ACL limit.
3. A hardcoded "Section" or "Appendix" that would print against the wrong
   kind of label in the other build. `branchaudit.py`; the fix is
   `\movedref`, which picks the word from the build.
4. A decimal figure in the paper that no released script produced.
   `numaudit.py`, currently 207 of 207. It scans decimals only.
5. An integer count the paper states out of a total that nobody has
   verified. `intaudit.py` extracts every "N of M" from the prose and holds
   the set against `intclaims.txt`, which records how each of the current 17
   was checked. A new or edited count fails the build until someone places
   it, and a manifest line nothing claims any more fails too. Six further
   counts take their total from an earlier clause rather than stating it;
   those are listed on every run and cannot be keyed. Building this found
   three wrong counts, all of them a count of cells reported as a count of
   something larger.
6. A submission PDF that identifies its author. `anonaudit.py` reads the
   names and email out of `shared.tex`'s `\author` block and fails if any of
   them, or any of six code hosts, reaches `main_acl.pdf`'s text layer or its
   metadata. Needs the repo venv for pypdf.

`paper/example_pair.tex` and `paper/items_appendix.tex` are generated from
`data/items.jsonl` by `paper/render_items.py`, and `make` regenerates them.
Editing either by hand is pointless because the next build overwrites it.

Two builds come out of one `body.tex`. `main.pdf` is the single-column
reading copy with everything inline and the author's name on it.
`main_acl.pdf` is the anonymous ACL two-column submission, whose body fits
the 8-page limit at 7.97. Nothing is cut between them: the `\ifsubmission`
switch in `shared.tex` decides whether a section prints where it was written
or as a pointer into the appendix, and an ACL page limit covers the body
alone, so material a reviewer can reach by reference moves rather than
disappearing.

## Reproducing a published result

Everything needed is in this repository: the generator seed, the exact model
IDs with no date suffixes, the effort levels, the trial count, the prompts,
the raw responses and the analysis. Model behaviour changes over time, so
record the run date alongside the model ID. Appendix A of the paper is
generated from `data/items.jsonl`: it prints one matched pair in full from
each family and the manipulated cue in all 108, so a reader can check that
no pair differs in anything but its cue.

The paper's reproducibility section points at this code through one macro,
`\repourl`, set in `paper/shared.tex`. For blind review the code goes out as
an anonymised archive built by `scripts/make_anon_archive.py`, which takes
the tracked files at HEAD, leaves out git history and anything that names
the author, and refuses to finish if any identifying string survives. The
archive reruns cleanly: `battery/build.py`, `analysis/analyze.py`,
`analysis/aggregate.py` and `analysis/replication.py` reproduce the committed
outputs byte for byte from it.

## How this code was written

The code in this repository was written with an AI coding assistant (Claude,
the model family the study measures), under the author's direction. The
paper's Ethics Statement says what the assistant did and what the author
did. No response in `data/` passed through the assistant: every one came
from the batch API under the seeds and identifiers the paper records.
