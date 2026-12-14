<div align="center">

<h1>SwingState</h1>
<h3>Benchmarking How AI Forecasters Search, Revise and Commit to Decisions</h3>

[![arXiv](https://img.shields.io/badge/arXiv-2612.17741-b31b1b.svg)](https://arxiv.org/abs/2612.17741)
[![Paper](https://img.shields.io/badge/Paper-PDF-red.svg)](https://arxiv.org/pdf/2612.17741)
[![Explorer](https://img.shields.io/badge/Explorer-live-000000.svg)](https://www.swingstatebench.com/)
[![Data: CC BY 4.0](https://img.shields.io/badge/Data-CC%20BY%204.0-lightgrey.svg)](LICENSE)
[![Format: Parquet](https://img.shields.io/badge/Format-Parquet%20%2B%20DuckDB-4c8bf5.svg)](data/)
<!-- Add with the Hugging Face release:
[![Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20Dataset-SwingState-ffcc4d.svg)](https://huggingface.co/datasets/HF_ACCOUNT/SwingState)
-->

William Watson, Nicole Cho, Chip Huyen, Brian Jabarian, Niloofar Mireshghallah

</div>

<p align="center">
  <a href="assets/swingstate.mp4"><img src="assets/swingstate.gif" width="900" alt="Animation: seven models forecast every House, Senate and governor race from October 6 to Election Day, November 3, 2026. Seats and state tiles shift color as each model updates, pills mark single-model moves in points toward a party, and bars show each model's expected balance of power next to Polymarket, ending on the election result."></a>
  <br><sub>Seven models forecast all 506 races from October 6 to Election Day. <a href="assets/swingstate.mp4">MP4</a></sub>
</p>

<p align="center">
  <img src="assets/overview.png" width="560" alt="Overview of the SwingState forecasting episode: pre-search forecast, search, post-search forecast, price shown, carried to the next week">
</p>

**SwingState** is a prospective, longitudinal record of AI forecasting. Seven language models forecast **506 House, Senate and governor races** in the 2026 U.S. midterm elections at five weekly checkpoints, from October 6 to November 3, 2026. Every research objective, query, search result, forecast and written rationale was saved before the election, together with the Polymarket price at the moment of each forecast. Saved agent states let us replay any step under controlled conditions: more search, other evidence, other wording, other sources, a market price shown or hidden. The benchmark scores the final number, and it also scores how the agent got there.

<table align="center">
<tr>
<td align="center"><b>506</b><br>races</td>
<td align="center"><b>7</b><br>models, 3 providers</td>
<td align="center"><b>5</b><br>weekly waves</td>
<td align="center"><b>121,236</b><br>forecasts</td>
<td align="center"><b>23,465</b><br>search records</td>
</tr>
</table>

- 🗳️ **Prospective.** Forecasts were made before Election Day and scored against real outcomes. Nothing is backtested, so no outcome can leak from training data.
- 🔎 **Process-level.** Each forecast is a trajectory: pre-search forecast, research objective, queries, results kept, post-search forecast, and post-price forecast.
- 🔁 **Counterfactual.** Saved states are replayed under controlled changes, including forced extra search, shared evidence, source removal, contract wording, sponsor labels, YES/NO framing and price order.
- 📈 **Market baseline.** Polymarket quotes are recorded at forecast time for every race.

## Updates

- **2026-12-13:** LA-05 and LA-06 resolved (both Republican). Outcomes use Polymarket resolutions as of December 13, 2026: all 506 races are resolved.
- **2026-12-04:** MN-01 resolved (Democrat). Outcomes use Polymarket resolutions as of December 4, 2026: 504 of 506 races are resolved. LA-05 (resolution disputed) and LA-06 are still open.
- **2026-12-02:** Initial release. Outcomes use Polymarket resolutions as of December 1, 2026: 503 of 506 races are resolved. LA-05 (resolution disputed), LA-06 and MN-01 are still open.

## Findings

Models pick most winners correctly but trail Polymarket in Brier loss, partly because of an offset toward Republicans in competitive races. Looking at the process reveals three themes.

| Stage | Question | Finding |
|---|---|---|
| **Search** | Did the agent find the information it sought? | The first search lowers Brier loss by **2.62** points. About **80%** of queries omit information named in the agent's own research objective. |
| **Revise** | How did the evidence change its forecast? | Updates depend on the evidence and on how it is presented. Shared evidence cuts cross-model disagreement by about **a third**, yet differences persist beyond run-to-run noise. Source attribution and contract wording shift probabilities. |
| **Commit** | When did the agent settle on its forecast? | Agents stop while their forecasts could still improve. In replays where an agent stopped searching, one more search lowers Brier loss by **0.91** points. New evidence explains about two-thirds of that gain. |

Across all three stages, rationales name relevant evidence and say little about the size of each revision.

## Results

Week 5 (November 3), after search, scored on resolved races. Brier loss ×100 (lower is better).

| System | Accuracy, all races | Brier, all races | Accuracy, competitive | Brier, competitive |
|---|:---:|:---:|:---:|:---:|
| **Polymarket** | **94.9** | **3.51** | **75.4** | **15.52** |
| Claude Opus 5.5 | 94.7 | 4.37 | 75.4 | 20.15 |
| GPT-6.1 Sol | 93.9 | 4.42 | 68.4 | 20.29 |
| Claude Sonnet 5.5 | 93.7 | 4.44 | 66.7 | 20.61 |
| GPT-6 Luna | 93.7 | 4.51 | 64.9 | 19.88 |
| Gemini 3.1 Pro | 93.3 | 4.63 | 63.2 | 22.19 |
| Claude Haiku 5.5 | 93.1 | 4.81 | 61.4 | 22.58 |
| Gemini 3.8 Flash | 93.3 | 5.03 | 63.2 | 23.26 |

All races: 506 resolved races. Competitive: the 57 preregistered races whose market price sat between 20% and 80%. Accuracy is the share of races where the predicted winner won; a forecast of exactly 50% counts as wrong. Rows are sorted by Brier loss on all races.

<p align="center">
  <img src="assets/fig_scorecard_one.png" width="85%" alt="Scorecard: Brier loss by model and week against Polymarket">
</p>

<details>
<summary><b>More figures</b></summary>

**Anatomy of a forecast.** Five weekly forecasts for VA-01 from all seven models: before search, after search, and after the price.
<p align="center"><img src="assets/fig_forecast_va01.png" width="85%" alt="VA-01 forecasts across five weeks"></p>

**Search.** Left: for each evidence category, the share of each model's week 2–5 searches whose research objective asks for it and whose query includes it. Right: how often each model searches again, by its forecast after the first search.
<p align="center">
  <img src="assets/fig_search_requests.png" width="48%" alt="Research objectives against search queries, by model">
  <img src="assets/fig_search_continue_pct.png" width="48%" alt="Share of episodes where the agent searches again, by its forecast after the first search">
</p>

**Revise.** What each input does to a forecast. Left: Brier loss for every combination of saved history, search evidence and market price, averaged over 38 Election Day races and seven models. Right: the same steps for one replayed state (NC-11, Claude Opus 5.5).
<p align="center"><img src="assets/fig_info_lattice.png" width="95%" alt="Brier loss for each combination of history, evidence and price, with an NC-11 example"></p>

**Revision effects.** How each controlled change moves Brier loss, overall and by winning party.
<p align="center"><img src="assets/fig_effects.png" width="85%" alt="Effects of controlled changes on Brier loss"></p>

**Drift.** Forecasts on the 110 broad-cohort races, by model: parametric knowledge on Oct 6 (top), after search on Nov 3 (middle), and after the price on Nov 3 (bottom). Bars above the line are races the Democrat won, bars below are races the Republican won, and shaded halves are wrong calls.
<p align="center"><img src="assets/fig_drift_bymodel.png" width="95%" alt="Forecast distributions by model on the broad cohort, Oct 6 before search versus Nov 3 after search and after price"></p>

**Reading another model's search.** Each model forecasts from every other model's search results. The diagonal shows the Brier loss with its own results; the other cells show the change when it reads another model's results instead (blue helps, red hurts) on the 72 hardest Election Day races. The star marks the best team: Luna searches, Opus reads.
<p align="center"><img src="assets/fig_crossover_div.png" width="60%" alt="Brier change when each model reads another model's search packet"></p>

</details>

## Interactive explorer

Browse every race, model and week at **[swingstatebench.com](https://www.swingstatebench.com/)**. Pick a race to see each model's forecast path, its searches and its rationale next to the market price. The site is built from this repository's data; its source is in the [SwingState-site](https://github.com/nextBillyonair/SwingState-site) repository.

## What's in the release

```
SwingState/
├── data/
│   ├── elections.csv            # 506 races: candidates, rating, cohorts, result, Polymarket contract
│   ├── episodes.parquet         # 17,710 race × week × model trajectories
│   ├── searches.parquet         # 23,465 executed searches (234,344 ranked results with excerpts) + 1,050 unsent search plans
│   ├── counterfactuals.parquet  # 66,238 replays of saved episodes under one controlled change
│   ├── polymarket.parquet       # Polymarket daily prices and the quotes taken at forecast time
│   ├── experiments.yaml         # what each of the 24 experiments changes and how to compare arms
│   ├── prompts.yaml             # prompt templates for each step
│   └── README.md                # every column, ID and convention
├── swingstate.py                # loader and joins (pandas)
├── quickstart.ipynb             # a worked tour, pre-run
├── SwingState.pdf               # the paper
├── assets/                      # figures used in this README
├── NOTICE.md                    # third-party content and terms
├── CITATION.cff
└── LICENSE                      # CC BY 4.0
```

The data form a hierarchy. An **election** is one race. An **episode** is one model forecasting that race in one week: a forecast before search, one web search, a forecast after reading the results, and a forecast after seeing the market price. A **counterfactual** replays a saved episode with one thing changed, and keeps its `episode_id`, so every replay maps to one race, one week and one model.

```
house:NC-05                            election
house:NC-05@T3                         checkpoint (race × week)
house:NC-05@T3/claude-opus-5-5         episode    (race × week × model)
  └ search_id → searches               the query and the results it read
  └ counterfactuals with this episode_id
```

IDs and tags, with real examples (the full list is in [`data/README.md`](data/README.md#ids)):

| ID or tag | Format | Example |
|---|---|---|
| `race_id` | `office:seat` | `house:VA-01`, `senate:GA`, `governor:AZ` |
| `checkpoint_id` | `race_id@T<week>` | `house:VA-01@T5` |
| `episode_id` | `checkpoint_id/model` | `house:VA-01@T5/gpt-6-luna` |
| `question_id` | `race_id:polymarket_market_id:yes` | `house:VA-01:944282:yes` |
| `search_id`, `cf_id` | SHA-256 hex, a join key | `bd5e34e0c7e722952086c58946a95391e4f00bc0cdb2b7a3dab1fac686bf7d67` |
| `experiment` / `arm` / `step` | what a counterfactual changes, under which condition, at which forecast | `wording` / `paired_exact_contract_wording_opposite` / `pK` |

Each episode and search has one timestamp, `as_of_utc`: the information cutoff the model was given and the date its search was limited to.

The release holds 121,236 forecasts: 56,645 on the main path and 64,591 in experiments. [`data/README.md`](data/README.md) documents every column.

In addition to this repository, we will release SwingState on Hugging Face, Harbor and Prime Intellect: the full model-call traces (each exact prompt in tagged parts, with the raw reply) and the forecasting tasks for agent evaluation.

<!-- Add with the data release:
## Other places to get it

| Where | What it adds |
|---|---|
| [Hugging Face](https://huggingface.co/datasets/HF_ACCOUNT/SwingState) | The same tables, loadable with `datasets.load_dataset("HF_ACCOUNT/SwingState", "episodes")`, plus two larger tables kept out of this repository: `calls` (74,355 main-path model calls with the exact prompt sent, tagged prompt parts and the raw reply) and `replays` (66,238 counterfactual calls, each linked to the call it changes). |
| [Harbor](https://hub.harborframework.com/HARBOR_ORG) | The study as agent tasks, graded by Brier score. `HARBOR_ORG/swingstate-read`: forecast each race on Election Day from the saved week-5 search results. `HARBOR_ORG/swingstate-season`: forecast weekly from T1 to T5, with the results each week added to the workspace. Each comes as a 20-race pilot (`-pilot`), the 57 competitive races (no suffix) and all 503 scored races (`-all`). |
| [Prime Intellect](https://app.primeintellect.ai/dashboard/environments/PRIME_TEAM/swingstate-read) | `swingstate-read` as a verifiers environment for evaluation and RL, built on the Harbor read tasks. |

The Harbor and Prime tasks show page excerpts after a cleaning pass: market pages, made-up live vote counts and one fabricated result article are removed. The `searches` table here keeps every result exactly as the models saw it.
-->

## Quick start

```bash
pip install pandas pyarrow pyyaml
python swingstate.py              # prints the week-5 leaderboard
```

```python
import swingstate as ss

el = ss.elections()                                   # 506 races
ep = ss.episodes(with_elections=True)                 # 17,710 episodes, race info joined
ss.trajectory("house:VA-01")                          # one race, every model and week
ss.episode("house:VA-01@T5/gpt-6-luna")               # one episode, with its search results
ss.search_results("house:VA-01", "gpt-6-luna")        # every result one model read for a race
ss.compare("forced_search")                           # an experiment next to the episodes it replays
ss.pairs("history")                                   # paired arms side by side
print(ss.prompt("house:VA-01@T1/claude-opus-5-5", "post_search"))
```

The files are plain parquet and CSV, so DuckDB, Polars and R read them directly:

```sql
-- duckdb, from data/
SELECT model_name, round(avg(brier_post_search), 2) AS brier
FROM 'episodes.parquet' WHERE week = 5 AND outcome IS NOT NULL
GROUP BY 1 ORDER BY 2;
```

## Conventions

- `p_dem` is the probability that the Democrat wins. Models answered on the contract's YES side (`p_yes`).
- `outcome` is 1 if the event `p_dem` describes happened. For 505 races it equals `dem_won`. CA-40 (Republican against Republican) is scored on its contract, which gives 506 scored races.
- Brier loss is reported ×100. Averages weight each race equally.
- "Competitive" is the preregistered cohort with a market price between 20% and 80%.
- Outcomes are Polymarket resolutions as of December 13, 2026.

## Acknowledgements

We thank [Polymarket](https://polymarket.com) for market prices and resolutions, [Exa](https://exa.ai) for supporting this work with search credits, the OpenAI Grove program for providing API credits to Chip Huyen, and Shubhaankar Gupta for help preparing the website. Polymarket also gave an unrestricted research gift to Brian Jabarian. All authors had full editorial control over the decision to publish, and this paper represents only their personal views.

## Citation

```bibtex
@misc{watson2026swingstatebenchmarkingaiforecasters,
      title={SwingState: Benchmarking How AI Forecasters Search, Revise and Commit to Decisions},
      author={William Watson and Nicole Cho and Chip Huyen and Brian Jabarian and Niloofar Mireshghallah},
      year={2026},
      eprint={2612.17741},
      archivePrefix={arXiv},
      primaryClass={cs.AI},
      url={https://arxiv.org/abs/2612.17741},
}
```

## License

The data, paper and figures are released under [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE). You may share and adapt them for any purpose, including commercial use, as long as you give credit by citing the paper.

Some content in the release belongs to third parties and keeps its own terms: page excerpts and titles returned by search, Polymarket prices and resolutions, Cook Political Report ratings, and model outputs, which are subject to each provider's terms. [`NOTICE.md`](NOTICE.md) lists them.
