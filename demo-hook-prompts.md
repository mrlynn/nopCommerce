# Marriott Demo — "Elite Tiers on nopCommerce Reward Points"

Paste-ready Cursor prompts. Run in order. Prompts 1 and 2 are the demo.
Prompt 0 is pre-flight (do it the night before, not on stage).

---

## Prompt 0 — Pre-flight (run before the demo, discard the output)

Purpose: confirm the codebase answers the way you expect, so nothing surprises you live.
Run this, read it, then `git checkout .` and reset the chat.

```
Read-only. Do not edit any files.

In this nopCommerce repo, inventory the reward points subsystem:
- Every file under src/ that references RewardPoint (exclude bin/ and obj/)
- Group them by layer: Core.Domain, Services, Data/Migrations, Admin (Nop.Web/Areas/Admin), Storefront (Nop.Web), Tests

Then answer three questions in one short paragraph each:
1. Where is the earn rate applied when an order is marked complete?
2. Where does point expiration get enforced?
3. Is there any existing concept of customer status, level, or tier anywhere in the
   reward points code? Answer plainly yes or no and cite files.

Output a single markdown table plus the three paragraphs. Nothing else.
```

---

## Prompt 1 — The Hook (paste live, ~90 seconds of output)

This is the moment. Nobody in the room wrote this code. Cursor answers like it did.

Say out loud before you hit enter: *"3,700 C# files. Fifteen years of history. I'm going
to ask it a question that would take a new engineer two weeks to answer."*

```
Read-only — do not modify any files. This is an architecture trace.

Trace the complete lifecycle of a single reward point in this codebase, from the moment
a customer places an order to the moment the point is either redeemed or expires.

Walk it layer by layer, naming the exact file and method at each step:
1. Where points are calculated and awarded on order completion
2. How the activation delay (RewardPointsSettings.ActivationDelay) defers availability
3. How PointsBalance and ValidPoints on RewardPointsHistory stay consistent
4. How expiration (EndDateUtc) is enforced and by what
5. How the balance is computed at checkout and capped before redemption
6. Where it surfaces in the admin UI and in the storefront

Then, the actual question:

I need to add Marriott-Bonvoy-style elite tiers — named status levels (e.g. Silver, Gold,
Platinum) where a customer's tier applies an earn multiplier to every point they accrue,
and where tier itself is earned from qualifying activity over a rolling 12 months.

Give me an impact map: every file that would need to change, what changes in each, and
rank them by risk. Call out specifically:
- Which change is most likely to silently corrupt existing point balances
- Whether RewardPointsSettings.PointsAccumulatedForAllStores interacts with tier accrual
  across multiple stores, and what breaks if it's toggled
- Any place the current code assumes a single flat exchange rate that a multiplier would violate

Format: the lifecycle trace as a numbered list, then the impact map as a table with columns
File | Change | Risk (H/M/L) | Why. Be specific and cite real symbols — no generic advice.
```

**What to point at on screen:** the risk column. It should flag `RewardPointService`
balance recalculation and the `PointsAccumulatedForAllStores` multi-store interaction —
neither of which you asked about by name. That's the "it actually read the code" beat.

---

## Prompt 2 — The Build (the vertical slice)

```
Now implement it. Follow this repo's existing conventions exactly — study neighboring
files before writing, and match their style rather than generic ASP.NET patterns.

Scope: elite tiers for reward points.

DOMAIN (src/Libraries/Nop.Core/Domain/Customers/)
- New entity RewardPointsTier : BaseEntity with: Name, MinimumQualifyingPoints,
  EarnMultiplier (decimal), DisplayOrder, IsActive
- Add CurrentTierId (int?) and TierQualifyingPointsYtd (int) to the Customer domain object
  ONLY if that's how this codebase models customer attributes — check first; nopCommerce
  may use GenericAttribute instead. Use whichever the repo already does, and tell me which
  you chose and why.
- Match existing style: partial classes, XML doc comments on every public member.

DATA (src/Libraries/Nop.Data/)
- Mapping builder in Mapping/Builders/Customers/ following RewardPointsHistoryBuilder.cs
- A new migration in Migrations/UpgradeTo500/ following the existing SchemaMigration.cs
  pattern: [NopSchemaMigration] attribute, ForwardOnlyMigration, guard every change with
  Schema.Table(...).Column(...).Exists(), use nameof() for table and column names.
  Do NOT edit the existing SchemaMigration.cs — add a new file.

SERVICES (src/Libraries/Nop.Services/)
- IRewardPointsTierService / RewardPointsTierService: CRUD plus
  GetTierForCustomerAsync(customer) and CalculateEarnMultiplierAsync(customer, storeId)
- Modify RewardPointService.AddRewardPointsHistoryEntryAsync so awarded (positive) points
  are multiplied by the customer's tier multiplier. Redemptions and manual adjustments must
  NOT be multiplied. Preserve existing PointsBalance / ValidPoints semantics exactly.
- Register the service wherever this repo does DI registration (find it, don't guess).
- Add caching consumers if the repo's pattern requires them for a new cached entity.

SETTINGS
- Extend RewardPointsSettings with EliteTiersEnabled (bool)
- Wire it into the admin settings model and RewardPoints.cshtml the same way existing
  reward point settings are wired, including localization resource keys

ADMIN UI (src/Presentation/Nop.Web/Areas/Admin/)
- A tier list + create/edit page following the conventions of an existing simple admin
  entity CRUD page in this repo. Reuse the existing grid/Kendo pattern — do not invent one.

STOREFRONT
- Show the customer's current tier and multiplier on the reward points page
  (Views/Order/CustomerRewardPoints.cshtml)

TESTS (src/Tests/Nop.Tests/Nop.Services.Tests/)
- Cover: multiplier applied on earn, multiplier NOT applied on redemption,
  customer with no tier earns at 1.0x, tier boundary at exactly MinimumQualifyingPoints,
  and multi-store accrual when PointsAccumulatedForAllStores is true vs false

CONSTRAINTS
- No new NuGet packages
- Do not touch files outside the reward points / customer surface area
- The solution must build: run `dotnet build src/NopCommerce.sln` when you're done and fix
  what you broke
- Seed three default tiers (Silver 1.0x, Gold 1.25x, Platinum 1.5x) in the migration's
  data seeding, following how this repo seeds default data

Work through it, then give me a summary of every file created or modified and why.
```

**Talk track beat:** when it picks `GenericAttribute` vs. a `Customer` column — whichever
it picks — that's your line about *"it followed your team's convention, not the internet's."*

---

## Prompt 3 — The Audience Question (optional, keep in your back pocket)

Use this if someone in the room asks a "but what about..." question. It's the best
possible moment in the demo, so bait it if you can.

```
Business question: should a stay at a luxury brand earn at a different rate than an
economy brand, even for the same customer at the same tier?

This repo has a multi-store concept (Nop.Core/Domain/Stores). Show me how you'd add a
per-store earn multiplier that composes with the tier multiplier, and tell me what
PointsAccumulatedForAllStores does to that math. Explain the interaction before you write
any code, then implement it.
```

---

## Prompt 4 — The Close (optional, ~60 seconds)

Turns the demo from "Cursor is smart" into "this scales past me." This repo already has
`.cursor/skills/run-nopcommerce-local/` — point at it first, then run this.

```
Write a new skill at .cursor/skills/reward-points-domain/SKILL.md that captures what you
learned about this subsystem, so the next engineer doesn't have to rediscover it.

Include: the point lifecycle, the invariants that must hold on RewardPointsHistory
(PointsBalance vs ValidPoints), the multi-store accrual rules, the tier multiplier rules,
and the three mistakes most likely to corrupt balances.

Follow the frontmatter format of the existing skill in .cursor/skills/.
```

---

## Safety net

- Run Prompt 0 the night before. If the trace is weak, the hook is weak — reframe before
  you're on stage, not during.
- `git branch demo-baseline` first. Between prompts 2 and 3, `git diff --stat` is a good
  visual (large diff, small effort).
- If Prompt 2 sprawls, cut the Admin UI section — the domain + service + migration + tests
  slice is the persuasive part.
- Don't call it Bonvoy in the code. "Elite tiers" throughout. You're solving a problem
  shaped like theirs, not rebuilding their system.
