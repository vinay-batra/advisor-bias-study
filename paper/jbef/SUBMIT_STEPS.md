# Submitting to the Journal of Behavioral and Experimental Finance

Everything to upload is in `dist/jbef-submission/`, made by:

```bash
cd paper && make jbef VENVPY=python3 && cd .. && python3 scripts/make_anon_archive.py && python3 scripts/make_jbef_bundle.py
```

Checked on Dec 1 2026 from search snippets of the journal's own guide for
authors (the page itself refuses automated reads):

- The abstract is limited to 200 words. Ours is 186.
- Highlights are 3 to 5 bullets of at most 85 characters each, uploaded as a
  separate editable file whose name contains "highlights". Ours are 5 bullets
  of 82 to 83 characters.
- **There is a submission fee of 140 USD (132 EUR), paid during submission.
  The paper is not considered until it is paid.** This is new since the
  venue notes, which had it as unconfirmed.

Not confirmed, so check on the screen: single or double anonymised review,
and whether the journal runs on Editorial Manager or Elsevier's newer
submission system. The files below work under either.

## Steps marked HIS are his alone. Nobody else clicks them.

1. Open https://www.sciencedirect.com/journal/journal-of-behavioral-and-experimental-finance
   and click **Submit your article**.
2. **HIS: the account screen.** "Register" or "Create account": name, email
   (vinaybprojects@gmail.com, the address on the paper), password, and the
   terms and privacy consent checkboxes. Then confirm the email.
3. Log in as **Author** and choose **Submit New Manuscript**.
4. **Article type:** Full Length Article (the name may be "Research Paper").
   Not Short Letter, which caps at 2,500 words.
5. **Attach Files.** Choose each item type from the drop-down list, then the
   file:
   | Item type | File |
   |---|---|
   | Cover Letter | `cover_letter.docx` (edit it first, see below) |
   | Highlights | `highlights.docx` |
   | Title Page (with Author Details) | `title_page.pdf` |
   | Manuscript (anonymised) | `manuscript_anonymised.pdf` |
   | Figure | `figure_1.pdf` to `figure_7.pdf`, in order |
   | LaTeX Source Files | `latex_source_anonymised.zip` (if a zip is refused, unzip it and upload each file under this item type) |
   | Declaration of Interest Statement | `declaration_of_competing_interest.docx` |
   | Supplementary Material | `supplementary_archive_anonymised.zip` |
   The tables are inside the LaTeX source, which is the usual way for a
   LaTeX submission, so there is no separate table file.
   If the screen asks for Elsevier's own declaration form
   (declarations.elsevier.com), copy the text of
   `declaration_of_competing_interest.txt` into it. Choose "I have competing
   interests to declare", since the text names the AI-assistance conflict
   and his software studio.
6. **Questions screen.** Answers, all taken from the paper:
   - Previously published or under review elsewhere: No. It is posted as a
     preprint on SSRN, doi:10.2139/ssrn.7691604, which Elsevier allows.
   - Generative AI used: Yes. Paste the "Declaration of generative AI" paragraph
     from the end of the manuscript.
   - Data availability: data and code are shared as supplementary material.
     Paste the "Data availability" paragraph.
   - Funding: no specific grant. The API credit was paid by the author.
   - Ethics or human subjects approval: not applicable. No human subjects
     took part, and only model outputs were collected.
7. **Manuscript Data screen:**
   - Title: Does Deliberation Debias? Exogenous Reasoning Effort and
     Behavioural Finance Bias in Large Language Model Portfolio Advisors
   - Abstract: paste the text from the "Abstract to paste" section below.
   - Keywords: behavioural finance; large language models; disposition
     effect; reasoning effort; robo-advice; pre-registration
   - Classifications, if asked: JEL G41, G11, D91, C90, O33
   - Authors: only Vinay Batra, Independent Researcher, Pennsylvania, United
     States, ORCID 0009-0007-6166-8265, marked as corresponding author.
   - Suggested or opposed reviewers: leave empty unless the screen requires
     them.
8. **HIS: the payment screen.** Pay the 140 USD submission fee with his
   card, or a parent's. Nothing gets submitted until it is paid.
9. **Build PDF for Approval.** The system merges the files into one PDF.
   Open it and check four things: the title page sits apart from the
   anonymised manuscript, all 7 figures show, the references are present,
   and his name appears only on the title page and cover letter.
10. **HIS: Approve Submission.** This is the final click that submits the
   paper.

## Before step 1, his reading

- `cover_letter.txt` is a DRAFT. Change any line he would not say himself,
  then rebuild the bundle so the .docx matches.
- The "Declaration of generative AI" paragraph and the Ethics Statement claim
  he chose the question and design, approved the amendments, and read the 229
  reason labels. Each of those must be true before he submits.
- If the paper is accepted, Elsevier sends a publishing agreement. As he is
  under 18, a parent or guardian may need to sign it.

## Abstract to paste

Language models are increasingly asked for advice on positions investors already hold, and they carry measurable behavioural bias. Whether deliberation removes that bias is unsettled, because existing evidence either compares different models or infers deliberation from the model's own account of its reasoning. We set the reasoning budget exogenously through the API, at three levels, before the model sees the item, and measure nine families of normatively irrelevant cue with matched pairs. Across 9,720 pre-registered responses from three models, the disposition effect runs opposite to the human direction: the models are more willing to sell at a loss than at a gain, by +0.239 [+0.148, +0.331] on the categorical measure. A second wave of 9,720 responses on fresh items reproduces the pattern at about half the magnitude, which we show is regression to the mean; the waves pool to +0.150 [+0.083, +0.221]. Higher reasoning effort reduces the absolute effect in all nine qualifying confirmatory cases, against a shuffled-label null of 0.0125, by compressing the spread of bias across families rather than lowering their mean. More deliberation narrows the worst biases without certifying a model as unbiased.

## If JBEF declines

The backup is AI and Ethics (Springer). Send to one journal at a time.
