# Durable research checkpoint archive

Actions artifacts expire after 90 days. The explicitly pinned dev83, dev84 and both dev86 archives are retained as exact original ZIP bytes, with outer SHA256, inner checkpoint SHA256, all member digests and complete experiment status verified. No native third-party pretrained tensors are included in these checkpoint archives; reconstruction still needs the pinned model revision.

The workflow verifies downloads on pull requests with read-only permissions. Only a merged main push or main manual dispatch may create a **draft** prerelease in the same repository (research-checkpoints-dev86), not a public application release. Existing assets cannot be overwritten: matching byte length, digest where supplied and actual download SHA256 are required. A partial failure can resume with already verified assets; mismatch fails closed. The archive-manifest.json records IDs, run IDs and byte digests. Draft remains unpublished; repository maintainers control publication. The archived bytes no longer depend on Actions artifact retention after successful verified upload, but GitHub repository availability and deliberate deletion remain external risks.

No release asset is claimed to exist until the archival workflow succeeds. To extend this scheme, use a new reviewed pin list and tag for subsequent checkpoints. Keep the historical pin list and existing draft assets unchanged. This archive is separate from evolutionary selection and application release versioning.


## Actual main verification — 30.11.2026

Archive: main workflow46504227176 successful, draft release ID463894925, all five actual uploaded assets (four original archives plus manifest) downloaded and verified; not published. dev83/84/86 no longer dependent on expiring Actions artifacts. dev88 archives must still be added separately before expiry 2027-02-28.

[Main workflow](https://github.com/Griggelor/VibeWeights/actions/runs/46504227176); archive job 142152300616. Existing assets unchanged, no publication. All four CPU jobs successful after integration.


## dev88 archive candidate

dev88 archive PR74 merged 9f8df08e4f887cea12df63b7da71343d1768d4fc after read-only archive run46509155975 successful (both exact ZIPs 23,032,859 + 22,913,532 bytes, verifier2 tests, Linux CPU both successful, Windows matrix still running at merge). Main archive verify job142169775702 successful, draft upload job142172041821 queued at last check; durable dev88 storage not yet confirmed.

[Main workflow](https://github.com/Griggelor/VibeWeights/actions/runs/46509815565); exact pin list [dev88](../evidence/research-checkpoint-archive-dev88-pins.json). Existing dev86 archive unchanged.


## dev88 durable archive confirmed

dev88 durable archive COMPLETE: main run46509815565 jobs142169775702 and142172041821 successful; unpublished draft release463936115, both original checkpoint archives and manifest actual uploaded bytes downloaded and SHA256-verified. CPU archive PR run46509155862 all green; historical dev86 draft unchanged.

[Successful main workflow](https://github.com/Griggelor/VibeWeights/actions/runs/46509815565). Full-material dev93 files are much larger than old portable ZIP budget; dev94 directory checkpoint is separate and does not yet claim durable large-file upload.


## dev90 preservation pending

no_recall_training: artifact 15423489627, outer 6c307d1d51e9a871edf800ff7ec0c02af159992eabe4620c13ee1db3a6cb9a2f, inner 296f9dd43453829255bcb0a6bcd07bd4bb6e3c0f01a62fe0892489f526466a4e, expires2027-02-28. All six final dev90 branches preserved in Actions; durable draft not yet created.

recall_training: artifact 15425255688, outer 66a5ddec302844211f82dc373f7c42bd4b35a3e7bf21427ba9c855e981873887, inner f7b6e44e464b27358afbc8c56a19421c6c130003cf3cd9ab49e524d296da0a33, expires2027-02-28. All six final dev90 branches preserved in Actions; durable draft not yet created.
