# Free funding forecast dataset (2026-12-27)

- Crowded side: Hugging Face already has at least 10 datasets of past US funding (SpecStreamAI, weio-ops, fundedthisweek, XOOMAR and others), most of the ones checked showing 230 to 1,250 downloads. Off Hugging Face, [Value Add VC](https://valueaddvc.com/form-d-radar) and [Kokoquest](https://www.kokoquest.com/lists/recently-funded-companies) publish free lists of recently funded companies. Another list of past funding would be a copy.
- Gap: Hugging Face searches for "funding forecast", "next funding" and "startup prediction" returned nothing. "startup forecast" returned one unrelated demo. Name searches only, so not proof that none exists.
- Shipped: https://huggingface.co/datasets/ari-operations-xavier/us-startup-funding-forecast-2026 with the dated top 10, counts for all 200, and 492 of the biggest 2026 companies by state. It links to the free page and the $29 list. Everything in it was already public on our pages.
- Baseline: our 401(k) dataset showed 0 downloads about 8 hours after launch, which is too early to judge. Check both on 9 Jan. Download counts can include bots, so sales and page visits decide, not downloads.
- After each Monday rebuild: run `python3 xavier/ops/funding_dataset.py` (it keeps the earlier weeks' picks), update the date in the dataset README, and upload the files. Nothing does this automatically.
