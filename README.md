# TASK 2 – DATA VISUALIZATION AND STORYTELLING

## Superstore Sales Performance Analysis Dashboard

This beginner-friendly project demonstrates a complete, repeatable sales-analysis workflow using Python, Pandas, CSV files, and Power BI Desktop (free). It creates a cleaned Power BI-ready file, calculates business KPIs and breakdowns, and explains how to build and export a dashboard manually.

> **Dataset notice:** The supplied data is a deterministic synthetic example inspired by the common Sample Superstore schema. It is not the official Sample Superstore dataset and does not represent a real business. All findings in `reports/insights_summary.txt` are calculated from the included data; do not present them as real-world Superstore results.

## Project structure

```text
superstore-sales-performance/
├── data/
│   ├── raw_superstore.csv
│   └── cleaned_superstore.csv
├── reports/
│   └── insights_summary.txt
├── src/
│   └── data_analysis.py
├── README.md
└── requirements.txt
```

## Tools

- Python 3.9 or later
- Pandas
- Power BI Desktop (free)
- CSV (Excel can also open both CSV files)

No paid API, paid software, or external data service is required. Power BI Desktop is used by you to build the actual dashboard; this Python project does **not** create a `.pbix` file or claim that a dashboard was automatically created.

## Run the analysis

Open a terminal in this project folder and run:

```bash
python -m pip install -r requirements.txt
python src/data_analysis.py
```

The script loads `data/raw_superstore.csv`, inspects the columns and data types, removes exact duplicate rows, handles missing values, parses the date fields, and writes:

- `data/cleaned_superstore.csv` — a row-level table suitable for Power BI.
- `reports/insights_summary.txt` — calculated KPIs, rankings, trends, and a short business story.

The provided CSVs are already included. If you replace the raw file with the official Sample Superstore export, retain the expected source columns (`Order ID`, `Order Date`, `Ship Date`, `Ship Mode`, `Customer ID`, `Customer Name`, `Segment`, `Country`, `City`, `State`, `Postal Code`, `Region`, `Product ID`, `Category`, `Sub-Category`, `Product Name`, `Sales`, `Quantity`, `Discount`, and `Profit`). The script standardizes column names and can also accept the cleaned snake_case names it produces.

### Column guide

| Column | Meaning |
|---|---|
| Order ID | Unique transaction/order reference; used for distinct order counts. |
| Order Date, Ship Date | Purchase and shipment dates. |
| Ship Mode | Shipping service level. |
| Customer ID, Customer Name | Customer identifiers and display name. |
| Segment | Customer group (Consumer, Corporate, or Home Office in this example). |
| Country, City, State, Postal Code, Region | Geographic attributes; postal code is optional. |
| Product ID, Product Name | Product identifier and display name. |
| Category, Sub-Category | Product hierarchy used for category analysis. |
| Sales | Revenue for the row, before profit. |
| Quantity | Units on the row. |
| Discount | Discount fraction (for example, `0.10` means 10%). |
| Profit | Row-level profit; negative values represent losses. |
| Month Start, Year | Derived from Order Date for chronological visual analysis. |

### Cleaning choices

- Exact duplicate rows are removed.
- Missing category/product/customer text and non-order IDs are labeled `Unknown`; rows missing an order ID or either date are excluded because they cannot be reliably used for order counts or time analysis.
- Missing postal codes are left blank; they are not needed for the visuals.
- Invalid/unparseable dates and rows with missing or non-numeric sales, quantity, or profit are excluded.
- Dates are stored in the output as ISO `YYYY-MM-DD`.
- Negative profit is retained because losses are meaningful.
- A `Month Start` date column is included for a correctly ordered monthly trend.

## KPIs

All measures respond to filters in Power BI:

| KPI | Definition |
|---|---|
| Total Sales | Sum of `Sales` |
| Total Profit | Sum of `Profit` |
| Total Orders | Distinct count of `Order ID` |
| Average Order Value | Total Sales divided by distinct orders |
| Total Quantity Sold | Sum of `Quantity` |
| Profit Margin | Total Profit divided by Total Sales |

Create these measures in Power BI from **Modeling → New measure**:

```DAX
Total Sales = SUM('Superstore'[Sales])
Total Profit = SUM('Superstore'[Profit])
Total Orders = DISTINCTCOUNT('Superstore'[Order ID])
Average Order Value = DIVIDE([Total Sales], [Total Orders])
Total Quantity Sold = SUM('Superstore'[Quantity])
Profit Margin = DIVIDE([Total Profit], [Total Sales])
```

Format Sales, Profit, and Average Order Value as currency; Profit Margin as percentage; Total Orders and Total Quantity Sold as whole numbers. If Power BI renamed the imported table, replace `'Superstore'` with the actual table name.

## Build the dashboard in Power BI Desktop

1. Launch Power BI Desktop. Select **Home → Get data → Text/CSV**, choose `data/cleaned_superstore.csv`, confirm the preview, and select **Load**.
2. In the Fields pane, confirm `Order Date`, `Ship Date`, and `Month Start` are Date fields (not text). If necessary select a column and choose **Column tools → Data type → Date**.
3. Create the six measures above using **Modeling → New measure**. Add four **Card** visuals for Total Sales, Total Profit, Total Orders, and Profit Margin. Drag the corresponding measure into each card's **Data/Fields** well.
4. Add a **Line chart**. Drag `Month Start` to **X-axis** and `Total Sales` to **Y-axis**. Use the date field itself (not the auto date hierarchy) and set the axis to **Continuous** if available. Sort ascending by Month Start.
5. Add a **Clustered bar chart** for category sales. Drag `Category` to **Y-axis** and `Total Sales` to **X-axis**. In the visual's **…** menu sort by Total Sales descending.
6. Add a **Donut chart**. Drag `Region` to **Legend** and `Total Sales` to **Values**.
7. Add a **Clustered bar chart** for sub-category profit. Drag `Sub-Category` to **Y-axis** and `Total Profit` to **X-axis**. Sort by Total Profit ascending to make loss-making sub-categories easy to spot; retain both positive and negative values.
8. Add three **Slicer** visuals. Put `Region` in one, `Category` in another, and `Order Date` in the third. For the date slicer, use the field (not its hierarchy) and choose **Between** or **Relative date** from the slicer menu.
9. Arrange and resize visuals, add a clear title such as “Superstore Sales Performance”, use consistent number formats, and verify that selecting a region/category/date changes the cards and charts. Use **Format → Edit interactions** if any slicer does not filter a visual.
10. Save the report as a `.pbix` file in the project folder (or another location you choose). Saving the report is a Power BI Desktop action; no `.pbix` is generated by the Python script.

### Visual field mapping

| Visual | Axis | Values | Legend | Filters |
|---|---|---|---|---|
| KPI cards | — | The matching measure (Sales, Profit, Orders, or Profit Margin) | — | Optional visual-level filter |
| Monthly line | X: `Month Start` | Y: `Total Sales` | — | Optional `Region` or `Category` |
| Category bar | Y: `Category` | X: `Total Sales` | — | Optional `Region` |
| Region donut | — | `Total Sales` | `Region` | Optional `Category` |
| Sub-category bar | Y: `Sub-Category` | X: `Total Profit` | — | Optional `Region` or `Category` |
| Slicer visuals | — | — | — | Put `Region`, `Category`, or `Order Date` in the slicer's **Field** well; these filter other visuals interactively. |

For a fixed filter rather than an interactive slicer, drag a field (for example `Region`) into **Filters on this visual** or **Filters on this page** in the Filters pane and select the values to keep. Avoid treating the Filters pane and a slicer as the same field well: slicers use their own **Field** well.

### Export the final dashboard as PDF

In Power BI Desktop, open the saved report, select **File → Export → Export to PDF**, choose the destination and file name, and confirm the export. Power BI exports report pages as they are laid out; check page size, orientation, and readability in **Format page → Canvas settings** before exporting. The exact menu labels can vary by Power BI Desktop version.

## Analysis and interpretation

Open `reports/insights_summary.txt` for exact, data-derived results. It reports the six KPIs, top/bottom regions, category and sub-category results, top products, segment breakdown, monthly/yearly performance, and data-quality counts. The business story in that report distinguishes observed results from recommended follow-up. Synthetic patterns are illustrative only and should not be treated as evidence about an actual retailer.

## Troubleshooting

- If imports fail, run `python -m pip install -r requirements.txt` using the Python interpreter you use to run the script.
- Run the script from any directory; it resolves its project paths relative to its own location.
- If replacing the data, keep the expected source columns and ensure sales, quantity, and profit contain numeric values. The script prints input/cleaned counts and output paths so problems are visible.
