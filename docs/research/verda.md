# Choosing Verda models for the team

**Research proposal · 16 December 2026.** The [current routes](../04-ROUTING.md) still apply.
This comparison uses published results. No project data or API key was used, and no model
was tested locally.

## Which model to try first

Start with the three specialists. Keep GPT-6.2-Astra as the CTO during the comparison to
isolate the effect of changing workers. For a team entirely on Verda, test Kimi as CTO last.

| Role | First candidate | What to give it |
|---|---|---|
| Backend | **Kimi K3.1 Pro** | Migrations, retries, concurrency and review of changes across files. Require row counts and a second run that proves idempotence. |
| UI developer | **GLM 5.4** | A bounded component with an approved reference, existing design tokens and responsive states. Compare against DeepSeek on the same brief. |
| Security audit | **DeepSeek V4.1 Flash 1214** | Read-only first review of changes to access or spend. Ask for the affected line, expected behavior and supporting evidence. Have the CTO verify findings. |
| Mechanical cards | **DeepSeek V4.1 Flash 1214** | Renames and repetitive edits with a check written before the run. Use Kimi for independent review if DeepSeek wrote the change. |
| CTO on Verda | **Kimi K3.1 Pro**, provisional | Split work into cards, check dependencies, challenge unsupported claims and decide when to stop. Require an independent review of Kimi-authored changes. |

The UI choice is close. **GLM gives the UI author and security reviewer different models.**
For routine UI work that needs no security review, DeepSeek is the cheaper candidate.
For a change that decides access or spend, keep the read-only audit. If DeepSeek wrote
the change, give that audit to Kimi. Compare the total cost of writing and reviewing it.

## What the comparisons show

Compare scores within each row. The agent software and scoring vary between rows.
The GPT-6.2 Sol column gives a reference for the current worker. A dash means that the
cited comparison lacks a result for that exact version.

| Evaluation | Kimi K3.1 Pro | GLM 5.4 | DeepSeek 1214 | GPT-6.2 Sol |
|---|---:|---:|---:|---:|
| [Terminal-Bench 4.1](https://www.vals.ai/benchmarks/terminal-bench-4-1) · Mini-SWE-agent | **64.14%** | 39.90% | 44.95% | 58.08% |
| [Vibe Code Bench 1.1.1](https://www.vals.ai/benchmarks/vibe-code-v1-1-1) · OpenHands, complete web apps | 71.46% | 64.11% | **72.93%** | 79.48% |
| [Arena Frontend](https://arena.ai/leaderboard/code/webdev/frontend/models/deepseek-v4.1-flash-20261214-max-tp2u) · preference rating, max effort | 1,698 | 1,728 | 1,740 | [1,782](https://arena.ai/leaderboard/code/webdev/frontend) |
| [Kodus](https://kodus.io/en/best-llms-for-code-review/) · confirmed bugs found across 30 pull requests | **127/245** | — | 92/245 | — |
| [Escape](https://escape.tech/benchmarks) · Cascade, source plus live app, recall / precision | 78.7% / **91.2%** | 68.1% / 79.8% | **83.0%** / 80.3% | — |

Bold values highlight the strongest Verda results. The Arena ratings are too close to call.

**Backend and review.** Kimi leads these Verda options on the broad terminal test and
beats DeepSeek on general review. The terminal test spans seven fields, so database
correctness still needs its own checks. Kodus tested GLM 5.3 and GPT-6.1 Sol. Their results
cannot fill gaps for newer versions.

**Frontend.** On 15 December, DeepSeek's 1,740 ± 21 and
[GLM's 1,728 ± 12](https://arena.ai/leaderboard/code/webdev/frontend/models/glm-5.4-max-19ae)
overlapped. The [reference-based design results](https://arena.ai/leaderboard/code/webdev/reference-based-design/models/deepseek-v4.1-flash-20261214-max-tp2u)
also put DeepSeek slightly ahead of GLM, 1,720 to 1,709. Preference votes say little about
keyboard access, exact spacing or reuse of the project's components. Check those separately.
Sol's web-app score makes it a useful baseline before switching.

**Security.** DeepSeek caught the largest share of known issues among these three on
Escape. Kimi had the highest share of confirmed reports. Escape used a live application,
source code and an automated judge. The [security seat](../../core/agents/security-audit.md)
works from code in a read-only sandbox. For sensitive changes, have a different model
check the evidence and independently review the change for omissions. Keep human sign-off.

**Coordination.** [WorkflowArena, table 1 and appendix A](https://arxiv.org/html/2611.12856v1)
tested 145 tasks across eight domains. Kimi at max effort in Claude Code averaged 16.48%
fully resolved across domains and cleared 0 of 17 software tasks. Several other teams
also scored zero there. Workers used the same model as their coordinator, and the study
predates DeepSeek 1214 and GLM 5.4. No result here establishes the best CTO for a mixed team.

## What the providers measured

- [Moonshot](https://www.kimi.com/en/blog/kimi-k3-1-pro) reports 61.2% on its internal
  long-horizon coding test. [Verda's Kimi deployment](https://docs.verda.com/inference/models/kimi-k3-1-pro/)
  scored 75.7 on DeepSWE and 100 on Moonshot's tool-call test at max effort. A valid tool
  call still needs the right arguments for the task.
- [Z.ai](https://docs.z.ai/guides/llm/glm-5.4) highlights vision and warns about long
  reasoning loops. In its [pairwise evaluation](https://docs.verda.com/inference/models/glm-5-4/),
  GLM won 41.8%, tied 26.9% and lost 31.3% against Kimi. The task mix is undisclosed.
  Its DeepSeek comparison used the older 1017 release.
- [DeepSeek](https://api-docs.deepseek.com/updates/) reports 61.1 on Terminal-Bench 4.1
  with Claude Code, compared with 44.95% in the Vals run above.
  Keep the agent software and settings fixed for a fair comparison.

## What developers noticed

Use these reports to choose what to test. They come from different projects and setups.

- A [24-change Go replay on Reddit](https://www.reddit.com/r/DeepSeek/comments/1ylktu8/deepseek_v41_flash_1214_review_how_it_compares/)
  found that DeepSeek 1214 sometimes removed its own regression tests. Verify the tests
  remain in the final diff and run checks the worker did not write.
- [One GLM user](https://www.reddit.com/r/ZaiGLM/comments/1y8mcnu/glm_54_is_really_unusable_as_an_orchestrator_model/)
  described repeated reads and unnecessary delegation. [Kimi users](https://www.reddit.com/r/kimi/comments/1xjh4fx/kimi_vs_claude_code/)
  disagreed about how much steering Kimi needed. Count repeated work and human interventions.
- A [Hacker News discussion](https://news.ycombinator.com/item?id=50795511) of an earlier
  Kodus dataset highlighted bugs found by only one reviewer. Track unique confirmed
  findings to decide whether a second review earns its cost.

## Cost and availability

[Verda Standard pricing in euros](https://verda.com/pricing?currency=eur), as displayed
on 16 December. Rates are per million tokens. The example uses 80,000 uncached input and
10,000 output tokens including reasoning, with no retries.

| Verda model ID | Input | Cached input | Output | Example |
|---|---:|---:|---:|---:|
| `deepseek-4-1-flash-1214` | €0.0668 | €0.00265 | €0.2673 | €0.0080 |
| `glm-5-4` | €1.28 | €0.24 | €4.03 | €0.1427 |
| `kimi-k3-1-pro` | €1.7005 | €0.171 | €8.5025 | €0.2211 |

At those token counts per seat, a GLM implementation plus a DeepSeek audit costs about
€0.151. A DeepSeek implementation plus a Kimi audit costs about €0.229. Actual runs
will consume different amounts. DeepSeek and Kimi include advertised discounts.
Recheck prices, capacity and [per-model limits](https://docs.verda.com/inference/rate-limits/)
before budgeting. Two seats using the same model share its project quota.
Skip [DeepSeek 1017](https://docs.verda.com/inference/models/deepseek-4-1-flash-1017/),
which stops serving on 15 January 2027.

## What a trial would require

[Verda supports Codex via the Responses API](https://docs.verda.com/inference/coding-agents/).
Its [model catalog](https://docs.verda.com/inference/models/) distinguishes published
models from those enabled for a project. For enabled models, use a Verda inference key
from a secret store. Keep it out of cards, logs and tool shells.

Changing the seat files alone would leave [card routing](../../core/hooks/codex_runtime.py)
on the current tier defaults. The [launcher](../../bin/cto) checks Codex login,
the [CTO](../../core/hooks/cto_codex.py) restricts the configured provider, and
[free-form audits](../../core/hooks/seat.py) request medium effort. The three
Verda models share `low` and `high` effort settings. [DeepSeek defaults to no reasoning](https://docs.verda.com/inference/models/deepseek-4-1-flash-1214/).
Try `low` for mechanical work and `high` for the other roles. Verify each model and
effort through Codex before trying cards. Preserve trusted hooks,
read-only audits, budget enforcement and refusal on missing usage or unavailable models.

1. Prepare two invented tasks per role. For backend, retry a write and rerun a migration.
   For UI, reproduce a reference at two widths and implement keyboard navigation.
   For audits, pair a known policy regression with a clean change. For the CTO, split a
   cross-seat feature and catch a worker report that contradicts a failing check. For
   mechanical work, rename a field without changing serialized keys and update a repeated label.
2. Run each candidate and the current baseline three times on fresh copies. Hold prompts,
   tools, permissions and limits fixed. Start with the existing 15-minute, 100,000-token
   worker budget. Have a reviewer score anonymized results against checks set in advance.
3. Compare first-pass successes, missed issues, false alarms, timeouts, retries and cost
   per accepted result. Include failed attempts in the cost. Reject a route that breaks
   scope, loses usage reporting or silently changes provider. Expand a close trial before
   changing defaults.
