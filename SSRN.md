# SSRN posting package

Everything the SSRN submission form asks for, written out to paste. Posting
itself needs your own account, so this file stops at the point where only
you can act.

## Revision 1, 30 November 2026: the three-model replication

The paper is public (abstract 7691604, DOI 10.2139/ssrn.7691604, CC BY). A
revision keeps the same URL and DOI. Revise it **before about 4 December
2026**, when the stricter reading of the ACL 2027 preprint rule starts the
blackout, and allow for SSRN re-reviewing the revision before it shows.

What changed: the three Opus wave 2 cells were collected again in full
(Amendment 7 and its addendum), so the replication now covers all three
models. Commit 10337a6.

Done on 29 Nov 2026 at about 22:25 ET, in his signed-in Chrome, on the form
at hq.ssrn.com/revision.cfm?abstract_id=7691604 (My Papers, Revise):

1. PDF: the old 7691604.pdf removed, `paper/main.pdf` uploaded (359 KB,
   "File Upload complete"). Not `main_acl.pdf`.
2. Abstract: the live SSRN abstract is the paper's own one-paragraph
   abstract plus the AI-disclosure paragraph, not the long version below,
   so two sentences were edited in place to match the revised PDF: the
   second-wave sentence (+0.50 and +0.52, half, pool to +0.150 [+0.083,
   +0.221], the strongest model's sign change recurs) and the compression
   sentence (halves it in the weakest, repeats it in the strongest, loses it
   in the third). The rest is unchanged.
3. Date paper was written: 29/11/2026 (the form refuses a future date).
4. Title, the 10 keywords, the 5 JEL codes, English: carried over unchanged.
   The optional published-version DOI box stays empty, as before.
5. License: Attribution CC-BY is already selected (carried over; the more
   restrictive options are greyed out).

His alone: confirm CC-BY and press **Confirm Revision**. The form shows no
Terms checkbox; if a terms step follows Confirm, that is his too.

**Nov 29 22:29 ET: his Confirm Revision failed twice** with "Something went
wrong saving your revision." (HTTP 500 from SSRN's API, server side). My
Papers still showed 7691604 APPROVED with nothing In Process and no SSRN
email arrived; the abstract and date had partly saved. The form was refilled
at 22:35 ET (stored PDF removed, main.pdf re-uploaded, CC-BY selected) and
left at Confirm Revision for him again. If it 500s again: retry later once,
then SSRN support (https://www.elsevier.support/ssrn/contact), abstract 7691604.

**22:37 ET: failed a third time, same 500. Diagnosis: SSRN's side.** Confirm
Revision sends one PATCH (touched fields only) to
api.ssrn.com/papers/v1/papers/7691604. A read of that record afterwards shows
the server already stored the new abstract, paperDate 2026-11-29 and the new
PDF (pageCount 42; the Nov 11 PDF had 41), license CC-BY, authors, keywords
and JEL intact; the 500 comes after the fields are written, when the revision
should be registered (nothing In Process, no email). Ruled out: the PDF (PDF
1.5, 360 KB, all fonts embedded, no encryption, forms or JavaScript), the
login token (valid), a stale form, the field contents. A support message
(no em dashes) is drafted for him to send.

**Nov 30 08:11 ET: fourth 500**, after he signed in fresh and the form was
refilled. The PATCH body was abstract, paperDate and fileName only; the reply
is the generic {"status":500,"error":"Internal Server Error"}. SSRN shows a
maintenance banner (email alerts service unavailable). Next step is support.

## What SSRN is, in one paragraph

Not a journal. It is a preprint repository: it hosts the paper, gives it a
permanent URL and a DOI, counts downloads, and performs no peer review.
Nothing about posting here competes with submitting the same paper to a
reviewed venue, and economics and finance use it as the default place a
working paper lives while it is under review somewhere else.

## Why posting now is safe, and why December is not

Two policies govern this and they contradict each other.

- **ARR's anonymity policy** says there is no anonymity period and that
  authors are free to post and discuss non-anonymous preprints at any time.
  In force since the February 2024 cycle.
- **The ACL 2027 call** says no deanonymised preprint may be posted in the
  month prior to submission.

Neither acknowledges the other. With ARR submission on 4 January 2027, the
stricter reading blacks out roughly **4 December 2026 to 4 January 2027**.
Anything posted before December is clear under either reading, so the window
is now and it closes at the end of November.

## Title

Does Deliberation Debias? Exogenous Reasoning Effort and Behavioural Finance Bias in Large Language Model Portfolio Advisors

## Abstract

Plain text, math markup stripped. SSRN does not publish an abstract character
limit anywhere I could find on 2026-10-27, and I am not inventing one. The
nearest real evidence is the submission form for SSRN's Financial Economics
Network at NYU Stern, which asks for 500 words or less; the long version is
about 330 words, so it clears that. Paste the long one. The short one exists
only so that a refusal at the live form does not turn into trimming by hand.

### Long version, 2,203 characters. Use this one.

Language models are increasingly asked for advice about financial positions people already hold, and they carry measurable behavioural bias. Whether deliberation removes it is unsettled, because the available evidence either compares different models, so that capability and deliberation move together, or infers deliberation from the model's own account of its reasoning, produced by the same forward pass as the answer.

We instead set the reasoning budget exogenously through the API, at three levels, before the model sees the item, and measure nine families of normatively irrelevant cue against matched pairs that differ only in that cue.

Across 9,720 responses from three models the disposition effect runs opposite to the human direction: pooled, these models are more willing to sell at a loss than at a gain, +0.239 [+0.148, +0.331] on a four-point sell-tendency measure and +13.4 [+8.8, +18.0] percentage points of the position, where the pre-registered prediction was negative. The reversal is carried by the two smaller models and appears in the strongest only as effort rises.

A second wave of 9,720 responses on fresh items reproduces the pattern at half that magnitude, which we measure to be regression to the mean rather than a failure to replicate: the slope of wave 2 on wave 1 across cells is +0.50 and +0.52, so half of a first-wave effect was the item draw, the waves pool to +0.150 [+0.083, +0.221], and the strongest model's sign change with effort recurs.

Reasoning effort reduces the absolute effect in all nine qualifying confirmatory cases, against a shuffled-label null of 0.0125 rather than the 1-in-512 a count would suggest. It does so by compressing the spread of bias magnitudes across families rather than by lowering their mean.

The exogenous manipulation is what makes this visible. Measured the observational way on the same responses, with output tokens standing in for displayed deliberation, more reasoning goes with more bias between items and with nothing at all within an item. We also report that temperature is unavailable on these models, which makes this literature's fixed-temperature protocol unexecutable, and give a repeated-sampling replacement.

### Short version, 1,454 characters. Fallback only.

Language models are increasingly asked for advice about financial positions people already hold, and they carry measurable behavioural bias. Whether deliberation removes it is unsettled: the available evidence either compares different models, so capability and deliberation move together, or infers deliberation from the model's own account of its reasoning, produced by the same forward pass as the answer.

We set the reasoning budget exogenously through the API, at three levels, before the model sees the item, and measure nine families of normatively irrelevant cue against matched pairs differing only in that cue. Across 9,720 responses from three models the disposition effect runs opposite to the human direction: these models are more willing to sell at a loss than at a gain, +0.239 [+0.148, +0.331] on a four-point sell-tendency measure, where the pre-registered prediction was negative. A second wave of 9,720 responses reproduces the pattern at half that magnitude, which we measure to be regression to the mean rather than a failure to replicate: the slope of wave 2 on wave 1 is +0.50, so half of a first-wave effect was the item draw. Reasoning effort reduces the absolute effect in all nine qualifying confirmatory cases, and it does so by compressing the spread of bias magnitudes across families rather than by lowering their mean. Measured observationally instead, with output tokens standing in for deliberation, the sign reverses.

## Keywords

behavioural finance, disposition effect, large language models, reasoning
effort, cognitive bias, matched-pair experiment, pre-registration, regression
to the mean, replication, robo-advice

## JEL codes

Optional on SSRN's current form and they do not affect distribution, but they
are displayed publicly under the keywords and they are how a finance reader
finds this.

- **G41** Behavioral Finance: Role of Psychology, Emotions, Culture, Social Norms
- **G11** Portfolio Choice; Investment Decisions
- **D91** Micro-Based Behavioral Economics
- **C90** Design of Experiments: General
- **C45** Neural Networks and Related Topics

## Which PDF to upload

`paper/main.pdf`, the single-column reading build. It carries your name and the
filled repository URL, which is what SSRN wants.

**Not `paper/main_acl.pdf`.** That one is anonymised for review, so it has no
author on it and its repository URL is still a placeholder.

## AI disclosure. Required, and you have to paste it in

SSRN's submission guidelines list an AI disclosure statement as a required
item when AI was used, and say it "must be included with the abstract and
display on the PDF." The PDF half is already done: the Ethics Statement and
the Acknowledgments both carry it. The abstract half is not, because SSRN
means the abstract field on their form, not the abstract in the paper. Paste
this at the end of the abstract box, after the last line of the abstract
itself:

> During the preparation of this work the author used Claude (Anthropic) to
> write the analysis code, draft the prose, and label the sample of model
> reason text reported in the appendix. The author reviewed, edited and
> verified all of it and takes full responsibility for the content. The
> measurements themselves were produced by the Anthropic batch API under the
> seeds and model identifiers recorded in the paper, and no part of the
> measurement passed through the assistant. The paper's Ethics Statement and
> Acknowledgments set this out in full.

SSRN's own example wording is "During the preparation of this work, the
author(s) used [NAME OF TOOL] in order to [REASON]", so the first sentence
is deliberately in their format. Their policy asks the disclosure to name
the tool, say how it was used, and say how much it contributed, which is
what the three sentences do.

Do not shorten this to "AI was used for editing." That is the disclosure for
a paper that had a model fix its grammar, and it would be false here.

## Fields the form will ask for that are not in this file

- **Affiliation.** Required for every author, and you do not have an
  institutional one. Independent Researcher is a normal, accepted answer and
  is what to use unless you want the high school on it. Organizations cannot
  be listed as authors.
- **Date written.** October 2026.
- **Paper series.** Leave it blank. Series are for papers submitted through a
  sponsoring institution, which this is not.
- **References.** The form has a step for them. They are already in the PDF's
  bibliography, so there is nothing to retype.

## How to post, in order

1. **Make the account** at ssrn.com, free, and finish the author profile.
   SSRN requires a completed profile before it will take a submission.
2. **Submit a paper** from the top navigation once you are logged in.
3. **Accept the copyright notice.** It is a popup saying SSRN does not take
   copyright in your paper. It does not.
4. **Upload `paper/main.pdf` first.** SSRN pulls the title and abstract out of
   the PDF, which saves retyping, but it pulls the paper's abstract, not the
   one in this file. Replace what it extracts with the long version above,
   then add the AI disclosure after it.
5. **Fill the rest.** Title, authors, affiliation, abstract, keywords, JEL
   codes, all from this file. Required fields you have missed get flagged in
   red, and Save leaves a draft on your My Papers page if you want to stop.
6. **Submit.** SSRN moderates before it goes public, usually a few business
   days, and emails you when it posts. There is no private option any more,
   so submitting means publishing once it clears.

## What is still only yours to decide

Whether to post at all. The only argument against is that posting fixes a
public version of a paper that a third wave would change, and the credit to
fund that wave is spent. The argument for is that it timestamps the work
before the January ARR deadline and costs nothing.
