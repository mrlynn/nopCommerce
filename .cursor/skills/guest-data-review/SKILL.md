---
name: guest-data-review
description: Reviews code changes for guest PII and cardholder data exposure before they merge. Use when reviewing a diff, preparing a PR that touches customer, order, or payment code, or when the user asks for a privacy, PCI, or guest-data review.
---

# Guest data review

Check whether a change leaks guest personal data or cardholder data.

## Run the scan first

```bash
python3 .cursor/skills/guest-data-review/scripts/scan.py
```

With no argument it scans uncommitted changes. Pass a path to scan a directory or a
single file instead.

The scan is deterministic and catches three things: full PAN or CVV references,
PII interpolated into log messages, and PII interpolated into exception messages.

## Then review what the scan cannot see

The script catches string patterns. You catch intent. After running it, read the
changed files and check:

1. **New fields on `Customer` or `Address`.** If a change adds a property holding
   personal data, `GdprService.PermanentDeleteCustomerAsync` must be updated to erase
   it. A deletion request that silently misses a field is a regulatory problem.

2. **New admin grids, exports, or API responses.** Does the model expose a field the
   customer-facing view deliberately masks? Compare against `MaskedCreditCardNumber`
   usage elsewhere.

3. **Widened queries.** A `GetAll...Async` that drops a store or customer filter can
   turn a scoped read into a cross-tenant one.

4. **New third-party calls.** Anything that sends customer data to an external service
   needs to be named explicitly in your summary, whatever the destination.

## Report

Write findings as a short list. For each: file and line, what is exposed, and the
concrete fix. Separate blocking issues from advisory ones — a full PAN in a log is
blocking, a slightly broad query is advisory.

If the scan and the review both come back clean, say so plainly in one line. Do not
manufacture findings to seem thorough.
