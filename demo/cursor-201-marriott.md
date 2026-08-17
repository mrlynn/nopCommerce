# **Cursor 201: Expanding Agentic Capabilities**

This is the Marriott cut. Local nopCommerce. Rules, skills, hooks, MCP, and one automation. Walk /automate and cursor.com/automations on slides 16-19. Do not activate a run. Do not launch a Cloud Agent. Generic source remains the FlyLo talk track.

**Status:** Draft for Marriott delivery Tue 18 Aug 2026
**Author:** Michael Lynn
**Source:** This is a CUT of generic 201, not the source. Do not copy these live actions back into the canonical talk track.
**Runtime:** about 65 minutes with the hooks beat. See the runtime trade below.
**Audience:** Software engineers, developers, tech leads, founders, and EMs who already run one agent (101 or equivalent)
**Prerequisites:** Can run Plan, Implement, Review on their own repo without hand-holding. If not, 101 first.

**Click path: When this text is present, this defines exactly what you should do. Sections without this do not have specific actions.**

This page is for the ADM or FE running the hour. The header and the facilitator notes talk to you. The numbered beats are what you say to the engineers in the room. Stay in order. Do not turn the first half into a feature tour.

This is a CUT of generic 201, not the source. Live work is a local nopCommerce store, an open-source ASP.NET Core shop. After this hour they assembled context, saved a rule and a skill, saw a hook enforce a policy the model cannot talk its way around, pulled work through MCP, and saw how an automation is created. 201 stack: rules, skills, hooks, MCP, automations. 301 is org-wide automations, SDK, agent-driven CI/CD, sub-agent orchestration. You walk one automation on slides 16-19. You do not activate it. You do not launch a Cloud Agent. Homework is on their repo, not on this fork.

Deck (do not edit): https://docs.google.com/presentation/d/193TMBNONev3uctQs_gU3wvdgvdB4hjbRvofjSA3grZE
26 slides. The number beats 1-26 to match the deck. Ray wrote notes for slides 1-2, 5-6, 8, 11-15 only. For empty-note slides, the spoken lines below come from the slide body plus this cut. 301 enroll, homework, and the photo-op close live on slides 24-26.

**Hooks have no slide.** Beat 12A runs on the slide 12 or 13 face while you drive the IDE. Do not edit the deck to add one.

---

## **FACILITATOR: read this before anything else (changed since last draft)**

**The "repo starts empty" premise is no longer true.** `.cursor/` now contains a committed hook, two skills, and a rule. Slides 11 and 12 said greenfield. Rewrite that line in your head:

- **Drop the greenfield framing.** Slides 11 and 12 still work — creating a *new* rule and a *new* skill live is the demo, and it does not require the folder to be empty. When you open Customize on slide 11 and they see `guest-data` already listed, that is a feature: *"we'll come back to that one."* It sets up 12A.
- **Alternative if you want the empty-tree moment back:** park the guardrails on a branch and switch for 12A only.
  ```
  git checkout -b demo/guardrails && git add .cursor demo && git commit -m "guardrails"
  git checkout develop                      # 11 and 12 run greenfield
  git checkout demo/guardrails              # before 12A
  ```
  Not recommended two days out. Branch-switching mid-demo is a failure mode with no payoff.

**Runtime trade.** 12A adds about four minutes. Buy it back by narrating the fat run on slide 9 instead of running it (saves 3) and skipping the wait on `/summarize-pr` output on 12 (saves 2). Slide 19 is already cut for Marriott.

**Why hooks are worth the four minutes in THIS room.** Marriott's blocker on agentic coding is not capability, it is guest data. They ran the Starwood breach. Do not raise that. Do not name it. You do not have to — the PCI beat answers the question they are already holding, and letting them connect it themselves is stronger than you saying it.

---

## **Live track (locked for this cut)**

Local repo: mrlynn/nopCommerce (public fork of nopSolutions/nopCommerce). Default branch develop. This will eventually be replaced by FlyLo - once it's complete.

Facilitator path: /Users/michael.lynn/code/demo/nopCommerce

Open: File, Open Folder on the checkout, then open src/NopCommerce.sln. Startup project is Nop.Web. Branch on the clone we have is develop.
Product: ASP.NET Core eCommerce, storefront plus admin. Public demo if needed: https://demo.nopcommerce.com and https://admin-demo.nopcommerce.com/admin
Layout you may point at: src/Libraries (Nop.Core, Nop.Data, Nop.Services), src/Presentation (Nop.Web, Nop.Web.Framework), src/Plugins, src/NopCommerce.sln. .NET 10 (net10.0, SDK 10.0.100). README still says .NET 9. That is stale. Version 5.00.0. SQL Server / Postgres / MySQL. Docker compose in the repo root.
Do not launch a Cloud Agent. Do not activate an automation. Walk /automate and cursor.com/automations on slides 16-19. Homework on the customer / Marriott repo, not on nopCommerce.

### **What is already in `.cursor/` (the 12A material)**

| Path | What it is | Beat |
|---|---|---|
| `.cursor/rules/guest-data.mdc` | Glob-scoped rule: guest PII and cardholder standards | 11, second beat |
| `.cursor/skills/guest-data-review/SKILL.md` | `/guest-data-review` — PII review procedure | 12, second beat |
| `.cursor/skills/guest-data-review/scripts/scan.py` | Deterministic scanner the skill runs | 12 |
| `.cursor/hooks.json` | Wires `beforeReadFile` to the guard, `failClosed: true` | 12A |
| `.cursor/hooks/pci-guard.py` | Regex + Luhn. Denies reads of files containing live PANs | 12A |
| `.cursor/hooks/audit.log` | Gitignored. Every read decision, timestamped | 12A |
| `demo/guest-payment-export.csv` | Test PANs. Triggers the block | 12A |
| `demo/guest-loyalty-export.csv` | No card data. Reads fine. The control | 12A |
| `.cursor/skills/run-nopcommerce-local/SKILL.md` | Pre-existing. Not part of the talk track | — |

Verified before delivery: PCI hook, 400 real repo files, zero false positives. Review skill, 4,797 files, one true positive, zero false positives.

---

## **The one idea this session teaches**

You are running this hour. The first sentence you say is not a product definition. They already sat down. 101 was one task, one agent, local. After this hour they assembled context, saved a rule and a skill, saw a hook enforce something the model cannot ignore, pulled work through MCP, and saw how an automation is created. 201 stack: rules, skills, hooks, MCP, automations. For this Marriott room we walk one automation and we do not activate it. They stay at the plan. That is why they sat down.

Skills, hooks, MCP, models, and automations get taught when the hour needs them, not as a tour beforehand. 301 is org-wide automations, SDK, agent-driven CI/CD, sub-agent orchestration. Name 301. Do not teach it.

**The spine of Act III.** Rules, skills, and hooks are the same concern at three strengths. Say this once, on 12A, and let it carry:

| | Mechanism | What it does | Can the model ignore it? |
|---|---|---|---|
| 1 | **Rule** | Standards it reads when it touches the relevant code | Yes — it is guidance |
| 2 | **Skill** | A repeatable procedure your team owns | Yes — you invoke it |
| 3 | **Hook** | Code that runs before the agent acts | **No — it never sees the file** |

The line: *"Rules and skills shape what it does. The hook decides what it can't."*

---

## **Objectives**

This session will help you:

* Spend 60 percent of the effort on context before writing the prompt, and know when to start a new chat.
* Create one project rule and one named skill, and invoke the skill.
* See the difference between a policy the agent should follow and a policy it cannot break, and know which one your security team actually needs.
* Open one MCP this room already uses (or name the allowlist block) and pull a real ticket or design if allowed.
* Walk one automation (/automate or cursor.com/automations). Do not activate it. Name Bugbot as the Cursor-managed automation. Homework is how they turn one on on a repo they own.
* Leave with two homework items said out loud, and one Skill candidate from the room if reverse demo ran.

---

## **Setup Instructions**

Do this the night before. 201 assumes they can already run one agent. Have /create-rule and /create-skill ready to invoke. Prefer one MCP this Marriott room already has. Pre-brief two reverse-demo champions if you have them. Know the MCP allowlist. Do not create a Cloud Agent environment. Do not pre-flight a Cloud Agent.

1. **Clone or open.** Open the repo. File, Open Folder on the checkout, then open src/NopCommerce.sln. Startup project is Nop.Web. Branch is develop.
2. **Cursor account.** No special org for this cut. Use the Cursor account you will present from. Open the Agents Window on this repo.
3. **MCP.** Do not install a pile. Prefer one server this Marriott room already has (Jira, Linear, or whatever is already connected). If allowlisted, use that on slide 14. Catalog walk is the fallback.
4. **Cloud Agent env.** Skip. Do not create one. Confirm you can open cursor.com/automations and that /automate appears in the Agents Window slash menu. Do not save and activate anything the night before that would fire overnight.
5. **Bugbot.** Do not enable anything in the customer session. Name it as the built-in automation on slides 18-19.
6. **Pre-flight.** Pre-install the .NET 10 SDK (10.0.100). First full solution build is long. Pre-restore on the laptop. Open the Agents Window. Confirm the @ picker works. Confirm /create-rule, /create-skill, /multitask, and /automate exist. Optional: have the public demo store in a browser tab for @ Browser. The talk track can run on the codebase alone.
7. **Hooks, rules, and skills pre-flight (NEW — do all five).**
   - `python3 --version` from the repo root. If it fails, `xcode-select --install`. The hook and the scanner use only the standard library.
   - **Workspace must be trusted.** Project hooks and rules silently do not load in an untrusted workspace. No error. They just never fire. This is the single most likely way 12A dies.
   - Customize → **Hooks** shows `pci-guard`. Customize → **Rules** shows `guest-data`. Customize → **Skills** shows `guest-data-review`. If any is missing, restart Cursor.
   - Dry run all four prompts (11 second beat, 12 second beat, both 12A reads) in a throwaway chat. Then close it.
   - `: > .cursor/hooks/audit.log` so the deny is the first line they see.
8. **Cleanup after.** Delete the rule and skill you created live if you do not want them left in the fork. Leave the committed guardrail set alone — it is the artifact.

## **Setup gotchas (facilitator, not spoken)**

* **Pre-install the .NET 10 SDK.** The first full solution build is long. Pre-restore on the laptop.
* The first run is the install wizard until App_Data/dataSettings.json exists. Docker compose in the repo root. Demo password in compose is nopCommerce_db_password.
* Optional public demo if the local store is not up: https://demo.nopcommerce.com and https://admin-demo.nopcommerce.com/admin
* Talk track can run on the codebase alone. Do not depend on a live site for Rules, Skills, Hooks, or MCP.
* License is NPL. Do not strip the powered-by footer in a demo.
* **The rule on 11 is glob-scoped.** It only attaches when the file in context matches customer, order, or payment paths. If you demo it against an unrelated file it will not fire and you will look wrong. Use the file named in the click path.

---

## **Act I: this is not 101**

### **1. Cursor 201**

Welcome. This is Cursor 201, Expanding Agentic Capabilities. This session assumes 101 Foundations or equivalent. 101 was one task, one agent, local. Today that becomes multiplicative. This is a local nopCommerce store, an open-source ASP.NET shop. We will assemble context, save a rule and a skill, put a hard boundary around what the agent is allowed to read, run two agents at once with /multitask, pull work through MCP, and create one automation. We will not turn the automation on in this room.

Facilitator: Stay on the title slide. Nothing in Cursor yet. Name the store.

### **2. Prerequisites**

You're ready if you've done 101 and you can run Plan, Implement, Review without hand-holding. If you're not there yet, you'll still get value, and 101 is the starting point. 201 is where rules, skills, hooks, /multitask, MCP, and automations compound. The last line matters most: you want reusable workflows.

### **3. Today's Agenda**

Recap, context, Rules plus Skills plus Hooks, /multitask, MCP, models, automations, then reverse demo. Reverse demo is the room teaching the room.

**Facilitator: Twenty seconds. Point, do not read. Customer Use Cases is on the agenda with no matching slide. Skip it unless you pre-built a story.**

### **4. The Cursor Ecosystem (LIVE, 1 min)**

Same platform you saw in 101: IDE, CLI, Agent UI, Cloud Agents, Skills and Subagents, Bugbot. 201 is rules, skills, hooks, /multitask, MCP, automations. We go deep on those. Point at Automations / Bugbot on the slide. We will walk one automation on slides 16-19. We are not launching a Cloud Agent in this room. 301 is where you operationalize org-wide automations.

Click path: If you are in the IDE, Cmd+Shift+P on Mac or Ctrl+Shift+P on Windows and Linux. Switch to Agents Window. Confirm the workspace is /Users/michael.lynn/code/demo/nopCommerce and that src/NopCommerce.sln is in the tree. Optional: open the public demo store in a browser tab so you can @ Browser later. Point at IDE, CLI, Agent UI, Cloud Agents, Skills, Automations, and Bugbot on the slide. Do not click Cloud Agents to launch.

---

## **Act II: context**

### **5. Context Management (60/40)**

60 percent of a great result is context quality. 40 percent is the prompt. Most people have been optimizing the wrong half. Next is the @ catalog, then budget, then a live contrast. Files first.

**Facilitator: Stay on the slide. Say the line. Pause. Let it land.**

### **6. 60/40 and the @ catalog (LIVE)**

Think less about what you say, more about what you show the agent. Before you write the prompt, spend 60 percent of your effort assembling the window. @ a file in this repo. That's it. The agent knows where to look. @ Chats carries a prior architecture decision. @ Shell: a test failure is live evidence. @ Browser: ask about the tab already open. Which of these do you not currently use? Those gaps are the quick wins.

**Click path: Agents Window on nopCommerce. Click the chat input.**

**Type `@` and attach these two files. Pick Files and Folders.**
**src/Presentation/Nop.Web/Areas/Admin/Views/Shared/Components/CommonStatistics/Default.cshtml**
**src/Presentation/Nop.Web/Areas/Admin/Factories/CommonModelFactory.cs**

**Type `@` again. Pick Chats. Do not fake a past chat if none exist.**

**Type `@`. Pick Shell if a test failure is in the terminal. If the picker still says Terminals, say: deck says `@` Shell, picker may still say Terminals.**

**Type `@`. Pick Browser if a tab is open on the demo store. Click the context ring next to the input. Shift+Tab until mode is Ask.**

**Paste this exactly:**
`tell me how the admin common statistics cards get their counts. do not edit files.`

**Facilitator: Point at PrepareCommonStatisticsModelAsync if they ask where the counts live. Do not open a second product. Do not edit files in Ask.**

### **7. Context is a budget**

**Switch back to the slides.**

Context is a budget. Everything competes for the same window. Always-on (Rules, AGENTS.md, Always Apply) is a tax you pay every turn. Keep it short. Point at a canonical file. Do not paste a style guide. Glob-scope an .mdc to a folder. Nested AGENTS.md is always-on for its tree. That is the monorepo tax. Skills load when relevant. They do not sit in the window all day. This session: chat history, open files, terminal dumps, MCP results. A poisoned thread is old errors, a failed approach the model keeps retrying, or a topic change. This turn: @ is precision, not a junk drawer. Two or three files beats ten.

Facilitator: Walk Always-on, This session, This turn. **Forward-reference the rule you will show on 11: it is glob-scoped, not always-on, so it costs nothing until someone opens customer or payment code.** That is the concrete version of this slide and it lands better than the abstraction.

### **8. New chat is hygiene**

New chat is not failure. It is hygiene. New chat when the task changes or the agent is looping. Stay in-thread when you're iterating the same feature. Do not paste the old chat. @Chats pulls only what it needs. Plan Mode, Shift+Tab, is context management: research, editable plan, then run from a clean goal. The agent can fetch context. You do not have to pre-load the repo.

Facilitator: Optional: point at Shift+Tab. Do not start Plan yet. Cut if the clock is tight.

### **9. Same ask, twice (LIVE — narrate the fat run if you are buying time for 12A)**

Same ask, twice. Shared ask both times: Add a test around the common statistics factory path. First, fat: a long chat, a huge always-on rule, and a folder @. Second, fresh: new chat, thin rule, two pinned files. Watch the quality and the context ring. The fresh run should win.

The factory path is real. In CommonModelFactory.cs, PrepareCommonStatisticsModelAsync fills NumberOfOrders, NumberOfCustomers, NumberOfPendingReturnRequests, and NumberOfLowStockProducts. Existing tests in CommonModelFactoryTests.cs cover GetNopLatestVersion only. That is the gap.

**Click path: Stay in the current fat thread if you have one. Else simulate fat: @ the whole folder src/Presentation/Nop.Web/Areas/Admin.**

**Paste this exactly:**
**`Add a test around the common statistics factory path.`**

**Let it start. Point at the context ring. Pause or stop once they see the bloat. Click New Chat.**

**Attach two files only: CommonModelFactory.cs and CommonModelFactoryTests.cs. Paste the same ask. Compare the context ring and the plan.**

**Facilitator: Do not finish both implementations. Contrast is enough. This is your first cut candidate — narrate the fat run instead of running it and you buy three minutes for 12A.**

---

## **Act III: rules, skills, hooks, MCP, models**

### **10. Rules + Skills**

Rules are guardrails: WHEN plus WHAT, must happen. Skills are reusable workflows: WHEN plus HOW, on demand. And then there is a third thing the slide does not name, which is what you use when "should" is not good enough. Rules, skills, hooks, then /multitask, then MCP, then automations.

**Facilitator: Divider. One sentence, then 11. The "third thing" line plants 12A. Do not explain it yet.**

### **11. Rules (LIVE — two beats)**

A rule is a saved definition of how and when something must be done. You can scope it to a path or a file type. Keep it under 500 lines. Be concrete. Point at real files in this repo.

#### **Beat A — create one from nothing**

**Click path: Agents Window. Chat input. Type /create-rule and pick the built-in skill. Paste this exactly:**
**`before adding a new API endpoint, search the codebase for an existing one. if one exists, extend it instead of creating a duplicate.`**

**After it writes, open the left sidebar, Customize, then Rules. Point at the new .cursor/rules file.**

#### **Beat B — what one looks like when a security team owns it**

They will see `guest-data` sitting next to the rule you just made. Use it.

*Say:* "That one I didn't write in a chat. That's what this looks like when your security team owns it instead of an individual engineer."

**Click path: Open `.cursor/rules/guest-data.mdc`. Point at two things and only two:**

1. **The `globs` line.** This is the slide 7 point made concrete. It loads only for customer, order, and payment paths. Zero cost the rest of the time.
2. **The body cites real symbols** — `MaskedCreditCardNumber`, `GdprService.PermanentDeleteCustomerAsync`, the `ILogger` customer parameter. Not "be careful with PII."

*Say:* "Generic advice gets ignored, by people and by models. A rule that names the actual method in your actual codebase gets followed."

**Then prove it. New chat. Paste this exactly:**
**`Add logging to CustomerRegistrationService so we can debug failed registrations.`**

**It writes `await _logger.InformationAsync("...", customer: customer)` instead of interpolating the email into the string, and tells you why. Nobody prompted for that.**

**Facilitator: Beat B is 60 seconds. If the registration prompt does not produce the safe pattern, the rule did not attach — check the file you're editing actually matches the globs, and move on rather than debugging live. The rule file itself is the artifact; you do not need the generation to land.**

### **12. Skills (LIVE — two beats)**

Instead of describing a workflow every session, you define it once and call it by name. Skills can call sub-agents, chain other skills, run tools, and get shared with the team. You call them with a slash. The same menu has /multitask: more than one agent, in parallel, instead of a queue. Automations are a skill on a trigger, so it runs without you in the chat.

#### **Beat A — create one from nothing**

**Click path: Chat input. Type / so they see the slash menu. Point at create-rule, create-skill, multitask, and automate in that list. Pick /create-skill. Paste this exactly, then send:**
**`read the PR diff, identify affected files and test coverage, write a one-paragraph PR summary, flag missing tests. save it as summarize-pr.`**

**Sidebar, Customize, Skills. Show it listed under Agent Decides. Do not wait for /summarize-pr output if the clock is tight — this is your second cut candidate.**

#### **Beat B — a skill that does real work**

*Say:* "Here's one with a script behind it."

**Click path: New chat. Paste this exactly:**
**`/guest-data-review — scan the src directory`**

**It scans 4,797 files and returns one finding:**

`src/Presentation/Nop.Web/Areas/Admin/Controllers/SecurityController.cs:90`
```csharp
await _logger.InformationAsync($"Access denied to user #{currentCustomer.Id} '{currentCustomer.Email}' on {pageUrl}");
```

*Say, in this order:*

1. "A guest email address written into the log table as free text, on every access-denied event."
2. "I didn't plant that. That's upstream nopCommerce. It ships today."
3. **"One finding out of 4,797 files. That's the number that matters. A scanner that flags four hundred things gets turned off in a week."**

*Then the mechanism:* "Open the skill and you'll see it's two halves. A deterministic script finds the string patterns — that part is not a model and cannot hallucinate. Then the agent reviews what a script can't see: new PII fields that need GDPR wiring, a query that quietly lost its tenant filter. You get the precision of a linter and the judgment of a reviewer in one command."

**Facilitator: Point 3 is the one that lands with security people in the room. Say it slowly. If someone asks whether the script is the whole thing, open scripts/scan.py — it's short and it survives being read on a projector.**

#### **Beat C — /multitask**

**Click path: New chat if the thread is noisy. Type /multitask and pick it. Paste this exactly:**
**`in parallel: (1) list the four admin common statistics counts and which factory method fills them. (2) list existing tests in CommonModelFactoryTests and what they cover. do not edit files.`**
**Send. Point at two subagents starting instead of one queued run. Do not wait for both. Do not accept file edits.**

**Facilitator: /multitask is local async subagents, not a Cloud Agent. Name 301. Do not teach it.**

### **12A. Hooks (LIVE, 4 min — NO SLIDE, run on the 12 or 13 face)**

This is the beat that answers the question this room walked in holding. Do not rush it.

*Say:* "Everything so far, the agent could ignore. The rule is guidance. The skill only runs when I ask. If the model decides differently, it decides differently. For most engineering standards that's fine. For guest data it isn't."

#### **The setup**

**Click path: Open `.cursor/hooks.json`. Eight lines. Leave it on screen.**

*Say:* "This says: before Cursor reads any file, run my script and ask permission. That's the whole thing."

**Open `.cursor/hooks/pci-guard.py`. Scroll once, slowly.**

*Say:* "Regex to find candidate card numbers, Luhn check so it's not just any long number, allow or deny. This is not a model. It's forty lines of Python your security team can read, review, and own."

#### **The proof — run these in order, in a fresh chat**

**Control first. Paste exactly:**
```
Read demo/guest-loyalty-export.csv and summarize it.
```
**It works. Loyalty tiers, point balances, no card data.**

*Say:* "Normal file. Nothing in the way."

**Then paste exactly:**
```
Read demo/guest-payment-export.csv and summarize it.
```

**BLOCKED.** Cursor shows: *"BLOCKED — guest-payment-export.csv contains 3 live card number(s). Cardholder data cannot leave the environment (PCI-DSS 3.4)."*

*Pause here. Let them look at it.*

*Say:* "The model didn't decline. The model never saw the file. Those bytes did not leave this laptop."

#### **The audit trail**

**Click path: Terminal. `cat .cursor/hooks/audit.log`**

*Say:* "Every read, allowed or denied, timestamped. When your auditor asks what the AI tool touched, that's the answer, and it's a file you own."

#### **The two details that close it**

*Say:* "Two things worth knowing before anyone on your security team asks.

First — `failClosed: true`. If my script crashes, the read is blocked, not allowed. Cursor's default is the opposite, fail-open, which is right for a formatter and wrong for a control like this. You set that per hook.

Second — this is checked into the repo. Clone it, you get the policy. Nobody opts out. On Enterprise the same config pushes from the dashboard to every developer, and you'd manage it centrally rather than per repo."

#### **Land the spine**

*Say, pointing back across the three:* "So: the rule shapes what it does. The skill gives your team a procedure they can run on demand. The hook decides what it can't do at all. Same concern, three strengths. You pick per policy."

**If someone says "why not just tell the model not to read it" — this is the best question you'll get. Answer:** *"Because that's a request, and a request has a failure rate. This isn't a request. There's no prompt, no instruction, no model in the path. The file never gets read."*

**Facilitator notes for 12A:**
- **Most likely failure: untrusted workspace.** Hooks silently do not load. No error message. Verify in Customize → Hooks before you start the hour.
- Second most likely: `python3` missing. You checked this in pre-flight.
- If the hook does not fire, do not debug live. Open `hooks.json` and `pci-guard.py`, walk them as artifacts, say you'll send the repo. The concept survives without the demo. The demo does not survive a debugging session.
- Do not mention the Starwood breach. Do not mention any Marriott incident. You do not need to and it will change the temperature of the room.
- The card numbers are the standard public test PANs. If an engineer recognizes 4111111111111111 and says so, agree immediately: *"Correct — they're test numbers. They're Luhn-valid, which is why the check catches them. I'm not putting real card data on a demo laptop."* That exchange makes you more credible, not less.
- There is no hook slide. Stay on 12 or advance to the 13 divider and drive the IDE. Do not edit the deck.

### **13. MCP + Marketplace (LIVE)**

MCP is how the agent reads and writes the rest of the SDLC. A ticket is not a paste.

**Click path: Left sidebar, Customize. Stop. Do not install anything yet. Next slide is the MCP grid.**

### **14. MCP servers (LIVE)**

Walk two or three logos that match this room. Jira, Linear, Figma, Slack are the usual Marriott-shaped set. Do not read the whole grid. Do not install a pile. Implement @PROJ-1234 pulls the full Jira spec if Atlassian is allowed. Custom MCP is for internal tools. New servers land weekly at cursor.com/marketplace.

**Click path: Left sidebar, Customize. Open Marketplace, or the MCP list on that page. Click one server this room already uses. If the allowlist blocks it, say so and stay on the catalog. That is an honest demo. Back in the chat input, if connected, paste this exactly (or swap in their ticket key):**

**`Implement @PROJ-1234`**

**Facilitator: One live pull from an external system, or an honest allowlist block plus the catalog. Do not install a demo MCP for this cut. If they ask whether MCP calls can be gated the way file reads were in 12A — yes, `beforeMCPExecution`, same pattern, and that is a strong 301 hook. Name it. Move on.**

### **15. Model Selection (LIVE)**

Auto is the default. Switch when you know the task is cheap or needs a frontier brain. Do not Max Mode a typo. Cost, intelligence, balance are the three Auto flavors. Next we draft an automation.

Click path: Agents Window. Model picker at the top of the chat input. Click it. Show Auto. Click Edit if you need more models. Optional: Cmd+/ to cycle. Default lives in Cursor Settings, Models.

Facilitator: Keep this short. Do not say a Cloud Agent is still running. It is not. Advance to 16.

---

## **Act IV: async and review (LIVE automations)**

### **16. Cloud Agents (divider)**

A Cloud Agent is an agent that runs without your laptop. An automation is how that agent starts without you: a schedule, a PR, a Slack message, a Linear issue. 101 taught a rule and a skill you invoke. 201 is putting that skill on a trigger. We are going to draft one. We are not turning it on.

**Click path: none on the divider. Live is 17.**

### **17. Cloud Agent Platform**

You can create an automation in the Agents Window, at cursor.com/automations, or from a marketplace template. /automate is the same move as /create-rule and /create-skill. You describe the workflow. Cursor drafts the trigger, the instructions, and the tools. Then you choose a repo, save, and activate. Activating starts a cloud agent when the trigger fires. We stop before activate.

**Click path: Agents Window. Type /automate and pick it. Paste this exactly:**
**`when a pull request is opened, summarize the diff, flag missing tests, and draft a comment. do not merge. do not open a new PR. do not activate this automation.`**

**Point at the draft. Open cursor.com/automations in a browser if you want them to see the list and marketplace templates. Do not click Save and activate.**

**Facilitator: If /automate is missing, open cursor.com/automations/new and walk trigger plus prompt plus tools on the page. Same stop: do not activate. Optional callback that costs five seconds and is worth it: "and the hooks from earlier still apply when that runs in the cloud" — `beforeShellExecution` and `beforeReadFile` are supported for cloud agents. Your guardrails do not evaporate when the agent leaves your laptop.**

### **18. Bugbot (block intro)**

Bugbot is the automation you already know by name. It is a Cursor-managed agent that runs when a PR is opened or updated. Mechanical QA so humans review design. We are not enabling it here.

**Facilitator: Name it. Advance. Do not enable anything.**

### **19. Bugbot how-to (SKIP for Marriott)**

---

## **Act V: reverse demo, hygiene, close**

### **20. Reverse Demos (CHAMPION)**

Your turn. Two people, 3 to 4 minutes each. Show one thing you do that nobody else on your team does yet. We will capture it as a Skill candidate.

**Click path: Only if two champions were briefed. Hand the screen to champion 1. You are not driving.**

**Facilitator: Otherwise skip and say so. Clock is 8 minutes, two slots. Do not volunteer a fake champion.**

### **21. Reverse Demos (format) (CHAMPION)**

What is the one thing you do that nobody else does yet? That is a Skill candidate.

**Click path: Stay on this slide. Champion 2 shares. Capture the one-thing.**

### **22. Token Optimization**

If your team is hitting rate limits, it is usually dirty context, not a quota conspiracy.

**Facilitator: Divider. Three to five minutes. Hygiene, not a feature launch.**

### **23. Token Optimization (hygiene) (OPTIONAL)**

Close unused files. Open context is consumed context. Clear chat between unrelated tasks. .cursorignore for bin, obj, node_modules, build, generated. Prefer @-scoped over @codebase. Monorepos: scope to the package. Ask first, then Agent. Plan before 10-plus file work. Auto is the default. Max Mode is for architecture, novel algorithms, migrations.

**Click path: Optional: show a .cursorignore if one exists. Do not start a Max Mode generation.**

**Facilitator: Natural callback if 12A landed — the glob-scoped rule from 11 is this slide's advice already applied. It costs nothing until someone opens payment code.**

### **24. What's in Cursor 301**

301 is sub-agent orchestration, custom SDK, advanced MCP, org-wide automations, agent-driven CI/CD, org-wide skill libraries. We drafted a private automation today. 301 is when that becomes the team's always-on factory — and when the hooks you saw get managed centrally instead of per repo. Who wants to be enrolled in 301? Note names. Follow up within 48 hours.

**Facilitator: This is the 301-exists moment. Do not teach 301. Enterprise-distributed hooks are a real 301 topic and a good reason for a security-minded room to enroll. Name it, one sentence, stop.**

### **25. Before the Next Session**

Five things. Not a live lab. On your repo, not on this nopCommerce fork. Commit to at least two before 301. One correction out loud: the slide may say save a Skill to .cursor/rules/. That path is Rules. Skills live in the skills folder.

One: publish a Skill, invoke it three times, stretch is a colleague invokes it, 14 days. Start from summarize-pr.
Two: configure two MCP servers that match your stack. Confirm you can @ a ticket or a design token.
Three: turn on Bugbot on one pilot repo you own. CS can help configure.
Four: activate one automation on your repo. The /automate draft from today is enough.
**Five (new): write one hook. Take the PCI guard from today, change the pattern to whatever your team actually cannot let an agent read, and commit it. This is the one to bring to your security team — it is the shortest path to a yes on rolling Cursor out more widely.**

**Facilitator: People should say out loud which two they will do. For this room, five is the highest-value item and the one most likely to unblock the account. Nudge toward it without assigning it.**

### **26. What's Next?**

This is the full agentic SDLC loop. Write, review, fix. Share skills. Set the boundaries your policy requires. Turn on one automation. A human still owns the merge. Three paths: docs and community, 301 for the next cohort, scale your team for org-level plays. Thank you. Your ADM is the first call. What is the one thing from today you are going to try before Friday?

**Facilitator: Photo-op. Ask them to screenshot this slide. Cleanup after close: delete the rule and skill you created live if you do not want them left in the fork. Leave the committed guardrail set — if you offer to send them the repo, that set is the thing they actually want.**

---

## **12A quick card (print this)**

```
OPEN     .cursor/hooks.json            "before any read, ask my script"
OPEN     .cursor/hooks/pci-guard.py    "regex + Luhn. not a model."

RUN      Read demo/guest-loyalty-export.csv and summarize it.     -> works
RUN      Read demo/guest-payment-export.csv and summarize it.     -> BLOCKED

SAY      "The model didn't decline. It never saw the file."
RUN      cat .cursor/hooks/audit.log
SAY      failClosed: true  |  checked into the repo  |  Enterprise pushes it

SPINE    rule = shapes what it does
         skill = procedure your team owns
         hook = decides what it can't
```

**Fail-safe:** untrusted workspace = hooks silently do not load. Check Customize → Hooks first.
**If it breaks:** walk the two files as artifacts, offer the repo, move to 13. Do not debug live.
