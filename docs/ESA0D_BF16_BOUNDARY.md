# ESA-0d — BF16 native material boundary

2026-12-16. Follow-up to ESA-0c exact head 9127530399587d34f24e89d2600be0a902ae08f3; focused and full CPU CI pass (49889159537,49889159397). Separate research branch, no production or P0 change.

## Contract

Intended factor product D=A B^T, realized child C=BF16_RNE(FP32(W)+FP32(D)) and realized delta C-W are three distinct objects. BF16 rounding of the sum can annihilate small updates or introduce directions outside rank(D). Store exact parent identity, factor identity, actual rounded child identity and independent rounding audit; no raw replacement tensor may be mistaken for a delta. A chunkwise FP32 prediction may differ from a full native BLAS GEMM because the arithmetic kernel differs. Report bit mismatches rather than silently accepting tolerance. Numeric equality and signed-zero bit identity distinct. Original parent immutable. No NaN/Inf accepted. No full model archive from a projection only.

This stage implements independent NumPy RN-even BF16 bit encoding/decoding and bounded row-and-column-block verification of parent/child/factors. Norms accumulated FP64, relative rounding error against intended product, actual/predicted numeric error, bit mismatches, unchanged/annihilated coordinates, and stored-array digests. Formula uses FP32 product and addition explicitly; it is not an assertion of equivalence to every Torch kernel. Full candidate materialization is optional and separate from audit; chunk size a contract. No dense ambient FP32 delta in the auditor; parent/child BF16 input arrays exist. Logical block bound not peak RSS.

Fixed synthetic matrix 3072x8192 (actual Phi down projection shape), seed 20261219, rank4, parent BF16 drawn from normal distribution scale .02, relative intended norm targets .0001/.001/.01/.03. Also exact ties, signed zeros, nonfinite/mismatch cases and a deterministic rank-one update whose rounded delta has larger matrix rank. Evaluate exact generated child and deliberately altered child; no semantic result. Compare independent Torch BF16 casts on fixtures in full suite if available. Two platforms with fixed block 128x1024. This is a material audit, not a production gate or native assimilation qualification.

Native follow-up uses pinned Phi checkpoint and original candidate material; no historical private material. Fresh synthetic factors on native parent may characterize rounding, but semantic transfer requires positive source controls per ESA1 contract. Record all refusals and original results.
