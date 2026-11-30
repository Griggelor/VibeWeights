# Durable research checkpoint archive

Actions artifacts expire after 90 days. The explicitly pinned dev83, dev84 and both dev86 archives are retained as exact original ZIP bytes, with outer SHA256, inner checkpoint SHA256, all member digests and complete experiment status verified. No native third-party pretrained tensors are included in these checkpoint archives; reconstruction still needs the pinned model revision.

The workflow verifies downloads on pull requests with read-only permissions. Only a merged main push or main manual dispatch may create a **draft** prerelease in the same repository (research-checkpoints-dev86), not a public application release. Existing assets cannot be overwritten: matching byte length, digest where supplied and actual download SHA256 are required. A partial failure can resume with already verified assets; mismatch fails closed. The archive-manifest.json records IDs, run IDs and byte digests. Draft remains unpublished; repository maintainers control publication. The archived bytes no longer depend on Actions artifact retention after successful verified upload, but GitHub repository availability and deliberate deletion remain external risks.

No release asset is claimed to exist until the archival workflow succeeds. To extend this scheme, use a new reviewed pin list and tag for subsequent checkpoints. Keep the historical pin list and existing draft assets unchanged. This archive is separate from evolutionary selection and application release versioning.


## Actual main verification — 30.11.2026

Archive: main workflow46504227176 successful, draft release ID463894925, all five actual uploaded assets (four original archives plus manifest) downloaded and verified; not published. dev83/84/86 no longer dependent on expiring Actions artifacts. dev88 archives must still be added separately before expiry 2027-02-28.

[Main workflow](https://github.com/Griggelor/VibeWeights/actions/runs/46504227176); archive job 142152300616. Existing assets unchanged, no publication. All four CPU jobs successful after integration.
