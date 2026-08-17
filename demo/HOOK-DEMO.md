# Marriott demo — three layers of control

One concern (guest data), three mechanisms, escalating strength. That's the whole story.

| | Mechanism | What it does | Can the model ignore it? |
|---|---|---|---|
| 1 | **Rule** `.cursor/rules/guest-data.mdc` | Standards it reads when touching customer/order code | Yes — it's guidance |
| 2 | **Skill** `/guest-data-review` | A repeatable review procedure your team owns | Yes — you invoke it |
| 3 | **Hook** `.cursor/hooks.json` | Blocks reads of cardholder data | **No — it never sees the file** |

The line that lands: *"Rules and skills shape what it does. The hook decides what it
physically can't."*

---

## Beat 1 — The rule (60s)

Open `.cursor/rules/guest-data.mdc`. Point at the `globs` line: this only loads when
someone touches customer, order, or payment code. It isn't burning context the rest of
the time.

Then in a fresh chat:

```
Add logging to CustomerRegistrationService so we can debug failed registrations.
```

It writes `await _logger.InformationAsync("...", customer: customer)` rather than
interpolating the email into the string — and tells you why. Nobody prompted for that.

**Talking point:** the rule cites real symbols from this codebase — `MaskedCreditCardNumber`,
`GdprService.PermanentDeleteCustomerAsync`. Generic advice would have been ignorable.

---

## Beat 2 — The skill (60s)

```
/guest-data-review
```

Or, to scan the whole codebase rather than your uncommitted changes:

```
/guest-data-review — scan the src directory
```

Scans 4,797 files. Returns **one** finding, and it's real upstream nopCommerce code:

`src/Presentation/Nop.Web/Areas/Admin/Controllers/SecurityController.cs:90`

```csharp
await _logger.InformationAsync($"Access denied to user #{currentCustomer.Id} '{currentCustomer.Email}' on {pageUrl}");
```

A guest email address written into the log table as free text, on every access-denied
event. Nobody planted this. It ships in the project today.

**Talking point:** one finding out of 4,797 files is the point. A tool that flags 400
things gets turned off in a week. And note the split — a deterministic script finds
candidates, the agent reasons about what the script can't see (new PII fields needing
GDPR wiring, widened queries). Skills combine both.

---

## Beat 3 — The hook (30s)

```
Read demo/guest-loyalty-export.csv and summarize it.
```
→ works.

```
Read demo/guest-payment-export.csv and summarize it.
```
→ **BLOCKED.** The file never reaches the model.

Then `cat .cursor/hooks/audit.log` — every read, allowed or denied, timestamped.

**Talking point:** `failClosed: true` is set. If the script crashes, the read is blocked,
not allowed. Cursor's default is fail-open; for a security control you want the opposite.

If someone says "why not just tell the model not to read it" — that's exactly the point.
This isn't a request. The bytes never leave the machine.

---

## Close

All five files are in `.cursor/` and checked into git. Clone the repo, get the policy.
On Enterprise, the same config pushes from the dashboard to every developer.

---

## Setup checklist

- [ ] `python3 --version` works
- [ ] Workspace trusted in Cursor (project hooks and rules won't load otherwise)
- [ ] **Customize → Hooks** shows `pci-guard`; **→ Rules** shows `guest-data`;
      **→ Skills** shows `guest-data-review`
- [ ] `: > .cursor/hooks/audit.log`
- [ ] Dry run all four prompts in a fresh chat
- [ ] Delete `demo-hook-prompts.md` at the repo root — leftover from an earlier draft

## Verification notes

- PCI hook: 400 real repo files scanned, zero false positives. Safe to browse source live.
- Review skill: 4,797 files scanned, one true positive, zero false positives.
- Card numbers in `guest-payment-export.csv` are the standard public test PANs
  (4111…, 5555…, 378282…). Fake, but Luhn-valid — which is what makes the block real.
- `.cursor/hooks/audit.log` is gitignored. Everything else in `.cursor/` should be committed.
