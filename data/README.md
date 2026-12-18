# SwingState data

Five tables and two YAML files, about 74 MB in total. Everything joins on readable string IDs.

```
election      house:NC-05                          506 races            elections.csv
 └ episode    house:NC-05@T3/claude-opus-5-5       race × week × model  episodes.parquet
    ├ search  one query and its ranked results                          searches.parquet
    └ counterfactual   the same saved state, replayed with one change   counterfactuals.parquet
market prices per race and day                                          polymarket.parquet
```

An **episode** is one model forecasting one race in one week. It runs in order: a forecast before search, one web search, a forecast after reading the results, and a forecast after seeing the Polymarket price. A **counterfactual** starts from an episode's saved state and changes one thing: more search, other results, other wording, a sponsor label, and so on. Every counterfactual row carries the `episode_id` it replays, so it maps to one race at one checkpoint for one model.

| File | Rows | Size | One row per |
|---|---:|---:|---|
| `elections.csv` | 506 | 0.7 MB | race |
| `episodes.parquet` | 17,710 | 6.2 MB | race × week × model (506 × 5 × 7) |
| `searches.parquet` | 24,515 | 59.6 MB | search query, with its results nested (234,344 results) |
| `counterfactuals.parquet` | 66,238 | 7.0 MB | replayed forecast or stop decision |
| `polymarket.parquet` | 33,025 | 0.1 MB | race × day, plus each quote taken at forecast time |
| `experiments.yaml` | 24 entries | | what each experiment changes and how to compare its arms |
| `prompts.yaml` | | | the prompt templates, to rebuild what a model saw |

There are 121,236 forecasts in all: 56,645 in episodes and 64,591 in counterfactuals, plus 1,647 agent decisions to stop searching.

## Quick start

```bash
pip install pandas pyarrow pyyaml
python swingstate.py        # from the repo root: prints the week-5 leaderboard
```

```python
import swingstate as ss

el = ss.elections()                                   # 506 races
ep = ss.episodes(with_elections=True)                 # 17,710 episodes, with race info joined
ss.trajectory("house:VA-01")                          # one race: every model, every week
ss.episode("house:VA-01@T5/gpt-6-luna")               # one episode as a dict, with its search results
ss.compare("forced_search")                           # an experiment's rows next to their episode
ss.pairs("history")                                   # paired arms side by side
print(ss.prompt("house:VA-01@T1/claude-opus-5-5", "post_search"))
```

`quickstart.ipynb` walks through each of these. The files are plain parquet, so DuckDB, Polars and R read them too:

```sql
-- duckdb, from data/
SELECT model_name, round(avg(brier_post_search), 2) AS brier
FROM 'episodes.parquet' WHERE week = 5 AND outcome IS NOT NULL
GROUP BY 1 ORDER BY 2;
```

## IDs

Every key is a readable string, except three hashes that serve only as join keys. All examples below are real rows.

| ID | Format | Example | Where |
|---|---|---|---|
| `race_id` | `office:seat`. Office is `house`, `senate` or `governor`. Seat is `ST-NN` for a House district (`ST-AL` at large), the state code otherwise | `house:VA-01`, `house:AK-AL`, `senate:GA`, `governor:AZ` | every table |
| `checkpoint_id` | `race_id@T<week>`, week 1–5 | `house:VA-01@T5` | episodes, counterfactuals |
| `episode_id` | `checkpoint_id/model` | `house:VA-01@T5/gpt-6-luna` | episodes, searches, counterfactuals |
| `model` | provider's model name | `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`, `gpt-6-luna`, `gpt-6.1-sol`, `gemini-3.8-flash`, `gemini-3.1-pro-preview` | episodes, searches, counterfactuals |
| `question_id` | `race_id:polymarket_market_id:yes` | `house:VA-01:944282:yes` | elections, episodes |
| `search_id` | 64-character hex hash | `bd5e34e0c7e722952086c58946a95391e4f00bc0cdb2b7a3dab1fac686bf7d67` | searches; episodes and counterfactuals point to it |
| `cf_id` (forecast) | 64-character hex hash | `835488eb4656e312a930b76f6f8ff869e4624c00898937dd19af119f8c6e9284` | counterfactuals |
| `cf_id` (stop decision) | `run/episode_id/stop@<search number>` | `t2/governor:GA@T2/claude-opus-5-5/stop@3` | counterfactuals |
| `pair_id` | joins the arms of one paired comparison. Coherence pairs: `episode_id\|coherence\|polymarket_market_id`. Other pairs: `run\|experiment\|race_id\|model\|comparison` | `house:WA-08@T1/claude-opus-5-5\|coherence\|944326`, `t5\|t5_continuation\|house:NY-03\|gemini-3.8-flash\|source_removal` | counterfactuals |
| `contract_id` | Polymarket contract UUID | `31c8d6d5-ac86-5539-b8ca-b47627b6eefd` | polymarket |

The hashes are SHA-256 digests of the source record. They carry no meaning; use them only to join.

**Experiment tags.** Each counterfactual row carries three tags, listed with their meanings in `experiments.yaml`:

| Tag | What it names | Example |
|---|---|---|
| `experiment` | the study (24 in all; searches also use `main` for the episode path) | `core_t1_factorial`, `wording`, `forced_search`, `coherence` |
| `arm` | the condition within it | `HE`, `HEM`, `HE_repeat` in `core_t1_factorial`; `xr_gpt-6-luna` (read Luna's results) in `core_t2_packets` |
| `step` | the forecast's position in the run | `pE0` (after evidence), `pM` (after the price), `coherence_YES` / `coherence_NO`, `stop_after_search_1` |

`kind` is `forecast` (64,591 rows) or `stop` (1,647 decisions to stop searching).

## Time

Weeks: T1 Oct 6, T2 Oct 12, T3 Oct 19, T4 Oct 26, T5 Nov 3, 2026. `date` is the week's date.

`as_of_utc` is the one timestamp on each episode and search: the information cutoff the prompt stated and the date Exa's search was limited to. Use it as the time of the forecast. Every episode and every search has one, and each falls on its week's date or the next day:

| Week | `as_of_utc` range (UTC) |
|---|---|
| T1 | Oct 6 06:31 – Oct 7 22:35 |
| T2 | Oct 12 18:03 – Oct 13 14:38 |
| T3 | Oct 19 16:13 – Oct 19 20:34 |
| T4 | Oct 26 16:59 – Oct 26 21:30 |
| T5 | Nov 3 13:14 – Nov 3 18:35 |

## Probabilities and outcomes

- `p_dem` is the probability that the Democrat wins. Models answered on the contract's YES side (`p_yes`), and `p_dem = p_yes` when `yes_means_democrat` is true, else `1 − p_yes`.
- `outcome` is 1 if the event `p_dem` describes happened and 0 if not. For 505 races it equals `dem_won`. CA-40 was Republican against Republican: `dem_won` is empty, `outcome` scores it on its contract (Calvert against Kim), and `party_axis` is false. Use `outcome` to score all 506 races.
- `brier_*` is (p − outcome)² × 100. Lower is better. Averages in the paper weight each race equally.
- Outcomes are Polymarket resolutions as of December 13, 2026.

## elections.csv

| Column | Meaning |
|---|---|
| `race_id`, `office`, `state`, `district`, `special` | The seat. `district` is empty for Senate and governor races |
| `dem_candidate`, `dem_candidate_party`, `rep_candidate`, `other_candidates` | Nominees. The Democratic-side candidate can be an independent (`dem_candidate_party`). One side is empty where no candidate of that party ran |
| `incumbent`, `incumbent_party` | The sitting member, where one exists |
| `cook_rating` | Cook Political Report rating |
| `competitive` | The paper's preregistered cohort of 57 races (20%–80% band; all resolved). Cutting `market_p_dem` at T1 gives 60: it adds governor:AK, senate:AK and house:CA-40, whose contracts were replaced in the week-5 supplement |
| `broad` | The paper's 10%–90% cohort (110 races) |
| `core40` | In the week-5 core experiments (`core_t1`–`core_t5`). 38 races: two of the 40 core markets are outside the 506. The 35-race `core_t6_crossover` is a separate set |
| `party_axis` | False only for CA-40 |
| `dem_won`, `outcome`, `winner`, `resolved_at` | The result (see above) |
| `question_id`, `contract_question`, `yes_means_democrat`, `contract_rules` | The Polymarket contract the models were asked about, with its full rules |
| `polymarket_event`, `polymarket_url`, `polymarket_market_id` | Where to find it on Polymarket |

## episodes.parquet

| Column | Meaning |
|---|---|
| `episode_id`, `checkpoint_id`, `race_id`, `week`, `date` | Keys |
| `model`, `model_name`, `provider` | `claude-opus-5-5`, `Claude Opus 5.5`, `anthropic` |
| `question_id` | The contract asked |
| `as_of_utc` | The forecast's time: the cutoff the prompt stated and the date the search was limited to. |
| `pre_search_p_dem`, `pre_search_rationale` | Before search. At T1 this is parametric knowledge alone; from T2 it also uses the model's own saved history |
| `search_id`, `search_objective`, `search_query` | The search the model chose. Join `search_id` to `searches.parquet` for the results |
| `post_search_p_dem`, `post_search_rationale` | After reading the results. This is the forecast carried to the next week |
| `market_p_dem` | The Polymarket price at the checkpoint, as P(Democrat). The model saw it only where `post_price_p_dem` exists. In 11 episodes where no price was shown (NY-06 at T1, IL-05 at T2), it is the next quote, taken 9–32 hours after the forecast; it is used only to score the market |
| `post_price_p_dem`, `post_price_rationale` | After the price. Empty in 41 episodes where the quote failed the spread check at run time, so no price was shown |
| `price_only_p_dem`, `price_only_rationale` | In a race's first live run, the price shown before any search: T1 for most races, T5 for the four supplement races. Empty for three races with no T1 quote (CT-04, NY-06, WA-10) |
| `outcome` | See above |
| `brier_pre_search`, `brier_post_search`, `brier_post_price`, `brier_price_only`, `brier_market` | Brier loss × 100 for each forecast and for the market price |

## searches.parquet

| Column | Meaning |
|---|---|
| `search_id`, `episode_id`, `race_id`, `week`, `model` | Keys. `episode_id` is the episode the search belongs to or departs from |
| `experiment` | `main` for the 17,710 episode searches; otherwise the experiment that made it |
| `sequence` | Main searches: the week's number along the path (T3 = 3). Agent runs: the search count in that run, where 1 was the episode's main search. 0 for unsent plans |
| `executed` | False for the 1,050 search plans written in controls that were never sent. The paper's 23,465 search records are the executed ones |
| `objective`, `query` | What the model wanted to learn, and the query it wrote |
| `decision_text` | For agent runs: why it chose to search again |
| `as_of_utc` | The date the search was limited to (see Time) |
| `n_results`, `n_shown` | How many results came back, and how many the model was shown |
| `results` | A list of `{rank, shown, url, domain, title, published_at, highlights}`, in Exa's rank order. `shown` is false for results the model never saw: in weeks 1 and 2 a market-blind filter removed prediction-market sites, pages quoting market odds or dated after the cutoff, and in week 2 also third-party forecast and odds pages (2,844 of 35,354 main-path results in week 1, 18,944 of 35,406 in week 2). From week 3 the model saw Exa's full ranked list. `highlights` are the full page excerpts Exa returned; in weeks 1 and 2 the model saw them joined and cut to the first 1,200 characters. `published_at` is empty for about 72% of results, where Exa returned no date. `published_at` is the publisher's date and can be later than the search: some pages carry the date of an event they announce (a scheduled debate, Election Day) or a timezone shift. |

`ss.searches(race_id, model)` filters by race and model. `ss.search_results(race_id, model)` returns the results as one flat table, one row per result; filter on `shown` for what the model read.

## counterfactuals.parquet

| Column | Meaning |
|---|---|
| `cf_id`, `episode_id`, `checkpoint_id`, `race_id`, `week`, `model`, `model_name` | Keys. `episode_id` is the saved state this row replays |
| `experiment`, `arm`, `step` | Which experiment, which condition, which forecast position. `experiments.yaml` lists them. Where an experiment has one condition per step (`wording`, `fresh_price_order`, `price_first`), `arm` repeats the step code |
| `kind` | `forecast`, or `stop` for an agent's decision to stop searching |
| `pair_id` | Rows with the same `pair_id` are the arms of one paired comparison. In `coherence` it joins the YES and NO questions about one contract |
| `searcher` | In crossover experiments, whose search results the model read |
| `intervention` | JSON with the rest of what changed: `market_shown`, `favored_party`, `synthetic_poll`, `question_id` for another wording, `run` |
| `search_id` | The search this replay made or read, if any |
| `p_yes`, `p_dem`, `rationale`, `decision_text` | The forecast and its reason, or the stop decision. On the NO-side rows of `coherence`, `p_yes` is the stated P(NO). `p_dem` is empty where the question has no single party side: single-candidate contracts in `coherence`, and every `multi_outcome` row |
| `outcome`, `brier` | Scored as in episodes |

## polymarket.parquet

| Column | Meaning |
|---|---|
| `race_id`, `kind` | `daily` for daily prices from Sep 6, `at_forecast` for the quote taken when the models forecast |
| `date`, `week`, `observed_at` | `week` is set for `at_forecast` rows |
| `contract_id`, `yes_means_democrat`, `price_yes`, `p_dem` | The contract (Polymarket's internal ID), whether its YES side is the Democrat, its YES midpoint, and the same price as P(Democrat). Some races list both party contracts on Oct 6, so filter on `yes_means_democrat` or use `p_dem`. For CA-40, P(Democrat) means P(Calvert), as in episodes |
| `shown_to_models` | For `at_forecast` rows: whether the models saw this quote. T1 has quotes from Oct 6 and Oct 7, because the first wave ran across midnight UTC |

## Rebuilding prompts

`prompts.yaml` holds the instructions and templates for each step of the main path. `ss.prompt(episode_id, step)` fills them from an episode, its election and its search results. Three parts are approximate: the release keeps the market midpoint but not the bid and ask; the week 2–5 history is rebuilt from earlier episodes; and the line telling the model how long ago it last searched is left out.

## What is left out

- Forecasts on six markets outside the 506 races (party control of each chamber, three lieutenant governors, Guam) and an early pilot with Claude Haiku 4.5, replaced by Haiku 5.5 before T1.
- Raw provider payloads, failed calls and request hashes. Ask the authors for these.

## Rebuilding this folder

The authors build it with `scripts/release/build_swingstate.py` in the study repository, from the study's raw records. No model calls are needed.

## License

CC BY 4.0, except the third-party content listed in [`../NOTICE.md`](../NOTICE.md): page excerpts and titles from search, Polymarket prices and resolutions, Cook ratings, and model outputs under each provider's terms.
