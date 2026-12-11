"""Load and join the SwingState data.

    import swingstate as ss

    el = ss.elections()                      # 506 races, one row each
    ep = ss.episodes()                       # 17,710 race x week x model trajectories
    ss.trajectory("house:VA-01")             # one race, every model and week
    ss.results(ep.search_id[0])              # the search results one episode read
    ss.compare("history")                    # an experiment's rows next to their episode
    print(ss.prompt("house:VA-01@T1/claude-opus-5-5", "post_search"))

Needs pandas and pyarrow (and pyyaml for prompts and experiment notes). Every function
returns a pandas DataFrame unless it says otherwise.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent / "data"
STEPS = ("pre_search", "price_only", "post_search", "post_price")


# ---------------------------------------------------------------- tables
@lru_cache(maxsize=None)
def elections() -> pd.DataFrame:
    """One row per race: candidates, rating, cohorts, outcome, Polymarket contract."""
    return pd.read_csv(DATA / "elections.csv", dtype={"district": str, "polymarket_market_id": str})


def episodes(with_elections: bool = False) -> pd.DataFrame:
    """One row per race x week x model: forecasts before search, after search and after the price."""
    ep = _episodes()
    if with_elections:
        cols = ["race_id", "office", "state", "cook_rating", "competitive", "broad", "core40", "winner"]
        ep = ep.merge(elections()[cols], on="race_id", how="left")
    return ep


@lru_cache(maxsize=None)
def _episodes() -> pd.DataFrame:
    return pd.read_parquet(DATA / "episodes.parquet")


@lru_cache(maxsize=None)
def counterfactuals() -> pd.DataFrame:
    """Every replay of a saved episode under a controlled change, in one long table."""
    return pd.read_parquet(DATA / "counterfactuals.parquet")


@lru_cache(maxsize=None)
def polymarket() -> pd.DataFrame:
    """Polymarket prices: kind = 'daily' closes, or 'at_forecast' quotes taken when models forecast."""
    return pd.read_parquet(DATA / "polymarket.parquet")


def searches(race_id: str | None = None, model: str | None = None, with_results: bool = False) -> pd.DataFrame:
    """One row per search query, optionally for one race and/or model.

    Set with_results=True to load the nested results (about 60 MB for everything).
    """
    cols = None if with_results else [
        "search_id", "episode_id", "race_id", "week", "model", "experiment", "sequence",
        "executed", "objective", "query", "decision_text", "as_of_utc", "n_results", "n_shown",
    ]
    filters = [(k, "==", v) for k, v in (("race_id", race_id), ("model", model)) if v]
    return pd.read_parquet(DATA / "searches.parquet", columns=cols, filters=filters or None)


def search_results(race_id: str | None = None, model: str | None = None, flat: bool = True) -> pd.DataFrame:
    """Every search result as its own row (search_id, rank, shown, url, domain, title, published_at, text).

    Filter on shown to keep only what the model read.
    """
    s = searches(race_id, model, with_results=True)
    s = s[["search_id", "episode_id", "race_id", "week", "model", "experiment", "query", "results"]]
    s = s.explode("results").dropna(subset=["results"])
    r = pd.json_normalize(s.pop("results").tolist())
    out = pd.concat([s.reset_index(drop=True), r], axis=1)
    if flat:
        out["text"] = out.pop("highlights").map(lambda h: "\n...\n".join(h) if len(h) else "")
    return out


# ---------------------------------------------------------------- one thing at a time
def trajectory(race_id: str, model: str | None = None) -> pd.DataFrame:
    """A race's forecasts by week and model, with the market price, in long form."""
    ep = _episodes()
    ep = ep[(ep.race_id == race_id) & ((ep.model == model) if model else True)]
    cols = ["episode_id", "week", "date", "model_name", "market_p_dem"] + [f"{s}_p_dem" for s in STEPS]
    return ep[cols].sort_values(["model_name", "week"]).reset_index(drop=True)


def results(search_id: str) -> list[dict]:
    """The ranked results of one search, as a list of dicts."""
    s = pd.read_parquet(DATA / "searches.parquet", filters=[("search_id", "==", search_id)])
    return [] if s.empty else list(s.results.iloc[0])


def episode(episode_id: str) -> dict:
    """One episode as a dict, with its election and its search results attached."""
    ep = _episodes().set_index("episode_id").loc[episode_id].to_dict()
    ep["episode_id"] = episode_id
    ep["election"] = elections().set_index("race_id").loc[ep["race_id"]].to_dict()
    ep["search_results"] = results(ep["search_id"]) if isinstance(ep.get("search_id"), str) else []
    return ep


# ---------------------------------------------------------------- experiments
def experiments() -> dict:
    """What each experiment changes and how to compare its arms (from experiments.yaml)."""
    import yaml

    return yaml.safe_load((DATA / "experiments.yaml").read_text())


def compare(experiment: str) -> pd.DataFrame:
    """An experiment's rows, each joined to the episode whose saved state it replays.

    Columns from the episode get the prefix ep_. Use ep_post_search_p_dem (or another ep_
    column) as the forecast the replay departs from, or compare arms with each other.
    """
    cf = counterfactuals()
    cf = cf[cf.experiment == experiment].copy()
    cf["intervention"] = cf.intervention.map(json.loads)
    ep = _episodes().drop(columns=["checkpoint_id", "race_id", "week", "model", "model_name"])
    ep = ep.add_prefix("ep_").rename(columns={"ep_episode_id": "episode_id"})
    return cf.merge(ep, on="episode_id", how="left")


def pairs(experiment: str, value: str = "p_dem") -> pd.DataFrame:
    """For experiments with pair_id: one row per pair, one column per arm."""
    cf = counterfactuals()
    cf = cf[(cf.experiment == experiment) & cf.pair_id.notna()]
    wide = cf.pivot_table(index=["pair_id", "episode_id"], columns="arm", values=value, aggfunc="first")
    return wide.reset_index()


# ---------------------------------------------------------------- prompts
def prompt(episode_id: str, step: str = "post_search") -> str:
    """Rebuild the prompt a model saw at one step of the main path, from prompts.yaml.

    Approximate in three places: the market quote shows only the midpoint (bid and ask are
    not in the release); the week 2-5 history is rebuilt from earlier episodes; and the line
    saying how long ago the last search ran is left out. The stated cutoff is as_of_utc,
    which for backfill episodes is the original wave time, as the model was told.
    """
    import yaml

    t = yaml.safe_load((DATA / "prompts.yaml").read_text())
    ep = episode(episode_id)
    el = ep["election"]
    pv = el["yes_means_democrat"]

    def p_yes(p_dem):
        return None if pd.isna(p_dem) else round(p_dem if pv else 1 - p_dem, 4)

    def belief(role):
        return json.dumps({"probability_yes": p_yes(ep[f"{role}_p_dem"]), "rationale": ep[f"{role}_rationale"]})

    def packet(rs, week):
        # only results shown to the model; weeks 1-2 showed the joined highlights cut to 1,200 characters
        out = []
        for r in rs:
            if not r["shown"]:
                continue
            h = list(r["highlights"])
            if week <= 2:
                h = ["\n".join(h)[:1200]] if h else []
            out.append({"title": r["title"], "url": r["url"], "published": r["published_at"], "highlights": h})
        return json.dumps(out, ensure_ascii=False)

    mid = p_yes(ep["market_p_dem"])
    f = dict(
        forecast_instruction=t["forecast_instruction"],
        search_instruction=t["search_instruction"],
        contract_question=el["contract_question"],
        contract_rules=el["contract_rules"],
        as_of_utc=ep["as_of_utc"],
        polymarket_event=el["polymarket_event"],
        search_results=packet(ep["search_results"], int(ep["week"])),
        market=json.dumps({"midpoint": mid}),
        market_line=t["market_line"].format(bid="?", ask="?", midpoint=mid, observed_at="?"),
        time_since_last_search="",
    )
    f["pre_search"] = belief("pre_search")
    f["post_search"] = belief("post_search")
    f["context"] = t["context"].format(**f)
    f["search_context"] = t["search_context"].format(**f)
    week = int(ep["week"])
    if week > 1:
        prev = _episodes()
        prev = prev[(prev.race_id == ep["race_id"]) & (prev.model == ep["model"]) & (prev.week < week)]
        hist = [
            {"wave": f"t{int(r.week)}", "belief": {"probability_yes": p_yes(r.post_search_p_dem),
                                                    "rationale": r.post_search_rationale},
             "query": r.search_query, "objective": r.search_objective,
             "evidence": json.loads(packet(results(r.search_id), int(r.week))) if isinstance(r.search_id, str) else []}
            for r in prev.sort_values("week").itertuples()
        ]
        f["history"] = json.dumps(hist, ensure_ascii=False)
        f["history_preamble"] = t["history_preamble"].format(**f)
    block = t["steps"]["week_1" if week == 1 else "weeks_2_to_5"]
    tmpl = next((s["prompt"] for s in block if s["step"] == step), None)
    if tmpl is None:
        raise ValueError(f"no {step!r} step at week {week}; steps: {[s['step'] for s in block]}")
    return tmpl.format(**f)


if __name__ == "__main__":
    el, ep, cf = elections(), episodes(), counterfactuals()
    print(f"{len(el)} elections, {len(ep):,} episodes, {len(cf):,} counterfactual rows")
    t5 = ep[ep.week == 5]
    print("Week 5 Brier x100 after search (resolved races):")
    print(t5.groupby("model_name").brier_post_search.mean().round(2).sort_values().to_string())
    print("Polymarket", round(t5.drop_duplicates("race_id").brier_market.mean(), 2))
