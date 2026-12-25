"""Build the 2020–2025 analysis tables from the single MIT-licensed source."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from download_data import ensure_data

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Dataset"
RAW = DATA / "raw"
FIX = {
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Kings XI Punjab": "Punjab Kings",
}


def _normalise_teams(frame: pd.DataFrame, columns: tuple[str, ...]) -> None:
    for column in columns:
        if column in frame.columns:
            frame[column] = frame[column].replace(FIX)


def _remove_super_overs(deliveries: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Drop rows after the first over-number reset within a match innings.

    In the upstream file, Super Over deliveries are appended after the regular
    innings and the over counter restarts at zero. The first reset marks the
    start of the Super Over sequence.
    """
    group_columns = ["ID", "Innings"]
    groupers = [deliveries[column] for column in group_columns]
    over_values = pd.to_numeric(deliveries["Overs"], errors="raise")
    ball_values = pd.to_numeric(deliveries["BallNumber"], errors="raise")
    previous_over = over_values.groupby(groupers, sort=False).shift()
    previous_ball = ball_values.groupby(groupers, sort=False).shift()
    reset = over_values.lt(previous_over) | (
        over_values.eq(previous_over) & ball_values.lt(previous_ball)
    )
    after_reset = reset.groupby(groupers, sort=False).cummax()
    removed = int(after_reset.sum())
    return deliveries.loc[~after_reset].copy(), removed


def main() -> None:
    ensure_data()

    match_info = pd.read_csv(RAW / "Match_Info.csv.gz", low_memory=False)
    match_info["match_date"] = pd.to_datetime(match_info["match_date"], errors="coerce")
    match_info = match_info[match_info["match_date"].dt.year.between(2020, 2025)].copy()

    if match_info["match_number"].duplicated().any():
        raise ValueError("The match source contains duplicate match numbers.")
    if match_info["match_date"].isna().any():
        raise ValueError("The match source contains unparseable match dates.")

    matches = match_info.rename(
        columns={
            "match_number": "match_id",
            "match_date": "date",
            "player_of_match": "player_of_match",
        }
    ).copy()
    matches["y"] = matches["date"].dt.year.astype(int)
    matches["season"] = matches["y"].astype(str)

    # The upstream source stores Super Over winners in `eliminator` for tied
    # matches, while the ordinary `winner` field is blank for those matches.
    result_is_tie = matches["result"].astype(str).str.strip().str.lower().eq("tie")
    has_eliminator = matches["eliminator"].notna() & matches["eliminator"].astype(str).str.strip().ne("")
    resolve_tie = result_is_tie & has_eliminator
    matches.loc[resolve_tie, "winner"] = matches.loc[resolve_tie, "eliminator"]

    _normalise_teams(
        matches,
        ("team1", "team2", "toss_winner", "winner", "eliminator"),
    )
    matches["date"] = matches["date"].dt.strftime("%Y-%m-%d")
    matches["result_type"] = matches["result"].astype(str).str.strip().str.lower()
    matches["result_margin"] = np.nan

    match_columns = [
        "match_id", "date", "season", "venue", "city", "team1", "team2",
        "toss_winner", "toss_decision", "winner", "result_type",
        "result_margin", "player_of_match", "y", "eliminator",
    ]
    matches = matches[match_columns].copy()

    deliveries = pd.read_csv(RAW / "Ball_By_Ball_Match_Data.csv.gz", low_memory=False)
    deliveries = deliveries[
        deliveries["ID"].isin(matches["match_id"]) & deliveries["Innings"].isin([1, 2])
    ].copy()
    deliveries, super_over_rows = _remove_super_overs(deliveries)

    match_lookup = matches[
        ["match_id", "team1", "team2", "season", "venue", "city", "y"]
    ]
    deliveries = deliveries.merge(
        match_lookup,
        left_on="ID",
        right_on="match_id",
        how="left",
        validate="many_to_one",
    )
    if deliveries["match_id"].isna().any():
        raise ValueError("Some ball-by-ball rows do not match a season record.")

    _normalise_teams(deliveries, ("BattingTeam", "team1", "team2"))
    deliveries["batting_team"] = deliveries["BattingTeam"]
    deliveries["innings"] = deliveries["Innings"].astype(int)
    valid_batting_team = deliveries["batting_team"].eq(deliveries["team1"]) | deliveries["batting_team"].eq(deliveries["team2"])
    if not valid_batting_team.all():
        bad = deliveries.loc[~valid_batting_team, ["ID", "Innings", "BattingTeam"]].head(5)
        raise ValueError(f"Batting team does not match the match record:\n{bad}")

    deliveries["bowling_team"] = np.where(
        deliveries["batting_team"].eq(deliveries["team1"]),
        deliveries["team2"],
        deliveries["team1"],
    )

    teams_per_innings = deliveries.groupby(["ID", "Innings"])["batting_team"].nunique()
    if not teams_per_innings.eq(1).all():
        raise ValueError("More than one batting team remains in a regular innings after Super Over removal.")

    extra_type = deliveries["ExtraType"].fillna("").astype(str).str.lower()
    is_wide = extra_type.str.contains("wide", regex=False)
    is_no_ball = extra_type.str.contains("noball", regex=False)
    is_bye = extra_type.str.contains("bye", regex=False)
    deliveries["faced"] = (~is_wide).astype(int)
    deliveries["legal"] = (~(is_wide | is_no_ball)).astype(int)
    deliveries["bowl"] = deliveries["TotalRun"] - np.where(
        is_bye,
        deliveries["ExtrasRun"] - is_no_ball.astype(int),
        0,
    )

    over_number = pd.to_numeric(deliveries["Overs"], errors="raise") + 1
    match_phase = np.select(
        [over_number <= 6, over_number <= 15],
        ["Powerplay (1-6)", "Middle Overs (7-15)"],
        default="Death Overs (16-20)",
    )
    wicket_kind = deliveries["Kind"].fillna("Not Out").astype(str)
    is_wicket = pd.to_numeric(deliveries["IsWicketDelivery"], errors="raise").astype(int)
    batter_runs = pd.to_numeric(deliveries["BatsmanRun"], errors="raise").astype(int)
    total_runs = pd.to_numeric(deliveries["TotalRun"], errors="raise").astype(int)

    cleaned_deliveries = pd.DataFrame(
        {
            "match_id": deliveries["ID"].astype(int),
            "innings": deliveries["Innings"].astype(int),
            "batting_team": deliveries["batting_team"],
            "over": pd.to_numeric(deliveries["Overs"], errors="raise").astype(int),
            "ball": pd.to_numeric(deliveries["BallNumber"], errors="raise").astype(int),
            "batter": deliveries["Batter"],
            "bowler": deliveries["Bowler"],
            "non_striker": deliveries["NonStriker"],
            "runs_batter": batter_runs,
            "runs_extras": pd.to_numeric(deliveries["ExtrasRun"], errors="raise").astype(int),
            "runs_total": total_runs,
            "wicket": is_wicket,
            "wicket_player_out": deliveries["PlayerOut"],
            "wicket_kind": wicket_kind,
            "season": deliveries["season"],
            "venue": deliveries["venue"],
            "city": deliveries["city"],
            "bowling_team": deliveries["bowling_team"],
            "over_number": over_number.astype(int),
            "match_phase": match_phase,
            "is_four": batter_runs.eq(4).astype(int),
            "is_six": batter_runs.eq(6).astype(int),
            "is_boundary": batter_runs.isin([4, 6]).astype(int),
            "is_dot_ball": total_runs.eq(0).astype(int),
            "y": deliveries["y"].astype(int),
            "wk": ((is_wicket == 1) & wicket_kind.str.lower().ne("retired hurt")).astype(int),
        }
    )

    extras_columns = [
        "ID", "Innings", "Overs", "BallNumber", "Batter", "Bowler",
        "NonStriker", "ExtraType", "BatsmanRun", "ExtrasRun", "TotalRun",
        "IsWicketDelivery", "PlayerOut", "Kind", "FieldersInvolved",
        "BattingTeam", "faced", "legal", "bowl", "match_id", "innings",
        "batting_team", "bowling_team",
    ]
    cleaned_extras = deliveries[extras_columns].copy()

    DATA.mkdir(parents=True, exist_ok=True)
    matches.to_csv(DATA / "matches.csv", index=False)
    cleaned_deliveries.to_csv(DATA / "deliveries.csv", index=False)
    cleaned_extras.to_csv(DATA / "deliveries_extras.csv", index=False)

    print(
        f"Prepared {len(matches):,} matches and {len(cleaned_deliveries):,} regular deliveries "
        f"({int(cleaned_deliveries['runs_total'].sum()):,} runs); "
        f"excluded {super_over_rows:,} Super Over deliveries."
    )
    print(f"Resolved {int(resolve_tie.sum())} tied-match winners from the eliminator field.")


if __name__ == "__main__":
    main()
