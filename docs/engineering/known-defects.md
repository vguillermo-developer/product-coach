# Known defects

## KD-ADP-001 — Scheme-relative external text can be rewritten

- **Status:** open; explicitly accepted as non-blocking by the stakeholder on
  2026-11-23 for the current harness-adapter delivery.
- **Area:** adapter generator reference relocation (`tools/adapter_build.py`).
- **Severity:** P2; a reference-preservation defect, not a reported security
  incident or a failed native harness run.
- **Discovery:** a synthetic boundary case created for independent review.
  No occurrence of the exact example was identified in current canonical
  documents, and it was not reported from normal installed-toolset usage.

The input below is a protocol-omitted external URL:

```text
//example.invalid/(skills/review-code/SKILL.md)
```

In bare text, angle-delimited text or code, the generator can incorrectly change
its `SKILL.md` suffix to `instructions.md`. The same input as a Markdown inline
link destination or reference definition was preserved in the review probes.
Full `http://` and `https://` versions passed all five contexts tested.

**Impact:** the generated text can name a different external resource. The
index, model manifests, canonical-source selection and prepared publication are
not affected by this outstanding issue.

**Workaround:** use an explicit `https://` or `http://` URL when the protocol is
known, rather than a scheme-relative URL in those text/code forms. The generator
does not automatically add a protocol or change original source files.

**Disposition:** the stakeholder chose to defer this specific case instead of
authorizing another correction cycle. It remains a defect, not a passing test
or a claim that scheme-relative URLs are invalid. Preserve its failing evidence.
This exception does not waive other reference failures, review independence,
native conformance or the PRD's remaining gates.

**Revisit:** if these references enter actual supported canonical content, if a
real user reports the failure, or when reference preservation is revisited.

**Evidence:** work `PRD-product-coach-v4-harness-adapters-01`,
`S2-review-4.json` finding `S2-R4-F01`, its independent boundary results, and
`S2-url-start-verification.json`. Stakeholder disposition:
`.productcoach/decision-logs/PRD-product-coach-v4-harness-adapters-01/KD-ADP-001-accepted.md`.
