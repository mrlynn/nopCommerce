# Cursor Cloud Agents and Bugbot demo guide

Verified against Cursor documentation on August 31, 2026.

## Demo goal

Show a developer handing a bounded repository task to a Cloud Agent, reviewing the evidence it produced, opening a pull request, and using Bugbot to catch a realistic regression before merge.

This is a 25-minute instructor-led demonstration for experienced developers who are new to Cursor. It is not a typing-speed demo. The useful part is the closed loop:

1. Give the agent a job with testable acceptance criteria.
2. Let it work in a prepared cloud environment.
3. Inspect its branch, test output, and pull request.
4. Introduce a small but consequential regression.
5. Let Bugbot explain the defect in the pull request.
6. Send the finding back to a Cloud Agent for a fix.

Cloud Agents were previously called Background Agents. Use “Cloud Agents” during the demo, then mention the old name once for anyone who has seen older material.

## The job this demo addresses

> When I have a well-scoped engineering task but need to stay focused on other work, I want to delegate it into an environment that can build and test the repository, so I can return to a reviewable pull request instead of supervising every edit.

The struggling moment is not “writing code is slow.” It is that local agent work still occupies the developer’s attention and machine. The hiring criteria for a Cloud Agent are a clear task, a working environment, and evidence that the result was verified. The fire criteria are equally concrete: a branch that does not build, no test evidence, or a diff too broad to review.

Bugbot handles the next job:

> When a pull request changes code with domain-specific invariants, I want an independent review at the PR boundary, so I can catch a plausible mistake before it reaches customers.

## Recommended scenario

Correct additional shipping charges for products that include associated products through product attributes.

In `ShippingService.GetAdditionalShippingChargeAsync`, the main product surcharge is multiplied by the cart quantity. Associated product surcharges are added only once:

```731:752:src/Libraries/Nop.Services/Shipping/ShippingService.cs
public virtual async Task<decimal> GetAdditionalShippingChargeAsync(ShoppingCartItem shoppingCartItem)
{
    //first, check whether shipping is free
    if (await IsFreeShippingAsync(shoppingCartItem))
        return decimal.Zero;

    //get additional shipping charge of the product
    var additionalShippingCharge = ((await _productService.GetProductByIdAsync(shoppingCartItem.ProductId))?.AdditionalShippingCharge ?? decimal.Zero) * shoppingCartItem.Quantity;

    if (string.IsNullOrEmpty(shoppingCartItem.AttributesXml))
        return additionalShippingCharge;

    //and sum with associated products additional shipping charges
    var parsedAttributes = (await _productAttributeParser.ParseProductAttributeValuesAsync(shoppingCartItem.AttributesXml))
        .Where(a => a.AttributeValueType == AttributeValueType.AssociatedToProduct);
    foreach (var attributeValue in parsedAttributes)
    {
        var associatedProduct = await _productService.GetProductByIdAsync(attributeValue.AssociatedProductId);
        additionalShippingCharge += associatedProduct?.AdditionalShippingCharge ?? decimal.Zero;
    }

    return additionalShippingCharge;
}
```

That ignores:

1. `ProductAttributeValue.Quantity`, how many associated products belong to one parent item.
2. `ShoppingCartItem.Quantity`, how many parent items are in the cart.

Neighboring code already shows the intended pattern:

- Weight uses attribute quantity in `GetShoppingCartItemWeightAsync`.
- Cart weight multiplies by package quantity in `GetTotalWeightAsync`.
- Inventory and price calculations multiply associated quantity the same way.

Why this works for the demo:

- It is a real undercharge bug with a clear customer consequence.
- The expected production change is small, usually one method and focused tests.
- The agent still has to explore products, attribute XML, the service fixture, and existing quantity conventions.
- Service tests use the repository’s SQLite sample-data fixture, so the Cloud Agent can verify without PostgreSQL or the installer.
- The seeded Bugbot regression is a partial fix that multiplies by attribute quantity but forgets parent cart quantity.

Likely files:

- `src/Libraries/Nop.Services/Shipping/ShippingService.cs`
- `src/Tests/Nop.Tests/Nop.Services.Tests/Shipping/ShippingServiceTests.cs`

Do not require an exact patch in advance. One point of the demo is that the agent should inspect neighboring code and follow the repository’s conventions.

## Run of show

### 0:00 to 2:00: frame the work

Say:

> I am going to delegate a real undercharge bug. The repository is already connected, and the cloud environment can restore and build it. I will start one run live, then use a completed run so we can spend our time reviewing the work instead of watching a build.

Show these places briefly:

- `ShippingService.GetAdditionalShippingChargeAsync`
- The associated-product weight calculation that already uses `attributeValue.Quantity`
- `ShippingServiceTests`

Point out that the main product charge multiplies by cart quantity, while the associated charge does not. Do not walk the whole shipping subsystem.

### 2:00 to 5:00: launch the Cloud Agent

In Cursor Desktop, open the Agent input and select the cloud execution option under the input. On many builds the label is **Cloud**. If that control is missing, open [cursor.com/agents](https://cursor.com/agents) and start the run there instead. Choose this repository, start from `origin/develop`, and use the prepared environment. Paste the prompt from [Cloud Agent prompt](#cloud-agent-prompt).

Before submitting, point out:

- The agent starts from the selected repository and ref.
- It works on a separate branch in an isolated cloud VM.
- The environment already contains the repository and restored dependencies because an active Build was prepared earlier.
- The agent typically pushes a draft pull request for human review.
- The task includes acceptance criteria and verification commands, not step-by-step implementation instructions.

If you move a local conversation into the cloud, commit and push any local changes first. Moving to Cloud preserves conversation context, not uncommitted working-tree files.

Submit the run. Leave it running.

### 5:00 to 11:00: inspect the completed run

Open the pre-staged completed Cloud Agent run in Cursor Web or the Cloud Agents dashboard.

Inspect in this order:

1. The agent’s summary of the implementation.
2. The changed-file list and diff.
3. The focused `ShippingServiceTests` result.
4. The build result.
5. Any screenshot, log, or other artifact it produced.
6. The branch or pull request created for handoff.

Ask the room:

> What evidence would you need before treating this like a teammate’s pull request?

Use their answers to inspect one or two details. Good targets are attribute quantity, parent cart quantity, free-shipping short-circuit, and whether the tests cover the combined case.

Do not claim the agent’s output is correct because the run completed. Treat the output as reviewable work.

### 11:00 to 14:00: introduce the regression

Use the pre-staged Bugbot pull request, or make this controlled change on the completed implementation:

```csharp
// Correct shape
additionalShippingCharge += (associatedProduct?.AdditionalShippingCharge ?? decimal.Zero)
    * attributeValue.Quantity
    * shoppingCartItem.Quantity;

// Seeded regression: attribute quantity only
additionalShippingCharge += (associatedProduct?.AdditionalShippingCharge ?? decimal.Zero)
    * attributeValue.Quantity;
```

Preserve free-shipping behavior and the existing main-product charge. Narrow or remove only the combined-quantity test case so the seeded PR still looks green enough for review.

Say:

> This is the kind of last-minute change that survives a visual skim. It multiplies by one quantity and forgets the other. Checkout still undercharges when the customer buys more than one bundle.

Push the update to the demo pull request.

### 14:00 to 18:00: trigger and inspect Bugbot

For a controlled live demo, configure this repository for manual Bugbot runs. Add this comment to the pull request:

```text
bugbot run verbose=true
```

The non-verbose manual triggers are `bugbot run` and `cursor review`. Verbose mode is useful on stage because Bugbot reports which review rules it loaded.

When the review appears:

1. Open the inline finding.
2. Read the explanation before showing the suggested fix.
3. Connect the finding to the neighboring weight and inventory quantity patterns.
4. Show the loaded project rule in the verbose output.
5. Distinguish the finding from style feedback. This changes what the customer pays for shipping.

Do not promise that Bugbot finds every seeded defect. Rehearse against the exact pull request and keep a previously completed review open in a backup tab.

### 18:00 to 22:00: route the finding back to an agent

From the finding, use **Fix in Web** to open the issue in a Cloud Agent. If your account has Bugbot Autofix enabled, you may show that path instead.

Ask the agent to:

```text
Fix this Bugbot finding. Associated product shipping surcharges must multiply by both
ProductAttributeValue.Quantity and ShoppingCartItem.Quantity.
Preserve free-shipping behavior and the existing main-product charge.
Restore the combined-quantity regression test.
Run the focused ShippingServiceTests and report the exact command and result.
Do not change unrelated files.
```

Inspect the proposed patch and test evidence. If time permits, show the new commit on the pull request and re-run Bugbot.

Bugbot Autofix can push to a new branch or the existing branch, depending on personal and team settings. “Create New Branch” is safer for a workshop because the audience can inspect the fix before it alters the original branch.

### 22:00 to 25:00: close

Return to the two jobs:

- Cloud Agents move bounded work off the local machine and return a branch, evidence, and artifacts.
- Bugbot adds an independent review at the pull request boundary.
- Neither feature removes engineering judgment. Environment quality, task scope, tests, and review rules determine how useful the result is.

End on the actual repository detail: nopCommerce already multiplies associated product weight by attribute quantity and parent quantity elsewhere. The review was useful because it recognized that shipping surcharges must follow the same convention.

## Cloud Agent prompt

Paste this prompt without editing it live:

```text
Fix the calculation of additional shipping charges for products that include associated
products through product attributes.

In ShippingService.GetAdditionalShippingChargeAsync, an associated product's
AdditionalShippingCharge must account for:
1. ProductAttributeValue.Quantity, the number of associated products in one parent item.
2. ShoppingCartItem.Quantity, the number of parent items in the cart.

Preserve the existing behavior for free-shipping items, missing associated products,
products without attributes, and the main product's additional shipping charge.

Add focused regression tests in ShippingServiceTests. Cover:
- the main product charge
- an associated product with an attribute quantity greater than 1
- a parent shopping-cart quantity greater than 1
- the combined expected total

Use the existing ServiceTest fixture and product-attribute services rather than introducing
a new test project or mocking the entire ShippingService constructor.

Limit the change to the shipping service and its tests unless another file is strictly
necessary. Run the focused ShippingServiceTests and report the files changed, the
calculation used, and the test result. Create a pull request for review.
```

## Bugbot project rule

Commit this file to the default branch before the workshop:

`.cursor/BUGBOT.md`

```markdown
# nopCommerce review context

## Shipping and associated products

- When an associated product contributes to shipping cost, weight, inventory, or price,
  account for both `ProductAttributeValue.Quantity` and the parent `ShoppingCartItem.Quantity`
  unless neighboring code intentionally uses a different convention.
- Preserve free-shipping short-circuits in shipping calculations.
- Prefer existing service-test fixtures and sample products over new heavy mocking layers.
- Treat undercharges and overcharges as high-severity customer-facing defects.
```

This rule is not a magic phrase designed only for the demo. It records a convention already visible in weight, inventory, and price calculations. A real team should keep similarly specific invariants near the code Bugbot reviews.

Bugbot always includes the root `.cursor/BUGBOT.md` and can also include nested files while traversing upward from changed files. Team, project, learned, and manual rules can also contribute to a review. Use `bugbot run verbose=true` to show exactly which rules were included.

`.cursor/rules/*.mdc` files guide Cursor Agent work. They do not apply to Bugbot. Put review invariants in `.cursor/BUGBOT.md` or dashboard Bugbot rules.

## Preparation checklist

Complete this at least one day before the session.

### Account and repository

- [ ] Use a paid Cursor plan with Cloud Agent access.
- [ ] Confirm standard Privacy Mode with cloud storage. Legacy Privacy Mode does not support Cloud Agents.
- [ ] Connect the correct Cursor account and source-control account.
- [ ] Confirm that the Cursor GitHub App can read and write `mrlynn/nopCommerce`.
- [ ] Confirm that you can create branches and pull requests in the repository.
- [ ] Set or confirm a Cloud Agent spend limit before the first live run.
- [ ] Enable Bugbot for this repository in **Automations**.
- [ ] Set Bugbot to manual-trigger-only for predictable timing during the workshop.
- [ ] Set Bugbot effort to **High** for the rehearsal and live review if usage-based effort levels are available.
- [ ] Disable automatic draft-PR review, or keep the staged PR in draft until needed.
- [ ] Decide whether **Fix in Web** or Autofix will be the final step.
- [ ] If Autofix is enabled, prefer **Create New Branch** for the workshop.

### Cloud environment

- [ ] Start agent-driven environment setup from the Cloud Agents dashboard or Cursor Desktop.
- [ ] Select `mrlynn/nopCommerce`.
- [ ] Do not point the environment at the repository root `Dockerfile`. It is an Alpine production publish image, not a Cloud Agent development environment.
- [ ] Confirm that the environment installs a .NET 10 SDK compatible with `global.json`.
- [ ] Use `dotnet restore src/NopCommerce.sln` as the repeatable dependency preparation step.
- [ ] Let setup complete a successful Build.
- [ ] Start a small test agent from that Build and run `dotnet --info`.
- [ ] Run `dotnet build src/NopCommerce.sln --no-restore` once before the workshop.
- [ ] Run `dotnet test src/Tests/Nop.Tests/Nop.Tests.csproj --filter FullyQualifiedName~ShippingServiceTests` once from a successful Build.
- [ ] Inspect the Build logs and keep the successful Build active.
- [ ] Optionally commit a verified `.cursor/environment.json` after setup so the team reuses the same config.

Environment resolution order is repository `.cursor/environment.json`, then a personal saved environment, then a team saved environment.

The repository pins .NET `10.0.100` with `rollForward: latestFeature`. The current demo laptop has .NET `10.0.400`, but the Cloud Agent uses its own Linux environment. Verify the SDK inside that environment instead of assuming the local installation carries over.

Service tests use an initialized SQLite sample-data fixture through `BaseNopTest`. No PostgreSQL or storefront installer is required for the core demonstration. Keep browser and database setup out of this run unless you have rehearsed a UI artifact path and want to spend additional time on it. Custom Dockerfile computer-use support is documented for Debian/Ubuntu-based images, which is another reason agent-led setup is safer here.

Local observation from rehearsal: a cold build can take roughly 45 to 60 seconds. Focused `ShippingServiceTests` after that are much faster.

### Review assets

- [ ] Merge `.cursor/BUGBOT.md` into the default branch before creating demo branches.
- [ ] Create demo branches from `origin/develop`, not from a local ahead commit that contains unrelated hook or demo material.
- [ ] Run the Cloud Agent prompt once and save the successful run URL.
- [ ] Create a clean pull request containing the correct implementation.
- [ ] Create a second draft pull request containing the partial-quantity regression.
- [ ] Trigger Bugbot on a rehearsal copy and verify the finding.
- [ ] Keep a browser tab open to the completed Bugbot finding as a fallback.
- [ ] Save the exact focused test command produced by the successful run.
- [ ] Confirm that no local-only files, credentials, connection strings, generated `App_Data` files, or this guide appear in either pull request.

### Stage setup

- [ ] Increase editor and browser font sizes.
- [ ] Close unrelated tabs, notifications, terminals, and repositories.
- [ ] Sign in to Cursor Web and GitHub before screen sharing.
- [ ] Open the source files, completed agent run, clean PR, seeded PR, and backup finding.
- [ ] Put the live Cloud Agent run and pre-completed run in separate clearly named tabs.
- [ ] Keep this guide open on a second display.
- [ ] Rehearse the 25-minute path with a timer.

## Pre-staged branch and pull-request plan

Use disposable branches. Suggested names:

```text
demo/cloud-associated-shipping
demo/bugbot-associated-shipping-regression
```

Create them from `origin/develop`:

```bash
git fetch origin
git switch -c demo/cloud-associated-shipping origin/develop
git push -u origin demo/cloud-associated-shipping
```

Use clear pull-request titles:

```text
Demo: fix associated product shipping surcharges
Demo: seeded associated shipping undercharge
```

Put this disclosure in the seeded PR description so nobody merges it accidentally:

```text
Workshop-only pull request. Contains an intentional shipping-charge calculation defect.
Do not merge.
```

Add a `demo-only` label if the repository has one. Close both pull requests after the workshop.

## What to inspect in the Cloud Agent result

The implementation can differ while still satisfying the task. Review behavior, not whether it matches a prewritten patch.

Check:

- Free shipping still returns zero.
- The main product surcharge still multiplies by `shoppingCartItem.Quantity`.
- Associated surcharges multiply by `attributeValue.Quantity`.
- Associated surcharges also multiply by `shoppingCartItem.Quantity`.
- Missing associated products contribute zero.
- Products without attributes keep the previous main-product-only behavior.
- Tests cover attribute quantity, parent quantity, and the combined case.
- The agent used the existing `ServiceTest` fixture rather than inventing a parallel test harness.
- The diff contains no schema migration or unrelated cleanup.

## Failure and recovery paths

### The live Cloud Agent does not finish

This is expected for a large .NET repository. Say:

> The run is still working. Cloud execution is asynchronous, so I prepared the same task earlier. Let’s inspect that result.

Open the completed run. Do not wait on stage.

### Environment setup fails

Open the environment’s Build logs. The common workshop issue is a missing or incompatible .NET 10 SDK. Use the last successful active Build if one exists. A failed new Build does not replace the active successful Build.

If no working Build exists, skip the live launch and show the saved run. Do not debug package installation in front of the audience.

### The agent changes too many files

Use a follow-up:

```text
Reduce this to the smallest vertical slice that satisfies the acceptance criteria.
Revert unrelated formatting and cleanup. List every remaining changed file and why it is required.
```

### The build is too slow

Show the focused `ShippingServiceTests` result first. Keep the full build from the rehearsed run as evidence. Be explicit that the live build is still running.

### Bugbot does not run

Comment:

```text
bugbot run verbose=true
```

Then check that Bugbot is enabled for the repository and that the GitHub integration has access. Keep the request ID from verbose output if the service reports one.

### Bugbot reports no issue

Do not repeat the trigger without changing evidence. Open the rehearsed finding and say that model-based review is not deterministic. Explain that the project rule, focused diff, and high effort improve consistency but do not guarantee a finding.

### Bugbot finds unrelated issues

Stay on the missing parent-quantity finding. If that finding is absent, use the rehearsed review. Do not turn the demo into triage of the whole nopCommerce codebase.

### Autofix alters the original branch

For the workshop, set Autofix to **Create New Branch** or leave it off and use **Fix in Web** manually. Existing-branch Autofix is useful, but it makes the live state harder to explain.

## Alternate scenario

If the shipping scenario is unavailable, use a reward-points “expiring in the next 30 days” storefront summary instead. That path touches more layers and needs stronger localization and model-factory conventions. Keep it as a backup, not the default, because the shipping fix is smaller, already present as a real defect, and easier to verify with existing SQLite service tests.

## Questions to invite

Use one or two if the room is quiet:

- What belongs in the Cloud Agent environment versus the task prompt?
- Which acceptance criterion would you turn into a repository rule?
- What evidence would make you comfortable assigning a larger task?
- Where should human review concentrate after tests and Bugbot pass?
- When would a local agent be a better choice than a Cloud Agent?

Avoid asking whether the audience thinks the output is “good.” Ask what evidence they used to decide.

## Claims to make carefully

- Cloud Agents run in isolated cloud VMs and work on separate branches.
- They can build, test, and produce artifacts when the environment supports those actions.
- They do not require the developer’s local machine to remain connected.
- Cloud Agent commits are signed and should show a Verified badge on GitHub.
- The Cursor source-control integration needs repository access before an agent can work or open a pull request.
- Bugbot can run automatically on PR updates or manually through `cursor review` and `bugbot run`.
- Bugbot findings are review input, not proof that a change is safe.
- The default Bugbot check status is `neutral`. Requiring the check in branch protection ensures the review runs, but does not by itself block merges on findings.
- Autofix uses Cloud Agent capacity and has separate account, storage, and billing requirements.
- UI labels and account settings can vary by plan. If a control is absent, show the pre-staged path instead of improvising.

## Cleanup

After the workshop:

- Close the demo pull requests without merging them.
- Delete disposable demo branches.
- Return Bugbot from manual-only to the repository’s normal setting.
- Remove any temporary dashboard rule. Keep `.cursor/BUGBOT.md` only if the repository owner wants the invariant documented permanently.
- Check Cloud Agent usage and stop any runs that are no longer needed.
- Keep the guide and prompts. Remove screenshots or URLs that expose account-specific details before sharing them.

## Current documentation

- [Cloud Agents overview](https://cursor.com/docs/cloud-agent)
- [Cloud Agent environment setup](https://cursor.com/docs/cloud-agent/setup)
- [Cloud Agent Builds](https://cursor.com/docs/cloud-agent/builds)
- [Cloud Agent security and network controls](https://cursor.com/docs/cloud-agent/security-network)
- [Bugbot setup and configuration](https://cursor.com/docs/bugbot)
- [Cursor GitHub integration](https://cursor.com/docs/integrations/github)
- [Pull request review workflow](https://cursor.com/docs/cursor-review/pr-page)
