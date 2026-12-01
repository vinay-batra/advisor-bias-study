"""Cross-vendor arm (draft Amendment 8). LOCKED: nothing here has run.

This arm asks one OpenAI reasoning model and one Google Gemini model the same
216 wave 1 prompts, under the same system prompt, answer schema, five trials
and grading as the Claude study, at three reasoning levels each. It is set up
in full and deliberately not run. Three switches must all be set before
run/xvendor.py will spend anything, and each one is a separate decision:

  ENABLED      the author's go-ahead to run the arm at all
  VERIFIED_ON  the date someone checked the model IDs, effort parameters and
               prices below against the vendors' own pages
  the --go flag and a --max-usd cap on the command line

Until then `python run/xvendor.py plan` builds every request offline, prices
it and makes no network call. See plans/amendment8-cross-vendor-draft.md.

Everything here is imported by run/xvendor.py only. config.py, which the
paper's methods section describes, is not touched.
"""

import config

# The go-ahead. Leave False until the author says to run the arm.
ENABLED = False

# ISO date on which MODELS, EFFORT_PARAMS and PRICES were checked against the
# vendors' official pages. None means unchecked, and submission refuses.
VERIFIED_ON = None

# Same battery as the Claude wave 1 run: 216 prompts, 108 matched pairs.
ITEMS_PATH = config.ITEMS_PATH
RESPONSES_PATH = "data/responses_xvendor.jsonl"
INDEX_PATH = "data/index_xvendor.json"
BATCHES_PATH = "data/batches_xvendor.json"
# Request files are rebuilt from the items on every run, so they live in the
# gitignored dist/ folder rather than in data/.
BUILD_DIR = "dist/xvendor"
# custom_ids carry an item index; this offset keeps them distinct from both
# Claude waves (0 and 1000) if the files are ever pooled.
ID_OFFSET = 2000

N_TRIALS = config.N_TRIALS
EFFORTS = list(config.EFFORTS)  # low, medium, high

# One model per vendor, chosen to sit at the price tier of Claude Sonnet 5.5.
# The OpenAI ID and price are from developers.openai.com/api/docs/pricing as
# read on 2026-12-01. The Gemini ID and price are NOT verified: Google's
# pricing page could not be read on that date, and the figures come from
# third-party summaries. VERIFIED_ON stays None until both are checked.
MODELS = [
    {"vendor": "openai", "model": "gpt-6.2-sol"},
    {"vendor": "gemini", "model": "gemini-3.8-flash"},
]

# How "low", "medium" and "high" are expressed to each vendor. OpenAI takes
# the same three words through reasoning.effort. Gemini takes a thinking
# budget in tokens; the three budgets are fixed here, before any data, so the
# mapping cannot be tuned after the results are seen. If the chosen Gemini
# model takes a thinking level instead of a budget, this mapping must be
# replaced in the amendment before it is committed, not after.
EFFORT_PARAMS = {
    "openai": {
        "low": {"reasoning": {"effort": "low"}},
        "medium": {"reasoning": {"effort": "medium"}},
        "high": {"reasoning": {"effort": "high"}},
    },
    "gemini": {
        "low": {"thinkingConfig": {"thinkingBudget": 1024}},
        "medium": {"thinkingConfig": {"thinkingBudget": 4096}},
        "high": {"thinkingConfig": {"thinkingBudget": 16384}},
    },
}

# Both vendors count reasoning tokens against the output limit and bill them
# as output. The Claude run's 2,000 would truncate high-effort answers, so
# the arm allows more. Truncations are recorded, never retried silently.
MAX_OUTPUT_TOKENS = {"openai": 20000, "gemini": 20000}

# Batch prices in US dollars per million tokens (half the standard rate on
# both vendors).
PRICES = {
    "gpt-6.2-sol": {"input": 1.00, "output": 5.00},
    "gemini-3.8-flash": {"input": 0.375, "output": 1.875},
}

# Planning assumption for output tokens per answer, reasoning included, used
# for the estimate until a pilot has measured the real figure. Claude Sonnet
# averaged 160, 163 and 465; reasoning models from other vendors are assumed
# to think much longer, so these are deliberately generous.
ASSUMED_OUTPUT_TOKENS = {"low": 500, "medium": 1500, "high": 4000}
ASSUMED_INPUT_TOKENS = 800

# The whole arm may not be estimated above this, whatever --max-usd says.
# It caps the ESTIMATE, not the bill: a model that reasons to its output limit
# on every answer could cost several times more (the plan prints that
# ceiling). The full run therefore needs a measured pilot first, and the
# OpenAI and Google billing consoles should carry their own spend limits.
HARD_CAP_USD = 100.0

# The pilot: the first PILOT_PAIRS matched pairs of the first family, one
# trial, every model and effort. Used only to measure token use and check
# that both vendors return the schema; pilot rows are kept apart and never
# analysed.
PILOT_PAIRS = 3
PILOT_RESPONSES_PATH = "data/pilot/xvendor_pilot.jsonl"
