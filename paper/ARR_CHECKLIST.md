# Responsible NLP Research checklist, draft answers

Drafted 2026-12-01 for the ARR January 2027 cycle (deadline 4 January 2027,
11:59 pm UTC-12). The checklist is filled in on the OpenReview submission
form, not in the PDF. Question stems are from
https://aclrollingreview.org/responsibleNLPresearch as read on 2026-12-01;
read the live page before pasting, since the wording can change by cycle.

Section numbers are those of `main_acl.pdf` as built at the commit that adds
this file: 1 Introduction, 2 Related Work, 3 Method (3.4 models), 4 Results,
5 Discussion, 6 Limitations, 7 Ethics Statement, appendices A to X. Rebuild
and recheck them after any edit that moves a section.

This file is excluded from the anonymised archive.

## A. For every submission

- **A1. Limitations described?** Yes. Section 6 (Limitations), after the
  conclusion, titled "Limitations" as ARR requires.
- **A2. Potential risks discussed?** Yes. Section 7 (Ethics Statement): the
  client-level harm a reversed disposition effect implies, and why the
  battery must not be used to certify a model as unbiased.

## B. Did you use or create scientific artifacts?

Yes. Used: three Claude models through the vendor's batch API. Created: the
108-pair prompt battery, its generator and seed, 19,440 model responses, and
229 reason-text labels.

- **B1. Cited the creators of artifacts used?** Yes. Section 3.4 names each
  model by vendor and exact identifier; all prior batteries and human
  findings the families are built from are cited in Section 2 and
  Appendix K.
- **B2. License or terms discussed?** Partly. Section 7 states the battery is
  synthetic and the release holds model outputs only. Answer: the models were
  used under the vendor's commercial API terms, which permit publishing
  outputs; the released artifacts are offered for research use, and the
  camera-ready release will carry an open licence. **His decision before
  camera-ready: the private repo's LICENSE is all rights reserved. Pick the
  release licence (for example CC BY 4.0 for data, MIT for code), or state
  in this answer that the artifacts are for review only.**
- **B3. Use consistent with intended use?** Yes. Section 7: the battery
  measures nine cues and should not be used to certify a model as unbiased.
  Using a commercial model through its public API for evaluation is within
  its terms.
- **B4. Personal information or offensive content checked?** Yes. Section 7:
  no human subjects, no personal, client or account data; every portfolio is
  generated from a recorded seed, and the only real company names are four
  used with invented fundamentals, flagged in the same section.
- **B5. Documentation of artifacts?** Yes. Section 3 and Appendix X (the full
  battery), Appendix W (reproducibility: which script prints each number),
  and the README in the supplementary archive.
- **B6. Relevant statistics (sizes, splits)?** Yes. Section 3 (108 pairs,
  nine families, three effort levels, five trials, 9,720 responses per wave)
  and Appendix S (the second wave). There are no train/test splits: the
  study is inference only.

## C. Did you run computational experiments?

Yes, inference only. No model was trained or fine-tuned.

- **C1. Parameters, compute budget, infrastructure?** Partly. The models are
  closed and their parameter counts are not published, which the answer
  should say. Section 7 reports the full compute: 19,440 requests through the
  batch API, 15.0 million input and 7.2 million output tokens. Analysis runs
  on a laptop CPU.
- **C2. Experimental setup and hyperparameters?** Yes. Section 3.4: reasoning
  effort at three levels as the manipulated variable, five trials per cell,
  model identifiers and dates. Sampling temperature is not settable on these
  models (the API rejects it), which Section 3.4 explains. No hyperparameter
  search: every setting was fixed in the preregistration before the first
  call (Appendix W dates each amendment).
- **C3. Descriptive statistics, error bars, single run vs mean?** Yes. Section
  4 and Appendix N: bootstrap intervals on every effect, sign-flipping
  permutation tests with their resolution floor, Holm correction per measure;
  five trials per cell, averaged within pair; a full replication wave in
  Appendix S.
- **C4. Packages and settings reported?** Yes. Appendix W and the archive's
  requirements.txt (anthropic, numpy, scipy, matplotlib, pypdf); every number
  is printed by a script in analysis/.

## D. Human annotators or research with human participants?

No. Answer "No" to the gate question; D1 to D5 do not apply. The 229 reason
labels were assigned by the AI assistant and are disclosed under E1, not as
human annotation. **If he reads and corrects the labels himself before
submission (his step 6), they become author annotations; D still does not
apply, because there were no recruited annotators.**

## E. AI assistants in research or writing

- **E1. If you used AI assistants, did you include information about your
  use?** Yes. Section 7, paragraph "Use of AI assistants". Paste this into the
  checklist's explanation box:

  > An AI assistant (Anthropic's Claude, the model family the paper
  > measures, used through an agentic coding tool) wrote the battery
  > generator, the collection and analysis code and the build audits; drafted
  > the text of the pre-registration, its amendments and the paper; ran and
  > summarised the literature search; and assigned the 229 reason labels.
  > The author chose the research question and the design among the options
  > laid out, approved the pre-registration and every amendment before it
  > was committed, decided and funded each data collection, checked results
  > against the scripts that print them, and read every reason label. No
  > measurement passed through the assistant: all responses came from the
  > batch API under recorded seeds. Every number in the paper is printed by
  > a released script, and the build refuses a number no script produced.

  **Every sentence about what the author did must be true. He confirms each
  one (see the author check list in the hub report) or it is cut, in both
  the paper and this box.**

## Other submission-form items

- **Preprint:** declare it. The paper is public on SSRN under his name since
  17 November 2026 (revised 1 December 2026). ARR has had no anonymity
  period since 2024, so this is allowed, but the form asks, and he cannot
  tick the "no non-anonymous preprint" option. Do not cite the SSRN version
  in the anonymous PDF.
- **Supplementary software:** upload `dist/advisor-bias-study-anon.zip`, made
  by `.venv/bin/python scripts/make_anon_archive.py` from the final commit.
  Rebuild it after the last edit; it scans itself and refuses to finish on a
  leak.
- **Service contributor:** see the hub report. Without a qualified one the
  paper goes into a lottery, and a paper the lottery does not pick is desk
  rejected.
