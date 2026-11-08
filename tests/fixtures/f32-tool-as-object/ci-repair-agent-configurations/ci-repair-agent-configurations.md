# Effects of Mendwright Agent Configurations on Automated Repair of Failing Continuous Integration Builds

*Master's Thesis Proposal*

## Introduction to the Topic

Failing continuous integration builds block merges and cost development teams hours of diagnosis per incident [@Ilic24Builds; @Lindgren24Taxonomy].
Language-model agents that read build output, edit code and re-run the build are now proposed as automated repairers for such failures [@Bauer25Agents].
These agents differ less in their underlying model than in their configuration: how work is split between agents, and which context each agent sees.
Published repair rates mix both factors, so a team choosing a configuration cannot tell which of them produced a reported improvement.
This thesis aims to establish to what degree Mendwright's agent configuration, with the model held fixed, changes how many failing builds it repairs and how good the accepted repairs are.

## Contribution to the State-of-the-Art

Prior work on agent-based repair falls into two clusters.
Repair studies report the success of one agent configuration on issue or build benchmarks, each pairing its configuration with a different model [@Bauer25Agents; @Chen26Repair].
Counting passing builds alone overstates their success, because an accepted patch can overfit the failing test [@Haddad25Overfit].
Architecture studies compare single-agent and planner–executor designs on general coding tasks, but not on build failures, whose context is dominated by long build logs [@Moreau25Planner; @Sato26Logs; @Rossi26Context].
Both clusters share a limitation: configuration and model vary together, so none of these studies isolates the effect of the configuration on build repair.
The thesis fills that gap with a controlled comparison in which each configuration runs on the same models, tied to the research questions below.
Answering them matters because Mendwright exposes exactly the two architectures and the two log-context conditions compared here and ships the planner–executor architecture with the truncated log excerpt as its default [@Moreau25Planner], which teams that adopt it run unless evidence tells them otherwise.
The thesis therefore evaluates Mendwright itself: what will be new is a within-model estimate of how Mendwright's four configurations, its default among them, differ on build repair, for the teams that run Mendwright.
The deliverable is an evaluation of a specific instance: a controlled comparison of Mendwright's four configurations on a public benchmark of reproducible build failures.

## Research Focus and Research Questions

The focus is the effect of Mendwright's agent configuration — the split of work between agents and the build context they receive — on repair success and repair quality, with the underlying model held fixed.

1. To what degree does the repair rate on reproducible build failures differ between Mendwright's single-agent and planner–executor configurations when both run on the same model?
2. Under which failure categories does access to the full build log change the repair rate of either Mendwright configuration?
3. To what degree do accepted repairs from the two architectures differ in patch size and in their judged maintainability?

## Methodology for Research: Empirical Model Evaluation

All three questions ask what the agent configuration alone changes about repair outcomes, with the model held fixed.
An empirical model evaluation isolates that effect: it runs every configuration on the same benchmark failures with the same model, and measures repair rate, patch size and maintainability the same way for each.

### Data and Baselines

The evaluation uses a public benchmark of about three hundred reproducible build failures from open-source projects, released for research use under a permissive license and labelled with five failure categories [@Ilic24Builds].
Baselines are the benchmark's published non-agent repair tool and the single-agent configuration with the truncated log excerpt, against which each added configuration element is measured.

### Experimental Setup

Both architectures are taken from Mendwright, an open-source agent framework that implements them [@Moreau25Planner], so the thesis configures existing agents rather than building one.
Four configurations cross the two architectures, single-agent and planner–executor, with two context conditions, a truncated log excerpt and the full build log (RQ2).
The models are two current model families, one open-weight and one hosted, chosen at the start of the thesis as the most recent release each family offers and documented with their version identifiers and access dates.
Every configuration runs on both models, so architecture effects are compared within one model rather than across models (RQ1).
The open-weight model runs on the research group's GPU server and the hosted model on the group's API budget; the per-run cap on tool calls and tokens is set so that the full design fits that budget, and the failure set is subsampled per category if a pilot shows that it does not.
A repair counts as accepted when the build and the originally failing test pass in a fresh container.
Failures published after a model's training cutoff are reported separately, because earlier failures may have been seen in training [@Novak26Leakage].

### Analysis

Repair rates are compared per model with a paired test over the same failures, because both architectures face identical inputs (RQ1).
The per-category difference between the two context conditions identifies where full logs help or hurt (RQ2).
Patch size is measured in changed lines, and maintainability is judged in a manual audit of a random sample of accepted patches against a published patch-quality rubric [@Chen26Repair], with the sample size fixed after a pilot audit of twenty patches (RQ3).
If engineers at an industry partner volunteer, they additionally rate a subset of the audited patches; these ratings only illustrate the audit, and RQ3 is answered from the audit alone.
Each configuration runs three times per failure, and variance across runs is reported alongside the means, because agent runs are not deterministic.
The thesis expects a configuration effect smaller than the model effects that repair studies report [@Bauer25Agents]; a negligible effect would refute the premise that configuration is worth tuning.
Foreseeable limitations are the single benchmark and the two model families, which bound generalization and are stated as such.

## Timeline

The thesis starts in April 2027 and is submitted in September 2027.

## References

---
references:
- id: Ilic24Builds
  type: paper-conference
  author:
  - family: Ilić
    given: M.
  issued:
    year: 2024
  title: A Benchmark of Reproducible Continuous Integration Build Failures
  container-title: Proceedings of the Westerfell Conference on Mining Software Repositories
  DOI: 10.88888/kccy3bmg
- id: Lindgren24Taxonomy
  type: article-journal
  author:
  - family: Lindgren
    given: S.
  issued:
    year: 2024
  title: A Taxonomy of Continuous Integration Build Failures
  container-title: Zellberg Journal of Empirical Software Engineering
  DOI: 10.88888/qm5w3skz
- id: Bauer25Agents
  type: paper-conference
  author:
  - family: Bauer
    given: L.
  issued:
    year: 2025
  title: Agents that Fix Builds
  container-title: Proceedings of the Caldrisse Conference on Software Engineering
  DOI: 10.88888/k3x53xc5
- id: Chen26Repair
  type: article-journal
  author:
  - family: Chen
    given: Y.
  issued:
    year: 2026
  title: Repair Quality Beyond Passing Tests
  container-title: Zellberg Journal of Empirical Software Engineering
  DOI: 10.88888/cfutwp3d
- id: Haddad25Overfit
  type: paper-conference
  author:
  - family: Haddad
    given: R.
  issued:
    year: 2025
  title: Overfitting Patches in Automated Program Repair Revisited
  container-title: Proceedings of the Caldrisse Conference on Software Testing
  DOI: 10.88888/ke9b3hcb
- id: Moreau25Planner
  type: paper-conference
  author:
  - family: Moreau
    given: J.
  issued:
    year: 2025
  title: Planner and Executor Agents for Code Changes
  container-title: Proceedings of the Korvald Workshop on Language Models for Code
  DOI: 10.88888/m2zrzccf
- id: Sato26Logs
  type: paper-conference
  author:
  - family: Sato
    given: K.
  issued:
    year: 2026
  title: Long Build Logs as Context for Code Agents
  container-title: Proceedings of the Westerfell Conference on Software Maintenance
  DOI: 10.88888/k3khxxad
- id: Rossi26Context
  type: article-journal
  author:
  - family: Rossi
    given: E.
  issued:
    year: 2026
  title: How Much Context Do Code Agents Use
  container-title: Jarnvik Journal of Machine Learning Research
  DOI: 10.88888/k6pqr77b
- id: Novak26Leakage
  type: paper-conference
  author:
  - family: Novak
    given: P.
  issued:
    year: 2026
  title: Benchmark Contamination in Code Language Models
  container-title: Proceedings of the Lunderby Conference on Machine Learning Evaluation
  DOI: 10.88888/tj6uwkvp
---
