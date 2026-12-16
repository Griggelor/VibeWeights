# ESA-0d — original BF16 boundary evidence (2026-12-16)

Exact original head 243913c878caa14a9d77134bb2796839a8bf7d0b, [PR818](https://github.com/Griggelor/VibeWeights/pull/818), [run49900705445](https://github.com/Griggelor/VibeWeights/actions/runs/49900705445). Both original focused jobs SUCCESS: Ubuntu 33 passed, 1 skipped in .25s, Windows 33 passed, 1 skipped in .66s. Skip = optional Torch comparison (lean NumPy-only jobs); full CPU/native workflows separate. Original ZIPs downloaded and SHA256/CRC independently checked.

| Artifact | ZIP SHA256 | JSON SHA256 |
|---|---|---|
| 17047561603 Ubuntu | 67611bf53712704323b1b7d88865bd36eaeca3da94c3df0d4ee211668309d439 | 6a7b211cdb11a4be756e72406575eedebc54e3d78e126ca579faef8457a217ed |
| 17046243543 Windows | 38101a0bb5cdc825b5aa8b1be54dda9b1ce0d204793d197b3234efa3c1d9c450 | 9dc4c36d11a61d4a40dacf2115c4ac959726a41902507c677982344b1d611e26 |

Parsed JSON reports identical; all parent/child/factor hashes, counts and reported scalar results equal. Raw JSON bytes differ. Four cases, 25,165,824 coordinates each, max working tile 131,072 elements. Generated-child predictions exact by construction in same arithmetic; adversarial tests detect altered child and signed-zero-only bit differences. Independent actual Torch cast check not exercised in these lean jobs.

| Target relative norm | Rounding relative error to intended D | Realized relative parent change | Annihilated coordinates |
|---|---:|---:|---:|
| .0001 | .9770409064 | .00003011436 | 24610185 |
| .001 | .7704602128 | .00085691323 | 19900664 |
| .01 | .1644931229 | .01012733349 | 5249415 |
| .03 | .0553065837 | .03004559809 | 1860168 |

BF16 merge can remove much of a small intended parameter change and increase mathematical delta rank; neither effect implies corresponding semantic score change. Preserve FP32 factors, native replacement weights and immutable parent identity separately. This synthetic parent is not actual Phi; no physical GPU/peak memory or semantic result. Actual native parent rounding and fresh source fits are separate [PR819](https://github.com/Griggelor/VibeWeights/pull/819) / [run49901293632](https://github.com/Griggelor/VibeWeights/actions/runs/49901293632). Original evidence ZIPs not permanently archived by release protocol. 
