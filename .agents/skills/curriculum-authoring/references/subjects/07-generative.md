# Subject Guide ⑦: Generative (subject.v1)

Read before authoring. Common specs: SKILL.md §5 + `docs/content-schema.md`. **Starts thin** (minimal chapters — low-priority branch).

## Goal & reader
Core generative ideas (latent space, denoising) + practical tool sense (diffusers).

## Stack profile
- Practice: `pytorch` (mini VAE/diffusion) · `diffusers`.
- Principle cells (owned): **reparameterization trick · noise-schedule computation — these two only.**
- Tabs banned. Execution fully STATIC.

## Cells
Mini-VAE loss assembly (reconstruction + KL term — the weighting's position is the learning point) · one diffusion step (predict noise → denoise step) · diffusers pipeline setup (load model → scheduler → generation params).

## Outputs
Generated samples = `image` (pre-rendered, committed + reproduction source & seed; caption must state these are low-res teaching examples) · loss curves = chart.

## Distractor veins (medium)
KL-term sign/position errors · confusing the noise-adding vs noise-removing step · scheduler-model mismatch.

## Assessment points
`data_eval_judgment`: diagnosing mode collapse (sample diversity), traps of generative metrics (is lower FID always better?). `ai_code_verification`: latent-dim / loss-combination errors in GPT training code.

## Production Lens
None.

## Graph links
KL/probability distributions → math (probability, information theory). Encoder-decoder structure → ④.

## Rejection causes
Scratch beyond the two owned principle cells · unreproducible generated samples · chapter sprawl (thinness principle — escalate to planning if violated).

## Timing
Post-v1 branch. Diagnostic-tag coverage constraint applies.
