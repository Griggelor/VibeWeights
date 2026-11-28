# dev40 candidate — receiver-aware latent bridge training

Real experiment completed; strict admission failed. dev37/dev38 same-source latent reconstruction remains below the unchanged downstream acceptance gate. dev38 RMS normalization lowered mean downstream logit error but no representation admitted. This experiment targets the receiving fragment's actual behavior rather than raw latent similarity alone.

## Contract

DecoderSpan.forward remains inference-only and calls the same execution code. Separate explicit forward_grad accepts a gradient-bearing input in normal grad mode, verifies frozen eval-mode original layers and rejects inference-mode parameters. Gradients propagate only into adapter parameters, not original frozen weights. No change to source/gap/suffix/norm/tied embedding weights. Tests compare inference/gradient forward output and original parameter equality.

Initialize token-rms-v2 bridge from paired training activations by the same rank32 ridge fit. Refine both low-rank factors and bias through actual frozen suffix + original final norm/tied head using training reference final-token logits. AdamW lr1e-4, zero decay, fixed 3 epochs, 72 steps for the real 24-prompt set, gradient clip1, objective normalized logit squared error plus .05 normalized gap-residual squared error. Explicit bounded training <=128 steps, <=4 epochs, <=512 tokens. No validation checkpoint search, no final holdout activations or logits computed before training ends. The reference gap still supplies privileged training targets; this is receiver-aware distillation, not autonomous task learning. The initial paired bridge and refined bridge use same parameter budget and exact frozen objects. Manifest adds training policy and frozen-receiver report, still requires identical strict downstream gate from dev37. No threshold relaxation, no reload of failed artifact.

## Real experiment

Prespecified gap6→8 (two blocks), chosen after dev38 showed strongest RMS improvement there, same 24 training prompts, 12 fresh evaluation prompts explicitly disjoint from all earlier evaluation and training. Three arms identity, matched initial RMS bridge, receiver-refined bridge. Report final-token argmax, mean/max downstream relative logit error and boundary error, training epoch loss and actual steps. Tiny Qwen3 tests for input gradient and parity, original weights frozen, bounded fit and strict gate. CPU real workflow, optional explicit GPU device but no target-hardware acceptance. No heterogeneous alignment, universal latent communication, autonomous assimilation or production speed claim. Later steps depend on measured outcome.

## Actual result

[CI 46187568908](https://github.com/Griggelor/VibeWeights/actions/runs/46187568908), job141110813182, code138d86ac6abc6eb927c507ddbe1b63aaf0ac6b55. Identity8/12 final argmax, initial RMS10/12, receiver-refined10/12; mean logit relative .3939/.2578/.2368, max .6025 refined. 72 steps, mean training losses .08581/.06202/.04860, 66,560 parameters, 45.657s CPU. No admission, no reload; tiny CI green, baseline pending at recording. [Evidence](../evidence/v08-receiver-bridge-ci.json). Receiver loss improved measured mean error but no improvement in argmax vs initialization. Gap imitation is not itself necessary for a new task competence. Next direct verified usage task learning for inner spans, no gap supervision.
