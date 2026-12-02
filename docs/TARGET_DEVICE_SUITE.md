# dev118 — consolidated target-device diagnostic (integrated, 02.12.2026)

One sequential command from an existing compatible environment, using actual operator checks and all three pinned native families, plus mixed resource and work-budget replay. Includes dev117 native buffer ceilings. No installation, backend selection, CPU fallback, production population mutation or physical memory claim. Each child has its own process, explicit device, bounded timeout, output directory, durable stdout/stderr log and hash-checked report index; nonzero exit, wrong device, absent required proof or malformed report stops the suite. Existing probe contracts remain the actual numerical checks. Separate processes avoid falsely treating process-local allocator peaks as one concurrent measurement. The exact original dev110 Olmicro reference artifact 15545023487 is now durably preserved in unpublished draft release 466821704, asset 823865066 (outer SHA256 821309ce5d83b79c651dcac757c29b540bbbe4f001d144abd565e8112ea57ad4, inner safetensors SHA256 9ed90a1ac3915e8120b2ec6eab3b07d48344d6163fd4d30c1b45cba0f3cb451e); Main archive run46959077296 downloaded and verified all three assets. The original Actions artifact expires 2027-03-01; Maintainer target runs use the durable identical ZIP bytes, without publication or fallback. Read-only CI explicitly uses the original pinned Actions artifact (expires 2027-03-01); draft asset access returned HTTP 403 under the CI integration token. No privilege increase or publication. Before expiration, choose a separately authorized CI retrieval method or a verified identical regenerated reference; do not silently change the pin.

## Windows target run

From the repository root in an existing Python environment with compatible PyTorch GPU build and the pinned Transformers 4.57.1 research dependencies. Obtain the exact original reference artifact (GitHub CLI authentication may be required):

```powershell
# Repository maintainer authentication required for the unpublished draft asset.
cmd /c 'gh api -H "Accept: application/octet-stream" repos/Griggelor/VibeWeights/releases/assets/823865066 > reference.zip'
python scripts/unpack_target_reference.py --archive reference.zip --output reference
python scripts/acquire_olmicro_source.py --output olmicro-data --pins evidence/olmicro-275m-source-pins.json
$revision = "2752cd9f2d2e1e3e30e6686b3dbc23d8bcab875c"
New-Item -ItemType Directory -Force upstream/weights/networks | Out-Null
foreach ($name in @("LICENSE","weights/run.py","weights/networks/parity.json","weights/networks/parity.npz")) {
    Invoke-WebRequest "https://raw.githubusercontent.com/mbzuai-oryx/LoopedWSP/$revision/$name" -OutFile "upstream/$name"
}
python scripts/probe_target_suite.py --require-windows --device cuda:0 --budget-bytes 2147483648 --olmicro-data olmicro-data --olmicro-reference reference --wsp-source upstream --output target-gpu
```

The example cap is persistent owned weight payload only, not a physical limit; use a suitable measured headroom. New output directory required, never overwrite prior runs. If a probe fails, preserve suite.json/logs and resolve the specific issue; do not skip it or substitute CPU. For comparison, same command with `--device cpu --output target-cpu`. Qwen source acquisition in existing probes may require network access or an existing HF cache. The suite does not install drivers or dependency versions. The actual Windows/HIP run, physical adapter/system UMA telemetry and production integration remain separate acceptance gates. All five actual CPU stages PASS in run46947321846, plus all4 CPU configurations; PR106 merged. [Actual CI summary](../evidence/v08-native-buffer-and-target-suite-ci.json).

Dev124 also requires the integrated dev119 coalition named-buffer guard and dev121 scoped memory report in the mixed child. Their earlier standalone CPU proofs passed; the upgraded complete suite must pass before integration. Host RSS/working set and GPU allocator peaks remain separate measurements, not physical UMA acceptance.


Integrated dev124 (02.12.2026): corrected exact-head CPU matrix and all5 actual stages PASS (run46960171393). Original read-only CI draft retrieval failed HTTP403; CI now deliberately uses identical original pinned Actions ZIP until authorized long-term retrieval is established; maintainer durable reference unchanged. See [actual summary](../evidence/v08-q4-material-and-upgraded-suite-ci.json).
