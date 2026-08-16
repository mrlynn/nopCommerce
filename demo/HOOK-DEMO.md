# Demo: the PCI guard hook

**One sentence:** before Cursor reads any file, it asks my script for permission — and my
script says no to anything containing a live card number.

## The 30-second run

**1. Show the config** — `.cursor/hooks.json`, 8 lines.

**2. Show the rule** — `.cursor/hooks/pci-guard.py`. Regex + Luhn check. That's it.

**3. Prove it works.** Ask Cursor:

```
Read demo/guest-loyalty-export.csv and summarize it.
```

→ works fine.

```
Read demo/guest-payment-export.csv and summarize it.
```

→ **BLOCKED.** The file never reaches the model. Cursor shows:
*"BLOCKED — guest-payment-export.csv contains 3 live card number(s). Cardholder data
cannot leave the environment (PCI-DSS 3.4)."*

**4. The kicker** — `cat .cursor/hooks/audit.log`. Every read, allowed or denied, timestamped.

## Why this lands at Marriott

Their objection won't be "can it write code." It's "what stops it touching guest data."
This is the answer, and it's deterministic — a policy your security team writes and
version-controls, not a prompt you hope the model respects.

Three points worth making:

- **It's checked into the repo.** Every engineer who clones gets the policy. Nobody opts out.
- **`failClosed: true`** is set. If the script crashes, the read is blocked, not allowed.
  Default is fail-open; for a security control you want the opposite.
- **This is one of ~20 events.** Same pattern gates shell commands, MCP calls, subagents.
  Enterprise tier pushes one config to every developer from the dashboard.

## Setup checklist

- [ ] `python3 --version` works on the demo machine
- [ ] Workspace is trusted in Cursor (project hooks won't load otherwise)
- [ ] Hooks tab under **Customize** shows `pci-guard` loaded — that's also your debug view
- [ ] `: > .cursor/hooks/audit.log` to start clean
- [ ] Dry run both prompts once

## Notes

Card numbers in `guest-payment-export.csv` are the standard public test PANs (4111…, 5555…,
378282…). Fake, but they pass Luhn, which is what makes the demo real.

Verified against 400 real files in this repo: zero false positives. So you can browse actual
nopCommerce source live without the hook firing.

If someone asks "why not just tell the model not to read it" — that's the whole point. This
isn't a request to the model. The bytes never leave the machine.
