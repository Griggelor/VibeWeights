# dev41 candidate — serialized native activation messages

Implementation and CI pending. This is the transport/provenance layer, independent of successful learned translation. dev37/dev38 learned bridge admission failed; dev40 receiver-aware evaluation pending. Do not equate exact native communication with a universal latent language.

## Contract

Bounded byte envelope: four-byte big-endian header length, canonical JSON metadata + metadata SHA256, safetensors FP32 latent payload + payload SHA256. B×T×H (B<=4,T<=128,H<=4096), finite, bounded header/payload, exact shape/dtype, session/episode, immutable store identity, boundary and ordered route. No token IDs in metadata, but latents may retain information about the input; not a privacy or authentication protocol. Trusted local integrity, not a signature, no protection against a fully malicious sender rehashing a forged packet. No distributed network, persistent broker, cryptographic trust, KV cache, padding, cross-model token alignment or scheduling.

Each recipient loads its own FragmentStore/span, checks exact session/episode, model manifest and dimensions, validates every ordered native block digest and route continuity from embedding boundary. No skip except a locally approved, previously admitted LatentBridge bound to exact source/target store and boundaries; bridge manifest and tensors rechecked. The receiver needs explicit bridge allowlist, including when validating a later packet route. Final norm/head only at terminal native model boundary. Failed candidate bridge cannot enter via supported loader. In-memory raw packet and artifact provenance validation, not proof that arbitrary hostile code computed the claimed activations. Default direct replay unchanged.

## Validation

Two tiny integration tests: independent stores, byte file exchange with original snapshot unavailable, exact replay output, mutation, wrong session/episode/model, broken route, unapproved bridge, incomplete boundary. Real pinned Qwen3 3 fresh varied prompts, all three original partition scales6/8/16. Each hop uses a new store and serialized bytes, no shared live activation tensor, compare all logits to native direct replay, require exact equality; report packet sizes/hops/argmax and max error. No learned translation used in real trial unless independently admitted in a later separate experiment. This is a prerequisite for richer communication, not autonomous execution or heterogeneous alignment. CPU target only unless explicit device run; no measured latency advantage.
