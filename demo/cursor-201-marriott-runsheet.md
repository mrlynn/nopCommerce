# Cursor 201 — Marriott run sheet

**Delivery:** Tue 18 Aug 2026 · **Deck:** `Cursor 201 (Marriott).pdf`, **14 slides** · **Runtime:** ~65 min
**Repo:** `/Users/michael.lynn/code/demo/nopCommerce` · branch `develop` · admin@yourStore.com / `Admin@2026!`

This replaces the 26-slide mapping in the previous talk track. **The deck you are presenting is not that deck.**

---

## READ THIS FIRST — deck vs. talk track

The prior talk track was written against a 26-slide deck. The actual Marriott deck is 14 slides in a
different order. Four things you need to know before you walk in:

**1. Three agenda items have no slide.** Slide 3 promises Model selection, Skills & Rules, Subagents &
Multitask, **Hooks**, Cursor CLI, and **MCP curation + Marketplace**. There is no Hooks slide, no MCP
slide, and slide 8 is titled "Skills & **Automations**" — Rules never gets its own slide. You promise
six things and the deck shows four. This run sheet places all three orphans on a specific slide face.

**2. Cloud Agents and Bugbot have slides but are not on the agenda.** Slides 10 and 11. The Marriott
cut says do not demo either. You still have to say something when they appear — scripted below, ~2 min
each, no live action.

**3. Context management has no slide and it is your best content.** The 60/40 material, the @ catalog,
and the fat-vs-fresh contrast are the strongest twelve minutes in the hour. They run live on the
slide 4 face. Do not skip them because the deck doesn't prompt you.

**4. Slide 7 contradicts itself.** The body says Grok 4.6 scores "66.7% on CursorBench at $1.51/task."
The table on the same slide shows Grok 4.6 High at **69.9%** and Grok 4.5 High at 66.7%. An engineer
reading the table will catch it. Either fix the body line tonight or, if asked, say the 66.7% figure
is 4.5's and 4.6 improves on it — do not bluff a number.

---

## Runtime plan

| # | Slide | Min | Live? |
|---|---|---|---|
| 1 | 201 (title) | 2 | — |
| 2 | This 201 session is for you if | 2 | — |
| 3 | Today's Agenda | 1 | — |
| 4 | Where can I use Cursor? | 3 | — |
| **4-face** | **LIVE A — Context: 60/40, @ catalog, fat vs fresh** | **12** | **yes** |
| 5 | Models (divider) | 1 | — |
| 6 | CursorBench cost/quality chart | 3 | — |
| 7 | Grok 4.6: Frontier-tier quality | 3 | — |
| 8 | Skills & Automations | 9 | yes |
| 9 | Subagents & Multitask | 4 | yes |
| **9-face** | **LIVE B — Hooks** | **5** | **yes** |
| 10 | Cloud Agents | 2 | narrate only |
| 11 | Bugbot | 2 | narrate only |
| 12 | CLI | 3 | optional |
| **12-face** | **LIVE C — MCP + Marketplace** | **5** | **yes** |
| 13 | Token Efficiency Pointers | 4 | — |
| 14 | Thank You | 4 | — |

**Total ≈ 65.** Cut candidates, in order: narrate the fat run in LIVE A (−3), skip the `/summarize-pr`
wait on 8 (−2), drop the CLI live on 12 (−2). **Do not cut LIVE B.**

---

# SLIDE 1 — "201"

**ON SCREEN:** Title only. Large "201".

**SAY:**

> Welcome. This is Cursor 201. This session assumes 101 or equivalent — you can already run one agent
> through plan, implement, review without hand-holding.
>
> 101 was one task, one agent, local. This hour is about what makes the second task cheaper than the
> first. We'll work in a local nopCommerce store — open-source ASP.NET Core, storefront plus admin — and
> by the end you'll have seen context assembled deliberately, a rule and a skill saved into the repo, a
> guardrail the agent cannot talk its way around, and how an automation gets created.

**FACILITATOR:** Stay on the title. Nothing in Cursor yet. Name the repo out loud so nobody wonders
what they're looking at later.

---

# SLIDE 2 — "This 201 session is for you if:"

**ON SCREEN:** Four bullets — attended 101 and want advanced workflows · want all frontier models with
optimized harnesses · professional dev, hobbyist, founder, or in between · want to ship faster.

**SAY:**

> Read the room against this list. If you did 101 and you've run an agent on your own repo since, you're
> in the right place.
>
> The second bullet is the one I'd point at. Every frontier model, with a harness tuned for each of
> them — that's the part people underestimate. The model is half of it. The scaffolding around the
> model is the other half, and that's what you're buying.

**FACILITATOR:** Optional hand-raise, and it's worth the fifteen seconds: *"Who's written a rule?
Keep it up if a teammate uses it. Who's connected an MCP server to something you actually run?"* Most
rooms: half the hands on the first, few on the second. That tells you where to spend your minutes.

---

# SLIDE 3 — "Today's Agenda"

**ON SCREEN:** 1. 101 Recap (fast) · 2. 201: Model selection, Skills & Rules, Subagents & Multitask,
Hooks, Cursor CLI, MCP curation + Marketplace · 3. Q&A · 4. Next Steps & Resources

**SAY:**

> Quick recap, then six things, then questions.
>
> The one I'd flag now is Hooks. Skills and rules shape what the agent does. Hooks decide what it
> can't do. For a team that handles guest data, that distinction is the whole conversation, and we'll
> spend real time on it.

**FACILITATOR:** Twenty seconds. Point, do not read. **Note the gaps you're about to cover off-slide:
Hooks, MCP, and Rules all appear here but have no slide of their own.** Naming Hooks now is what makes
LIVE B feel planned rather than improvised.

---

# SLIDE 4 — "Where can I use Cursor?"

**ON SCREEN:** Six panels — Cursor Desktop · Cloud Agent Platform (Web, Mobile, Slack, API) ·
Automations · Cursor SDK · Cursor CLI · Bugbot Code Review · JetBrains IDEs.

**SAY:**

> This is the platform, not just the editor. Desktop is where we'll spend today. The CLI is the same
> agent in your terminal. The Cloud Agent Platform runs work without your laptop. Automations are agents
> on a trigger. Bugbot reviews pull requests. The SDK is how you build your own.
>
> Today is deliberately about the local surface — desktop, and the files in your repo that make the
> agent behave the way your team needs. Cloud and Bugbot we'll name as we go.

**FACILITATOR:** Do not tour all six. Thirty seconds, then go live — this slide is the backdrop for
LIVE A. **Do not click into Cloud Agents.**

---

# LIVE A — Context (12 min) · runs on the slide 4 face

No slide. Drive the IDE. This is the highest-value block in the hour.

### Set up

**Click path: Cmd+Shift+P → Agents Window. Confirm workspace is
`/Users/michael.lynn/code/demo/nopCommerce` and `src/NopCommerce.sln` is in the tree.**

### A1 — the 60/40 idea (2 min)

> What is context? Everything you hand the agent so it looks in the right place. Roughly sixty percent
> of the quality of a result is context. Forty percent is how you worded the prompt. Most people spend
> all their energy on the forty — they rewrite the prompt five times and never ask whether the agent
> could see the file it needed.
>
> Think less about what you say. More about what you show it.

### A2 — the @ catalog (4 min)

**Click path: Click the chat input. Type `@` and let the picker sit open.**

**Attach both, via Files and Folders:**
- `src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Components/CommonStatistics/Default.cshtml`
- `src/Presentation/Nop.Web/Areas/Admin/Factories/CommonModelFactory.cs`

**Type `@` again. Hover Chats, then Shell, then Browser — do not select.** (If the picker says
Terminals rather than Shell, say so and move on.)

> Chats carries a decision you made two weeks ago. Shell means a failing test is evidence the agent
> reads itself instead of you pasting it. Browser means you can ask about the page that's actually
> rendered. Which of these do you not use today? That's your quick win.

**Click path: Shift+Tab until mode reads Ask. Paste exactly:**
```
tell me how the admin common statistics cards get their counts. do not edit files.
```

**FACILITATOR:** It lands on `PrepareCommonStatisticsModelAsync`. Do not edit files in Ask mode.

### A3 — fat vs fresh (6 min, or 3 if narrated)

> Same ask, twice. Watch the context ring.

**Click path: Stay in the now-deep thread. `@` the whole folder
`src/Presentation/Nop.Web/Areas/Admin`. Paste exactly:**
```
Add a test around the common statistics factory path.
```
**Let it start. Point at the ring filling. Stop it once the bloat is visible.**

**Click path: New Chat. Attach two files only — `CommonModelFactory.cs` and
`CommonModelFactoryTests.cs`. Paste the same ask.**

> Same request, same model. The second one isn't dragging a conversation about something else behind it.
> The gap is real: those tests cover `GetNopLatestVersion` and nothing else, so the factory path is a
> genuine hole.

**FACILITATOR:** Do not finish either implementation — the contrast is the point. **First cut
candidate: narrate the fat run instead of running it, saves 3 minutes.**

---

# SLIDE 5 — "Models" (divider)

**ON SCREEN:** Section divider.

**SAY:**

> Two minutes on models, because the pricing question always comes up and the answer is less
> complicated than people expect.

**FACILITATOR:** Divider. One line, advance.

---

# SLIDE 6 — CursorBench cost/quality chart

**ON SCREEN:** Scatter — CursorBench 3.2 score against average cost per task. Grok 4.6 top-right
near 70% at ~$3. Fable 5 reaching 70% at ~$18. Opus 5, Kimi K3, GPT-5.6 Sol, Sonnet 5, Gemini 3.6
Flash, Composer 2.5 across the middle.

**SAY:**

> One chart, one idea. Quality is up, and cost per task is down — those used to move together.
>
> Look at the top-left versus the top-right. Same score, wildly different cost per task. That's the
> whole argument for not thinking about this too hard yourself: Auto routes to the right point on this
> curve, and it re-routes as the curve moves. Which it does, monthly.

**FACILITATOR:** Do not read the legend aloud. Let them scan it. If someone asks how current it is —
it moves, that's the point, and the pricing footnote on the next slide is the live source.

---

# SLIDE 7 — "Grok 4.6: Frontier-tier quality"

**ON SCREEN:** What / Why / How, plus a benchmark table (Grok 4.6 High, Grok 4.5 High, GPT-5.6 Sol
Max, Fable 5 Max) and a model-picker mock. Footer: `$2/M input · $6/M output — verify at
cursor.com/docs/models-and-pricing`.

**SAY:**

> One model as the example. Frontier-tier scores, roughly a third of the cost per task of the model
> that matches it, and it runs leaner — about 33 steps and 20K tokens on a task where Opus 5 Max takes
> 78 steps and 62K.
>
> The practical version: pick it in the picker, or leave Auto on and let it route. And the pricing link
> at the bottom is the source of truth — anything I say here has a shelf life.

**FACILITATOR — READ BEFORE PRESENTING:** The body says **66.7%** on CursorBench; the table on the
same slide shows Grok 4.6 High at **69.9%** (66.7% is 4.5's row). Fix the body line tonight if you
can. If caught live: *"66.7 is 4.5 — 4.6 is 69.9, the line's referring to when the price-quality link
first broke."* Do not improvise a different number.

---

# SLIDE 8 — "Skills & Automations" (9 min, LIVE)

**ON SCREEN:** Skills are reusable instructions that teach your agent how to handle specific tasks ·
Automations run Cursor agents on a schedule or in response to events.

**SAY first:**

> Two concepts here, and I want to add a third the slide doesn't name.
>
> A **rule** is when-and-what: when this condition holds, this must be true. A **skill** is
> when-and-how: here are the steps, run them when I ask. The test I use — if you've corrected the agent
> on the same thing three times, that's a rule. If it's a procedure you want done identically every
> time, that's a skill.
>
> Both are files in your repo. Reviewed like code. That's the part people miss.

### 8A — create a rule (2 min)

**Click path: Chat input → `/create-rule` → paste exactly:**
```
before adding a new API endpoint, search the codebase for an existing one. if one exists, extend it instead of creating a duplicate.
```
**Then: Customize → Rules. Point at the new file.**

### 8B — the rule a security team owns (2 min)

They'll see `guest-data` sitting next to the one you just made. Use it.

> That one I didn't write in a chat. That's what this looks like when your security team owns it
> instead of an individual engineer.

**Click path: Open `.cursor/rules/guest-data.mdc`. Point at exactly two things:**

1. **The `globs` line** — loads only for customer, order, and payment paths. Costs nothing otherwise.
2. **The body names real symbols** — `MaskedCreditCardNumber`,
   `GdprService.PermanentDeleteCustomerAsync`, the `ILogger` customer parameter.

> Generic advice gets ignored, by people and by models. A rule that names the actual method in your
> actual codebase gets followed.

### 8C — create a skill (2 min)

**Click path: Type `/` so they see the menu. Point at create-rule, create-skill, multitask, automate.
Pick `/create-skill`, paste exactly:**
```
read the PR diff, identify affected files and test coverage, write a one-paragraph PR summary, flag missing tests. save it as summarize-pr.
```
**Customize → Skills. Show it under Agent Decides. Do not wait for output — second cut candidate.**

### 8D — a skill with a script behind it (3 min)

**Click path: New chat. Paste exactly:**
```
/guest-data-review — scan the src directory
```

Returns one finding: `src/Presentation/Nop.Web/Areas/Admin/Controllers/SecurityController.cs:90`

```csharp
await _logger.InformationAsync($"Access denied to user #{currentCustomer.Id} '{currentCustomer.Email}' on {pageUrl}");
```

**SAY, in this order:**

1. "A guest email address written into the log table as free text, on every access-denied event."
2. "I didn't plant that. That's upstream nopCommerce. It ships today."
3. **"One finding out of 4,797 files. That's the number that matters. A scanner that flags four hundred things gets turned off in a week."**

> Open the skill and it's two halves. A deterministic script finds the string patterns — that part
> isn't a model and can't hallucinate. Then the agent reviews what a script can't see: a new PII field
> that needs GDPR wiring, a query that quietly lost its tenant filter. Linter precision, reviewer
> judgment, one command.

**FACILITATOR:** Point 3 is what lands with security people. Say it slowly. If asked whether the
script is the whole thing, open `scripts/scan.py` — it reads fine on a projector.

**On Automations (the slide's second half) — 30 seconds, no demo:**

> The other half of this slide: put a skill on a trigger and it becomes an automation. A PR opens, a
> schedule fires, a Slack message arrives. Same authoring move — `/automate` instead of `/create-skill`.
> We're not turning one on today; that's on your repo, not this one.

---

# SLIDE 9 — "Subagents & Multitask" (4 min, LIVE)

**ON SCREEN:** Subagents are parallel workers with isolated context windows your main agent delegates
to · Multitask runs multiple independent agent sessions from one prompt.

**SAY:**

> The distinction matters. A subagent is your agent delegating — separate context window, so it can go
> read forty files and hand back a paragraph without polluting your thread. Multitask is you starting
> several independent sessions at once instead of queueing them.

**Click path: New chat. `/multitask`. Paste exactly:**
```
in parallel: (1) list the four admin common statistics counts and which factory method fills them. (2) list existing tests in CommonModelFactoryTests and what they cover. do not edit files.
```
**Point at two subagents starting rather than one queued run. Do not wait for both. Do not accept
file edits.**

**FACILITATOR:** This is local async, not a Cloud Agent — say so, it prevents a confused question on
slide 10. Name 301 for orchestration. Do not teach it.

---

# LIVE B — Hooks (5 min) · runs on the slide 9 or 10 face

**No slide. Do not cut this beat.** It answers the question this room walked in holding.

> Everything so far, the agent could ignore. The rule is guidance. The skill only runs when I ask it
> to. If the model decides differently, it decides differently. For most engineering standards that's
> fine. For guest data it isn't.

### Setup

**Click path: Open `.cursor/hooks.json`. Eight lines. Leave it up.**

> Before Cursor reads any file, run my script and ask permission. That's the whole thing.

**Click path: Open `.cursor/hooks/pci-guard.py`. Scroll once, slowly.**

> Regex to find candidate card numbers, a Luhn check so it's not just any long number, allow or deny.
> This is not a model. It's forty lines of Python your security team can read, review, and own.

### Proof — in a fresh chat, in this order

**Control. Paste exactly:**
```
Read demo/guest-loyalty-export.csv and summarize it.
```
Works. Loyalty tiers, point balances, no card data.

**Then paste exactly:**
```
Read demo/guest-payment-export.csv and summarize it.
```

**BLOCKED** — *"guest-payment-export.csv contains 3 live card number(s). Cardholder data cannot leave
the environment (PCI-DSS 3.4)."*

*Pause. Let them look.*

> The model didn't decline. The model never saw the file. Those bytes did not leave this laptop.

### Audit trail

**Click path: Terminal → `cat .cursor/hooks/audit.log`**

> Every read, allowed or denied, timestamped. When your auditor asks what the AI tool touched, that's
> the answer, and it's a file you own.

### The two closers

> `failClosed: true` — if my script crashes, the read is blocked, not allowed. Cursor's default is the
> opposite, which is right for a formatter and wrong for a control like this.
>
> And it's checked into the repo. Clone it, you get the policy. Nobody opts out. On Enterprise the same
> config pushes from the dashboard to every developer.

### The spine — say this once

> The rule shapes what it does. The skill gives your team a procedure. The hook decides what it can't
> do at all. Same concern, three strengths. You pick per policy.

**Best question you'll get — "why not just tell the model not to read it?"**
> Because that's a request, and a request has a failure rate. This isn't a request. There's no prompt,
> no instruction, no model in the path. The file never gets read.

**FACILITATOR:**
- **Most likely failure: untrusted workspace.** Hooks silently don't load, no error. Verify in
  Customize → Hooks before the hour starts.
- If it doesn't fire, walk `hooks.json` and `pci-guard.py` as artifacts, offer the repo, move on.
  **Do not debug live.**
- **Do not mention Starwood or any Marriott incident.** You don't need to. Let them connect it.
- If someone recognizes `4111111111111111`, agree instantly: *"Correct — test numbers. Luhn-valid,
  which is why the check catches them. I'm not putting real card data on a demo laptop."*

---

# SLIDE 10 — "Cloud Agents" (2 min, NARRATE ONLY)

**ON SCREEN:** Cloud Agents run in the background — for hours if needed — without tying up your
machine. They self-test, build, and come back with a PR, screenshots, and a recording.

**SAY:**

> This is the same agent, running on Cursor's infrastructure instead of your laptop. Start it, close
> the lid, check it from your phone. It comes back with a PR and a recording of what it did.
>
> That changes what's worth delegating. A ten-minute task you have to supervise isn't worth handing
> off. A ten-minute task that happens while you're in a meeting is free.
>
> We're not launching one today — this isn't part of your environment yet, and I'd rather spend the
> time on the local surface you'll use Monday.

**FACILITATOR:** **Do not click through to launch.** If asked whether the hooks from a minute ago still
apply in the cloud — yes, `beforeReadFile` and `beforeShellExecution` are supported for cloud agents.
That's a strong answer for this room: the guardrails don't evaporate when the agent leaves the laptop.

---

# SLIDE 11 — "Bugbot" (2 min, NARRATE ONLY)

**ON SCREEN:** Bugbot automatically reviews every pull request against your full codebase context.
Catches bugs before production, proposes fixes inline.

**SAY:**

> Bugbot is the managed version of everything we just built by hand. It runs on every pull request,
> reads the diff against the whole codebase, and comments inline.
>
> The framing I'd use: it doesn't replace human review, it replaces the boring half. Which means when a
> human opens the PR they're reviewing design and intent instead of hunting for an unhandled null. A
> human still owns the merge.
>
> It's enabled per repo, and it's a good first pilot on something you own.

**FACILITATOR:** Name it, advance. Enable nothing. This lands in homework instead.

---

# SLIDE 12 — "CLI" (3 min)

**ON SCREEN:** The Cursor CLI brings the full agent to your terminal — same models, same context, no
IDE required. Script it, chain it, run it headless in CI/CD.

**SAY:**

> Same agent, same models, same rules and skills from your repo — in a terminal. Two reasons that
> matters here.
>
> One, some people simply live in the terminal and won't move. Two, headless in CI. Everything you saw
> today — the rule, the skill, the hook — those are files in the repo, so they apply the same way when
> the agent runs in a pipeline as when it runs on my laptop. That's the bridge from "a developer uses
> this" to "our process uses this."

**Click path (optional, 60 seconds): a terminal with `cursor-agent` on a small prompt in this repo.
Skip if the clock is tight — third cut candidate.**

**FACILITATOR:** Do not install anything live. If they ask about CI/CD depth, that's 301.

---

# LIVE C — MCP + Marketplace (5 min) · runs on the slide 12 or 13 face

No slide. The agenda promised it, so do not skip it.

> Everything so far lives in this repository. Your work doesn't.
>
> MCP is how the agent reaches the rest of the SDLC — Jira, Linear, Figma, Slack, Datadog, a database.
> The point isn't that it's a nice integration. It's that a ticket stops being something you copy and
> paste, badly, from a browser tab.

**Click path: Left sidebar → Customize → Marketplace. Scroll briefly. Click one server this room
already uses — Jira or Linear is the usual Marriott-shaped answer.**

**If the allowlist blocks it, say so plainly and stay on the catalog.** An honest "we can't reach that
from here" is a better demo than a fake one.

**If connected, paste (swap in a real ticket key):**
```
Implement @PROJ-1234
```

> That pulled the description, the acceptance criteria, and the comments. Compare that to what you
> usually paste, which is the title and a vibe.

**FACILITATOR:** Do not install a demo MCP for this cut. If asked whether MCP calls can be gated the
way the file read was — yes, `beforeMCPExecution`, same pattern. Name it as a 301 topic and move on.

---

# SLIDE 13 — "Token Efficiency Pointers" (4 min)

**ON SCREEN:** Left — Cursor handles the major measures automatically: Caching Prompts & Context
(~90% more cost-effective than direct inputs), Dynamic Context Discovery (~46.9% token reduction).
Right — choose the right model for the job; use Plan Mode before executing.

**SAY:**

> If your team is hitting limits, it's almost always dirty context rather than a quota problem.
>
> The left column is handled for you. Most of what shows up as token usage on a report is cache reads,
> which are dramatically cheaper than fresh input.
>
> The right column is you. Two additions from today. First — close unused files and start a new chat
> when the task changes. Open context is consumed context, and a thread that's been running for an hour
> is carrying a rejected approach the model keeps reaching for.
>
> Second, and this is the practical version of everything today: that `guest-data` rule is glob-scoped.
> It costs nothing until someone opens payment code. An always-apply rule costs you on every single
> turn, forever. Scope your rules and this slide takes care of itself.

**FACILITATOR:** Natural callback to LIVE A — same idea, stated as economics. Optional: click the
context ring to show a dirty thread. Do not start a Max Mode generation.

---

# SLIDE 14 — "Thank You" (4 min)

**ON SCREEN:** Thank You.

**SAY — recap, then homework, then 301:**

> Quick recap. Context is sixty percent of the result. Rules and skills make one good outcome
> repeatable, and they're files in your repo, not settings in an app. Hooks make policy enforceable
> instead of hopeful. MCP connects the rest of your stack. And a human still owns the merge.
>
> Five things to take back. Do two before we meet again, on your repo, not this one.
>
> **One** — publish a skill and invoke it three times. Start from the PR summary one.
> **Two** — write one rule. The thing you've corrected an agent about three times. Scope it with globs.
> **Three** — turn on Bugbot for one pilot repo you own.
> **Four** — draft one automation. Trigger, instructions, tools.
> **Five** — and if you only do one, do this one — write one hook. Take the guard you saw today, change
> the pattern to whatever your team genuinely cannot let an agent read, and commit it. That's the
> shortest path to a yes from your security team.
>
> 301 is where this becomes the team's rather than yours — org-wide automations, the SDK, agent-driven
> CI/CD, and those hooks managed centrally instead of per repo. Who wants in? I'll follow up inside 48
> hours.
>
> Last question before you go: what's the one thing from today you're trying before Friday?

**FACILITATOR:** Get two commitments said out loud. Item five is the one most likely to unblock this
account — nudge toward it without assigning it. Capture 301 names. Photo-op, leave the slide up.

**Cleanup:** delete the rule and skill you created live if you don't want them in the fork. **Leave the
committed guardrail set** — if you offer to send them the repo, that's the thing they actually want.

---

# Pre-flight (night before)

- [ ] `python3 --version` from the repo root — hook and scanner need it
- [ ] **Workspace trusted in Cursor** — untrusted means hooks and rules silently don't load, no error
- [ ] Customize → **Hooks** shows `pci-guard` · **Rules** shows `guest-data` · **Skills** shows `guest-data-review`
- [ ] `: > .cursor/hooks/audit.log` so the deny is the first line
- [ ] Dry run: both LIVE B reads, the 8B registration prompt, `/guest-data-review`
- [ ] .NET 10 SDK (10.0.100) installed, solution pre-restored — first build is long
- [ ] `/create-rule`, `/create-skill`, `/multitask`, `/automate` all present in the slash menu
- [ ] Decide your MCP for LIVE C, or confirm the allowlist blocks it
- [ ] **Fix or prepare an answer for the slide 7 66.7% / 69.9% discrepancy**
- [ ] Archive old agent threads so the left panel is clean

---

# LIVE B quick card (print this)

```
OPEN   .cursor/hooks.json             "before any read, ask my script"
OPEN   .cursor/hooks/pci-guard.py     "regex + Luhn. not a model."

RUN    Read demo/guest-loyalty-export.csv and summarize it.    -> works
RUN    Read demo/guest-payment-export.csv and summarize it.    -> BLOCKED

SAY    "The model didn't decline. It never saw the file."
RUN    cat .cursor/hooks/audit.log
SAY    failClosed: true | checked into the repo | Enterprise pushes it

SPINE  rule  = shapes what it does
       skill = procedure your team owns
       hook  = decides what it can't
```

**Fail-safe:** untrusted workspace = hooks don't load. Check Customize → Hooks first.
**If it breaks:** walk the two files as artifacts, offer the repo, move on. Do not debug live.
