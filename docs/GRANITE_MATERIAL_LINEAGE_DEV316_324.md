# Granite material provenance — exact historical and reconciled runs

2026-12-12. Independent saved-evidence check, not model execution, new training, admission or an integrated end-to-end rerun. Main dev314; research dev412. This document records material identities independently of code integration.

## Pinned original chain

| Producer | Original Actions run | Exact final artifact | ZIP SHA256 |
|---|---:|---:|---|
| dev316 | 48164005544 | 16221841660 | e80c92207d16be1e17e7f3926823c0ed55f2734149ba5e09a9a6979139cfd5bd |
| dev320 | 48170571686 | 16224138859 | 26eedf9dcf7759e767a132017fab9c121753fd9aa83f9295dc16c9331db96163 |
| dev322 | 48176101935 | 16228790412 | d790d4374eb0c38aa9110521d190be4e54a002619e96e4710d4a61999ff130b9 |

Historical dev320 pre-cold16224430889 SHA9722a562c453ec63f6f66c01e710d5656884a0d14c3b33bc6585b863171bdf1b, final report58b5321fdde0852711bdda40efcfa2da940be9868b2e8b9f53533d7cc8d400b7. Historical dev322 pre-cold16224759643 SHA4132b1d9a394d4515322f49f985905a5c06f5605835fc8e1a78c88462f304e73, final reportcccffe531fca0ed296543545f1cd67ad24cf0d605e629308a1773efcd1e7e365. Every pre-cold member equals final exactly, cold records exact.

Actual dependency files checked against producer pins and raw bytes:
- dev320, dev321, dev322 workflows download **historical** dev316, not reconciled dev316.
- dev323 and original dev324 download historical dev316, dev320 and dev322. dev323 loads exact new-a/new-b/domain/renderer pins, and dev324 imports same loader. Neither uses dev321 output or reconciled dev320/dev322 material. No inference-time host-supplied slot in these particular growth/rendering experiments; this is not autonomous competence acquisition.
- Reconciled dev316 final16571343751 and dev320 final16578219089 are independently audited sibling runs. No silent substitution. A successful combined-code rerun verifies the experiment on that code tree with its historical pinned inputs; it is **not** a new serial learning lineage.

| Material | Original file SHA256 | Original state SHA256 |
|---|---|---|
| world-a | 693d6d69a307ffd13619ae770723de05dbf5a24977a61d732eb1251f1ad140a0 | 2de0aea58c8e5f5c4a4a4ba06cf2f2e17d2da1e7c0812d22551459cee9afeabc |
| world-b | c99535841ec3bcf3ae7c1ddbb09d18f435815664f6eb22516d9e3cafe860055e | 63bd970df1d1bdf74de5bdb3b2f6b75c897dfe3dcd0efa085822f3f78d139853 |
| domain | 00e6043937479960d3dc52bf443e3e7172c381aafa2b0d93225b271ef25af69f | 2c2431ddb3e7fc50c51c1b5541c881e4eac152c0b36594fb78f4fc13b8c2c567 |
| renderer | 93a5c00d3768cffbb168a23c47ba7696f040254660ad09f87125b7b446790888 | 42b62759ec8365f3a8680640cdaeda42c1cd3c52cf6ede6ca4865c52e9fe1d87 |
| new-a | 58b6ad233a9fc7542bf9c23dd11089bc5bd17f82ee3102026f2af90b1b3c01d8 | 3689f9f782b7f642636ba6a5817c1839ec9eb346a41eebc17bf86075ec5a0ee2 |
| new-b | 8212dfd47faa15395124d5716ea305da4e687050fccded0225bf63158f669264 | 861e1bafa0c379694226ca8dfb9731169cb9038df8e9d4128de6490084f4e5e0 |

## Independent numerical comparison

Seven original ZIPs, CRC and recorded hashes, 30 actual material state checks. Historical vs reconciled dev316 both keys-early/keys-self files and all non-value tensors exact. Only values differ: A7858 elements, max abs5.111098289489746e-6, relative L2 8.904263443643008e-7; B7930 elements, max abs4.1365623474121094e-5, relative L2 3.6529920093991458e-6. Historical vs reconciled dev320 domain exact, embedded renderer gate exact, only unknown_value differs967 elements, max abs4.266621544957161e-7, relative L2 5.577176980557909e-7. Identical task summary is not bit-exact tensor identity. No underlying numerical cause asserted.

## Historical dev322 independent functional evidence

Recomputed 104 calibration choices,108 address rows,180 generation arm rows,308 recorded updates. Held old16/16,new8/8,unknown8/8,neutral4/4, conflicts0. New recall A7/8 B8/8 vs prior1/8 each; counterfactual flips7/8. All old16, unknown8, neutral4 prior-logit sequences exact per world. Parent absolute old recall still8/16. Original bounded additive growth gate PASS, no general semantic gain/assimilation/autonomous growth/admission. Saved evidence audit, no model or gradient rerun. Current reconciled dev322 actual remains separately pending.

## Required next
1. Keep exact historical artifact chain and all negative original gates.
2. Independently audit each reconciled result and bind actual consumed dependency IDs and material states.
3. If a new end-to-end material lineage is required, prospectively pin the actual newly qualified materials and rerun dependent stages with unchanged scientific controls; never replace historical pins retroactively or claim equality from similar scores.
4. Permanent release archive still unresolved (HTTP403); independent audit script and JSON in local supplement. No permission changes.

PR488 comment7638483804; local audit audit_granite_lineage_316_322.py/.json.
