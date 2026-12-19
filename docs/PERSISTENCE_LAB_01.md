# Persistence lab 01: context to a scoped journal

This experiment is anchored to `Griggelor/VibeWeights` PR #892 at commit `b93572e3ed025f2f59c6ab52e861b2fa29686b17`. Run from the repository root with its normal dependencies and artifacts installed:

```sh
python scripts/persistence_lab_01.py
python -m pytest -q tests/test_persistence_lab_01.py
```

The first command prints a deterministic JSON report with every expected and actual value. It exits nonzero on any failed comparison or subprocess error. It uses a fresh temporary directory, removed after the run. Four separate processes successively seed the actual `Application` session journal, reopen it, revise it, and reopen it again. The only interprocess handoff besides that SQLite journal is a small temporary JSON file of revision IDs used for optimistic concurrency. No result or fact value is handed through that file.

## Protocol and interpretation

The host supplies structured facts as explicit interpretations of fictional context; there is no language parser or teacher. A proposal is not available before its distinct explicit adoption turn. In world `blue`, Mira's transport is `boat` and drink is `tea`; in counterworld `red`, Mira's transport is `train`. In a new process and session, the application receives new typed questions and no source context, verifying both values, the conflicting counterworld value, and unknown world/property controls. Then the host replaces blue's transport with `bicycle` using the exact current revision and withdraws red's transport. A second cold process checks the replacement, the withdrawal, and retention of the unrelated drink. The probe checks 11 predetermined comparisons. All results are conditional on explicitly adopted fictional assumptions; no empirical truth is claimed.

The experiment calls `Application.semantic_fact`, using its existing `DialogueMode`, `SessionJournal`, and `KnowledgeLedger`, rather than a separate mock store. It checks persistence and scoped exact lookup, not reasoning from a general rule: the questions specify the subject and relation. The context interpretation, world, queries, and expected answers are supplied by the host. Identical keys and different values across worlds test isolation; unknown fields test absence. Withdrawal changes the current head; it does not physically erase historical journal records. Current lookup and revision tests do not establish secure deletion.

The report is a deterministic functional measurement of a small controlled case set, not model accuracy, generalization, statistical evidence, or parametric learning. It makes **zero model calls and zero weight updates**. New tasks are exact structured lookups, not unseen linguistic paraphrases. Four processes and the temporary disk-backed journal make a real cold reopen test; they do not prove persistence after power loss, backup restoration, or software upgrades.

## Subsequent parametric experiment (not run)

1. Pre-register a larger balanced collection of fictional worlds and facts, with conflicting values in different worlds and independent untouched facts. Separate training, validation, and held-out entities, relations, and paraphrase templates before creating examples. Include invalid, ambiguous, unknown-world and unknown-property questions. Keep labels and revision history unavailable to the model at evaluation. Report split construction and contamination checks.
2. Pin model/tokenizer and hardware, seed, training budget, optimizer and stopping rules. Measure a frozen model before training, a matched no-update control, and a journal/retrieval-assisted control with its extra input identified. Train a separate model or adapter only on authorized training examples; record exact examples, checkpoints, data hashes, parameter changes, and cost. No live journal or teacher may supply answers during the parameter-only evaluation.
3. Evaluate the original and updated weights in fresh processes on the same held-out questions, with world identity in the prompt but no fact, journal retrieval, teacher, or answers. Score exact answers and justified abstention by an independently specified evaluator; report per-world accuracy, unknown false-positive rate, counterworld confusion, and paired differences with uncertainty across cases and seeds. Also report raw responses and failures. Any input context containing the target fact is a distinct context-assisted condition, not parametric recall.
4. Apply a separately documented correction or removal training stage. Re-evaluate the corrected fact, conflicting world, unrelated held-out facts, and a general capability set after another cold reload. Record stale-answer rate, correct replacement, abstention after withdrawal, and retention/forgetting relative to each baseline. Parametric deletion is a separate empirical claim and cannot be inferred merely from failure to answer.
5. Set acceptance thresholds and sample sizes before execution, analyze failures and multiple comparisons, and repeat across seeds. A gain in this journal experiment is not evidence that these future gates pass; publish negative and inconclusive results as well as successes.
