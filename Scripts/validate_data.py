"""Run consistency checks on the cleaned IPL 2020–2025 project data."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Dataset"
RESULTS = ROOT / "Results"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    required_files = [
        DATA / "matches.csv",
        DATA / "deliveries.csv",
        DATA / "deliveries_extras.csv",
    ]
    missing = [path for path in required_files if not path.exists()]
    require(not missing, f"Missing cleaned data files: {missing}. Run Scripts/data_cleaning.py first.")

    matches = pd.read_csv(DATA / "matches.csv", low_memory=False)
    deliveries = pd.read_csv(DATA / "deliveries.csv", low_memory=False)
    extras = pd.read_csv(DATA / "deliveries_extras.csv", low_memory=False)

    require(len(matches) == 413, f"Expected 413 match records; found {len(matches)}.")
    require(len(deliveries) == 99_076, f"Expected 99,076 regular deliveries; found {len(deliveries)}.")
    require(int(deliveries["runs_total"].sum()) == 140_531, "Total runs do not match the pinned source snapshot.")
    require(int(deliveries["wk"].sum()) == 4_961, "Wicket total does not match the pinned source snapshot.")
    require(set(matches["y"].astype(int).unique()) == set(range(2020, 2026)), "The data must cover each season from 2020 through 2025.")
    require(len(extras) == len(deliveries), "The extras table and cleaned deliveries table have different row counts.")
    require(set(deliveries["match_id"].unique()).issubset(set(matches["match_id"])), "Some deliveries refer to unknown matches.")

    team_lookup = matches.set_index("match_id")[["team1", "team2"]]
    checked = deliveries.join(team_lookup, on="match_id", how="left")
    batting_is_valid = checked["batting_team"].eq(checked["team1"]) | checked["batting_team"].eq(checked["team2"])
    require(bool(batting_is_valid.all()), "A delivery has a batting team not listed in its match record.")
    require(
        deliveries.groupby(["match_id", "innings"])["batting_team"].nunique().eq(1).all(),
        "A regular innings contains more than one batting team; Super Over rows may remain.",
    )

    innings_groups = deliveries.groupby(["match_id", "innings"], sort=False)
    previous_over = innings_groups["over"].shift()
    previous_ball = innings_groups["ball"].shift()
    sequence_reset = deliveries["over"].lt(previous_over) | (
        deliveries["over"].eq(previous_over) & deliveries["ball"].lt(previous_ball)
    )
    require(not bool(sequence_reset.any()), "A regular innings contains a ball-sequence reset; Super Over rows may remain.")

    tied_matches = matches[matches["result_type"].eq("tie")]
    require(len(tied_matches) == 6, f"Expected 6 tied matches in this snapshot; found {len(tied_matches)}.")
    require(tied_matches["winner"].notna().all(), "A tied match has no resolved Super Over winner.")
    require(tied_matches["winner"].eq(tied_matches["eliminator"]).all(), "A tied match winner does not match the eliminator field.")

    for filename in [
        "champions.csv", "season_summary.csv", "team_stats.csv",
        "top_batters.csv", "top_bowlers.csv", "venues.csv",
    ]:
        require((RESULTS / filename).exists(), f"Missing analysis output: Results/{filename}.")

    print("Validation passed.")
    print(f"Matches: {len(matches):,} | Deliveries: {len(deliveries):,} | Runs: {int(deliveries['runs_total'].sum()):,} | Wickets: {int(deliveries['wk'].sum()):,}")
    print(f"Tied matches resolved through Super Overs: {len(tied_matches)}")


if __name__ == "__main__":
    main()
