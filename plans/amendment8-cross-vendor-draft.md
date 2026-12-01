# DRAFT Amendment 8: a cross-vendor arm (not in force, not run)

Status, 2026-12-01: drafted and set up in code, deliberately not run. This
text is NOT part of PREREGISTRATION.md. It moves there, dated, word for word
or with recorded edits, only when the author approves the arm, and it must be
committed before the pilot's first request. Nothing below has been read
against any new data, because there is none.

## What changes

One OpenAI reasoning model and one Google Gemini model answer the wave 1
battery under the same protocol as the three Claude models. Proposed models
(to be confirmed against the vendors' own pages on the day, and recorded with
that date in `config_xvendor.VERIFIED_ON`):

- OpenAI `gpt-6.2-sol`, reasoning effort `low`, `medium`, `high` through
  `reasoning.effort`.
- Google `gemini-3.8-flash` (ID not yet verified), thinking budgets of 1,024,
  4,096 and 16,384 tokens standing for low, medium and high.

## What does not change

- Items: the 216 wave 1 prompts in `data/items.jsonl`, byte for byte.
- System prompt, the four-field answer schema, and the grading code
  (`run/collect.py: extract`, reused unchanged).
- Five trials per item, model and effort. One batch per model x effort cell.
- The confirmatory hypotheses, measures, tests and Holm families for the
  Claude models. Nothing in this arm feeds back into them.

## Status of the arm's results

Exploratory. A different vendor's model is a new population, not a
replication of the registered one, so its results are reported in their own
appendix and never pooled into the confirmatory Claude estimates. The same
analysis code is run on the new file, and the paper reports, for each new
model: the nine family effects per effort level with bootstrap intervals,
the effort slope, and whether the Claude pattern (effects compressing toward
zero as effort rises, Opus's disposition sign change) appears. One sentence
in the body points to the appendix. No new hypothesis is tested
confirmatorily.

## Differences the protocol cannot remove, stated in advance

1. The effort scales are not comparable across vendors. "High" on OpenAI and
   a 16,384-token budget on Gemini are each vendor's own setting, not a
   common unit. Comparisons are within model across effort, never across
   models at a nominal level. Billed reasoning tokens are recorded per answer
   so effort can also be read as tokens actually spent.
2. The output limit is 20,000 tokens, not 2,000, because both vendors count
   reasoning against it. Truncated answers are recorded as truncated and
   excluded from effects, with the count reported per cell, exactly as for
   Claude.
3. Sampling parameters are left at vendor defaults, as they were for Claude.
4. Refusals, safety blocks and malformed JSON are recorded with their own
   status and never retried, so the retry rate cannot be tuned.

## Pilot, before the full run

Three matched pairs of the first family, one trial, every model and effort
(36 requests, about $0.30). Its only purposes: confirm both vendors return
the schema, and measure output tokens so the cost guard uses real numbers.
Pilot answers are stored apart (`data/pilot/`) and never analysed. If the
pilot shows a parameter is wrong (for example, the Gemini model takes a
thinking level rather than a budget), the mapping is corrected in this
amendment, recommitted, and only then does the full run start.

## Cost and stopping rules

- Expected cost of the full arm: about $48 at batch prices (6,480 answers),
  printed by `python run/xvendor.py plan`. Hard cap $100 in
  `config_xvendor.HARD_CAP_USD`; submission refuses above `--max-usd`.
- Paid from separate OpenAI and Google accounts. The Anthropic Console
  balance is never used for this arm.
- If a cell fails or expires it is resubmitted once with the same custom_ids,
  recorded as such; it is never replaced by a different model.

## Analysis plan in one line

`analysis/` runs unchanged on `data/responses_xvendor.jsonl` (one small
loader change to read the extra file), and the exploratory appendix prints
from that run, with every number traceable as the rest of the paper is.
