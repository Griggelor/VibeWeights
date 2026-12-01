# dev108 — short target-device native operator preflight (candidate)

Preparation only, consistent with P3 roadmap's allowance for a short device probe at a concrete integration risk. No new research main line, no model import, no changes to any model, population, policy, weights or archive.

Current sources: Qwen FragmentStore supports explicit cpu/cuda device but its real heterogeneous population trials are CPU. NativeOlmicroPrefix loads CPU material and explicitly rejects non-CPU input; recurrent state and attention mask allocations currently CPU. LoopedParityCore is NumPy FP64. An affine population device PASS is insufficient to establish the required native operators. The new small independent operator check executes embedding/linear/RMS, masked causal attention, depthwise convolution + recurrent outer-product state update, and indexed sparse FP64 accumulation on the requested device. Compare against same-operation CPU FP64 reference with fixed 2e-5 FP32 and 1e-12 FP64 tolerances. The indexed accumulation is a capability probe, not the original WSP algorithm or parity proof. Verify actual result tensor device/dtype/shape, synchronize requested GPU, fail on error or numerical mismatch. No CPU fallback. Per-check status supports distinguishing unsupported FP64 from other failures; any failure fails overall. Device total memory is reported by the backend, not a physical UMA residency measurement.

After installing the existing project environment on target Windows, run:
```powershell
python scripts/probe_native_device.py --require-windows --device cpu --output native-cpu.json
python scripts/probe_native_device.py --require-windows --device cuda:0 --output native-gpu.json
```
No automatic driver/backend changes. GPU may legitimately fail; no substitute CPU PASS. Three standalone CPU tests ran locally successfully before submission (same operator code except unused import removed; repository tests use package import); exact checked-in CI pending. No claim of actual target GPU execution, native-model parity, full runtime, Q4, performance or physical residency. Continue P2 gates first.
