# Notice

SwingState
Copyright 2026 William Watson, Nicole Cho, Chip Huyen, Brian Jabarian and Niloofar Mireshghallah

The authors' own work in this repository is licensed under the Creative Commons Attribution 4.0 International License (CC BY 4.0); see [`LICENSE`](LICENSE). It includes the figures, the documentation, the table structure, the derived fields (scores, cohorts, IDs) and the code.

## Third-party content

The following content belongs to its sources. The CC BY 4.0 license does not cover it, and it is included for research use only. Anyone who reuses it is responsible for following the source's terms.

| Content | Where it appears | Source |
|---|---|---|
| Web page excerpts and page titles returned by search | `data/searches.parquet` (`results`) | The publishers of each page, retrieved through [Exa](https://exa.ai) |
| Market prices, contract text and resolutions | `data/polymarket.parquet`; `data/elections.csv` (`contract_question`, `contract_rules`, `dem_won`, `outcome`, `resolved_at`) | [Polymarket](https://polymarket.com) |
| Race ratings | `data/elections.csv` (`cook_rating`) | [The Cook Political Report](https://www.cookpolitical.com) |

## Model outputs

Text and numbers produced by the language models (forecasts, `rationale`, `decision_text`, `query`, `objective`, in `data/episodes.parquet`, `data/searches.parquet` and `data/counterfactuals.parquet`) are subject to the terms of each model's provider: Anthropic (Claude), OpenAI (GPT) and Google (Gemini).

## No endorsement

Polymarket, Exa, The Cook Political Report and the model providers did not review this release and do not endorse it. Nothing in this repository is financial, investment or betting advice.

## Takedown

If you hold rights to content in this release and want it removed, open an issue in this repository.
