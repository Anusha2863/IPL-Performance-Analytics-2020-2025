# IPL Performance Analytics (2020–2025)

A reproducible IPL performance-analysis project covering six seasons, built with Python, pandas, NumPy, Jupyter and ReportLab. It includes a four-page dashboard-style PDF, exported analysis tables, notebook, source scripts and dashboard screenshots.

![IPL overview dashboard](Dashboard/overview.png)

## Project highlights

- **413 match records** and **99,076 regular-innings deliveries** across 2020–2025.
- **140,531 runs** and **4,961 wickets** in the analysed deliveries.
- RCB recorded the most wins (**50**); GT had the highest win percentage (**61.7% across four seasons**).
- CSK won two titles in this period.
- Shubman Gill scored the most runs (**3,367**); Yuzvendra Chahal took the most wickets (**121**).
- Runs per match rose from **322.5 (2020)** to **358.1 (2025)**; sixes rose from **735** to **1,301**.
- Toss winners chose to field in **72.9%** of matches; the toss winner won **49.9%** of matches with a recorded winner, including Super Over outcomes.

These are results from the pinned community dataset snapshot, not official IPL statistics.

## Report page previews

| Overview | Team and player analysis |
|---|---|
| ![Overview](Dashboard/overview.png) | ![Team and player analysis](Dashboard/team_player_analysis.png) |
| **Trend analysis** | **Introduction** |
| ![Trend analysis](Dashboard/trend_analysis.png) | ![Introduction](Dashboard/introduction.png) |

These 2560 × 1440 PNGs are refreshed previews of the four-page PDF, not screenshots from Power BI Desktop. The PDF report is available at [`Report/IPL_Analytics_Report.pdf`](Report/IPL_Performance_Analysis_2020-2025.pdf).

## Data source and licence

This project uses one source: [ritesh-ojha/IPL-DATASET](https://github.com/ritesh-ojha/IPL-DATASET), pinned to commit `5c638d9225efe8c37ef84eea147ac2e54d123c92`.

- `Match_Info.csv.gz` — match metadata, results, toss decisions, venues and eliminator outcomes.
- `Ball_By_Ball_Match_Data.csv.gz` — ball-by-ball runs, extras, wickets and player details.
- The upstream repository identifies this dataset as **MIT-licensed**. The upstream MIT notice is included at `Dataset/raw/LICENSE-ritesh-ojha.txt` and summarised in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

The original ZIP also depended on `shayush05/ipl-data-analysis`, whose supplied project notes did not identify a licence file. That dependency and its files have been removed. The revised project uses only the MIT-licensed source above. The dataset licence does not automatically license this project's original code, PDF layout or dashboard design.

## Methodology

| Statistic | Calculation |
|---|---|
| Runs | Sum of `TotalRun` in regular innings 1 and 2; Super Over deliveries excluded |
| Wickets | All dismissals except retired hurt |
| Bowler wickets | Excludes run out, retired out and obstructing the field |
| Strike rate | Batter runs / balls faced × 100; wides excluded from balls faced |
| Economy | Runs charged to bowler / legal balls × 6; byes and leg-byes are not charged to the bowler |
| Team run rate and economy | Total runs, including all extras, / legal balls × 6 |
| Win % | Wins / matches played, including no-results in the denominator |
| Tied-match winner | Uses the upstream `eliminator` field when a match result is a tie |
| Champion | Winner of the last recorded match of each season by date |
| First-innings average | Mean first-innings total across matches |
| Toss field % | Share of all matches where the toss winner chose to field |
| Toss winner win % | Toss winner also won, among matches with a recorded winner; Super Over outcomes included |

### Cleaning and validation

- Keep seasons 2020–2025 using the match date.
- Standardise `Royal Challengers Bangalore` to `Royal Challengers Bengaluru` and `Kings XI Punjab` to `Punjab Kings`.
- Remove Super Over deliveries when the over/ball sequence resets within a match innings.
- Resolve tied-match winners from the `eliminator` field.
- Derive legal balls, balls faced and bowler-charged runs from the upstream extras fields.
- Run `Scripts/validate_data.py` after cleaning and analysis to check row counts, totals, team mapping and Super Over removal.

## Limitations

- The dataset is community-compiled and is not an official IPL feed.
- The supplied snapshot contains **71 matches for 2024**; coverage for that season is incomplete compared with the full scheduled season.
- Teams played different numbers of seasons; GT and LSG entered in 2022.
- Rain-shortened matches are included without adjustment.
- Season totals describe the records available in this dataset snapshot, not necessarily every official IPL fixture.

## Tools

Python 3.10–3.13, pandas, NumPy, ReportLab, matplotlib and JupyterLab. The report uses Carlito fonts; see `Scripts/fonts/NOTICE.txt`.

## Run locally

### 1. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Download and prepare the dataset

The two compressed upstream files are included in `Dataset/raw/`. The download script can restore them if they are missing.

```bash
python Scripts/download_data.py
python Scripts/data_cleaning.py
python Scripts/analysis.py
python Scripts/validate_data.py
python Scripts/build_report.py
```

### 4. Open the notebook

```bash
jupyter lab
```

Open `Notebooks/IPL_Analysis.ipynb`. Its first cell locates the project folder automatically, checks/downloads the source files and rebuilds the cleaned tables.

## Repository structure

```text
IPL-Performance-Analytics-2020-2025/
├── Dataset/
│   ├── raw/                 # MIT-licensed upstream source files + notice
│   ├── matches.csv          # cleaned match records
│   ├── deliveries.csv       # cleaned regular-innings deliveries
│   └── deliveries_extras.csv
├── Notebooks/
│   └── IPL_Analysis.ipynb
├── Scripts/
│   ├── download_data.py
│   ├── data_cleaning.py
│   ├── analysis.py
│   ├── validate_data.py
│   ├── build_report.py
│   └── fonts/
├── Results/                 # exported analysis tables
├── Report/                  # four-page PDF report
├── Screenshots/             # dashboard previews
├── Dashboard/               # Power BI rebuild notes + starter DAX
├── THIRD_PARTY_NOTICES.md
├── CHANGELOG.md
└── requirements.txt
```

## Power BI status

There is **no `.pbix` file** in this project. The current four-page report is generated in Python with ReportLab. `Dashboard/measures.dax` and `Dashboard/README.md` are preparation materials for rebuilding the report in Power BI Desktop; the DAX measures have not yet been validated in Power BI.

## Credits

The initial analysis code and report design were created with AI assistance (Claude). The data source and its upstream licence are documented above. This revised version uses one MIT-licensed dataset source, resolves Super Over winners, and adds validation checks.

## Project code licence

No separate licence is granted for the project's original analysis code or report design in this repository. The upstream dataset's MIT licence is separate; see `THIRD_PARTY_NOTICES.md`.
