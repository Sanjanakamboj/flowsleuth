# External CFD review protocol

This directory documents the independent-review process without claiming that a review has occurred.

Generate a neutralized packet and a separate participant-only mapping:

```bash
python scripts/build_review_packet.py \
  --output /private/tmp/flowsleuth-review-packet \
  --participant-key /private/tmp/flowsleuth-participant-key.json
```

Send only `/private/tmp/flowsleuth-review-packet` to a qualified CFD reviewer. Do not send the participant key or the repository. Ask the reviewer to return the completed CSV and signed declaration before showing them FlowSleuth's outputs.

After receiving the locked response, preserve it here under a reviewer pseudonym and record any disagreements rather than silently changing labels. Until that happens, the project must continue to state that independent CFD validation is pending.
