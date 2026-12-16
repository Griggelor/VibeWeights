# dev652 — close read-only SQLite audit handles on Windows

Original dev648/650/651 full Windows CPU tests failed solely at temporary directory cleanup (WinError32 on consented-public.sqlite), and dev651 Windows actual diagnostic likewise failed at cleanup of joint.sqlite. Linux dev651 report completed 108 scalars, 39 differing from original, max2.9802322387695312e-8, zero decision sign changes. Cross-platform report comparison skipped, not qualified.

Use contextlib.closing for read-only SQLite connections in original audit scripts and diagnostic. sqlite3.Connection's own context manager manages transactions, not connection lifetime. Close explicitly before temporary directory cleanup; retain read-only URI, all original exact material, semantic, scoring and hash checks. No change to historical results, algorithm, or thresholds. Repeat original canonical cross-platform comparison and full CPU. Preserve failed run records.
