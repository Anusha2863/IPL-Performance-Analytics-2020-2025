# Power BI preparation

**There is no `.pbix` file in this project.** The four-page report in `Report/IPL_Analytics_Report.pdf` is generated with Python and ReportLab by `Scripts/build_report.py`; it is not a Power BI export.

This folder contains:

- `measures.dax` — starter DAX measures for a Power BI rebuild.
- This guide — notes for recreating the report pages in Power BI Desktop.

To create a real Power BI file:

1. Open Power BI Desktop.
2. Import `Dataset/matches.csv`, `Dataset/deliveries.csv`, and `Dataset/deliveries_extras.csv`.
3. Create the relationships and measures described in `measures.dax`.
4. Rebuild the report pages using the existing screenshots as visual references.
5. Validate each KPI against the CSV files in `Results/`.
6. Save the finished Power BI report as `IPL_Dashboard.pbix`.

The DAX file is a starting point and has not been tested inside Power BI Desktop. Preserve the current navy, royal-blue, cyan and orange dashboard palette if rebuilding the pages.
