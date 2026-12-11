"""Clean the example Superstore dataset and write calculated findings.

The included source data is synthetic. Replace it with a compatible CSV to
analyze another dataset; all paths are resolved relative to this project.
"""

from __future__ import annotations

from pathlib import Path
import random
import re
import sys

import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT_DIR / "data" / "raw_superstore.csv"
CLEAN_FILE = PROJECT_DIR / "data" / "cleaned_superstore.csv"
REPORT_FILE = PROJECT_DIR / "reports" / "insights_summary.txt"

REQUIRED_COLUMNS = [
    "order_id", "order_date", "ship_date", "ship_mode", "customer_id",
    "customer_name", "segment", "country", "city", "state", "postal_code",
    "region", "product_id", "category", "sub_category", "product_name",
    "sales", "quantity", "discount", "profit",
]
TEXT_COLUMNS = [
    "order_id", "ship_mode", "customer_id", "customer_name", "segment",
    "country", "city", "state", "region", "product_id", "category",
    "sub_category", "product_name",
]


def create_synthetic_source(path: Path) -> None:
    """Create reproducible practice data when no source CSV has been supplied."""
    rng = random.Random(2026)
    regions = ["West", "East", "Central", "South"]
    categories = {
        "Technology": {
            "Phones": ("Mobile", "Desk Phone", "Tablet"),
            "Accessories": ("USB Hub", "Keyboard", "Headset"),
            "Copiers": ("Office Copier", "Compact Copier"),
        },
        "Furniture": {
            "Chairs": ("Ergonomic Chair", "Task Chair", "Conference Chair"),
            "Tables": ("Meeting Table", "Work Desk", "Side Table"),
            "Bookcases": ("Office Bookcase", "Storage Shelf"),
        },
        "Office Supplies": {
            "Paper": ("Copy Paper", "Notebook", "Printer Paper"),
            "Binders": ("Ring Binder", "Presentation Binder"),
            "Storage": ("File Box", "Desk Organizer", "Storage Bin"),
        },
    }
    customers = [(f"C-{i:03d}", f"Customer {i:03d}") for i in range(1, 81)]
    rows = []
    for order_number in range(1, 241):
        order_date = pd.Timestamp("2021-01-01") + pd.Timedelta(
            days=rng.randrange(0, 1460)
        )
        order_id = f"ORD-{order_number:05d}"
        customer_id, customer_name = rng.choice(customers)
        segment = rng.choices(
            ["Consumer", "Corporate", "Home Office"], weights=[52, 30, 18]
        )[0]
        region = rng.choice(regions)
        city_state = {
            "West": ("Los Angeles", "California"),
            "East": ("New York City", "New York"),
            "Central": ("Chicago", "Illinois"),
            "South": ("Houston", "Texas"),
        }
        city, state = city_state[region]
        for _ in range(rng.choices([1, 2, 3], weights=[0.57, 0.34, 0.09])[0]):
            category = rng.choices(
                ["Technology", "Furniture", "Office Supplies"],
                weights=[0.27, 0.31, 0.42],
            )[0]
            sub_category = rng.choice(list(categories[category]))
            product = rng.choice(categories[category][sub_category])
            quantity = rng.randint(1, 5)
            unit_price = {
                "Technology": 125,
                "Furniture": 95,
                "Office Supplies": 22,
            }[category] * rng.uniform(0.55, 1.65)
            sales = round(unit_price * quantity, 2)
            discount = rng.choice([0, 0, 0.05, 0.10, 0.15, 0.20, 0.30])
            base_margin = {
                "Technology": 0.22,
                "Furniture": 0.12,
                "Office Supplies": 0.17,
            }[category]
            if sub_category == "Tables":
                base_margin = -0.08
            profit = round(sales * (base_margin - discount * 0.7 + rng.uniform(-0.06, 0.07)), 2)
            ship_date = order_date + pd.Timedelta(days=rng.randint(1, 6))
            rows.append({
                "Order ID": order_id,
                "Order Date": order_date.strftime("%Y-%m-%d"),
                "Ship Date": ship_date.strftime("%Y-%m-%d"),
                "Ship Mode": rng.choice(["Standard Class", "Second Class", "First Class"]),
                "Customer ID": customer_id,
                "Customer Name": customer_name,
                "Segment": segment,
                "Country": "United States",
                "City": city,
                "State": state,
                "Postal Code": "",
                "Region": region,
                "Product ID": f"P-{category[:3].upper()}-{sub_category[:3].upper()}-{product[:3].upper()}",
                "Category": category,
                "Sub-Category": sub_category,
                "Product Name": product,
                "Sales": sales,
                "Quantity": quantity,
                "Discount": discount,
                "Profit": profit,
            })

    # Include one blank postal code and one exact duplicate to exercise cleaning.
    if rows:
        rows[0]["Postal Code"] = "90001"
        rows.append(rows[0].copy())
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(path, index=False)


def standardize_column_name(name: object) -> str:
    """Convert source headers such as 'Order ID' to 'order_id'."""
    return re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", str(name).strip().lower())).strip("_")


def load_and_clean(path: Path) -> tuple[pd.DataFrame, dict[str, int]]:
    raw = pd.read_csv(path)
    original_rows = len(raw)
    original_columns = list(raw.columns)
    raw.columns = [standardize_column_name(column) for column in raw.columns]

    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(raw.columns))
    if missing_columns:
        raise ValueError(
            "The input CSV is missing required columns: " + ", ".join(missing_columns)
        )

    duplicates = int(raw.duplicated().sum())
    frame = raw.drop_duplicates().copy()
    for column in TEXT_COLUMNS:
        frame[column] = frame[column].astype("string").str.strip()
        frame[column] = frame[column].replace("", pd.NA)

    for column in ("order_date", "ship_date"):
        frame[column] = pd.to_datetime(frame[column], errors="coerce")

    for column in ("sales", "quantity", "discount", "profit"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")

    required_before = len(frame)
    frame = frame.dropna(
        subset=["order_id", "order_date", "ship_date", "sales", "quantity", "profit"]
    ).copy()
    removed_invalid_required = required_before - len(frame)
    frame["postal_code"] = pd.to_numeric(frame["postal_code"], errors="coerce").astype("Int64")
    frame["ship_mode"] = frame["ship_mode"].fillna("Unknown")
    for column in ("customer_id", "customer_name", "segment", "country", "city",
                   "state", "region", "product_id", "category", "sub_category",
                   "product_name"):
        frame[column] = frame[column].fillna("Unknown")

    frame["order_date"] = frame["order_date"].dt.normalize()
    frame["ship_date"] = frame["ship_date"].dt.normalize()
    frame["month_start"] = frame["order_date"].dt.to_period("M").dt.to_timestamp()
    frame["year"] = frame["order_date"].dt.year.astype("int64")
    frame = frame.sort_values(["order_date", "order_id", "product_id"], kind="stable")
    frame = frame.rename(columns={
        "order_id": "Order ID", "order_date": "Order Date", "ship_date": "Ship Date",
        "ship_mode": "Ship Mode", "customer_id": "Customer ID",
        "customer_name": "Customer Name", "segment": "Segment",
        "country": "Country", "city": "City", "state": "State",
        "postal_code": "Postal Code", "region": "Region", "product_id": "Product ID",
        "category": "Category", "sub_category": "Sub-Category",
        "product_name": "Product Name", "sales": "Sales", "quantity": "Quantity",
        "discount": "Discount", "profit": "Profit", "month_start": "Month Start",
        "year": "Year",
    })
    counts = {
        "input_rows": original_rows,
        "input_columns": len(original_columns),
        "duplicate_rows_removed": duplicates,
        "invalid_required_rows_removed": removed_invalid_required,
        "clean_rows": len(frame),
    }
    return frame, counts


def money(value: float) -> str:
    return f"${value:,.2f}"


def ranked_lines(frame: pd.DataFrame, group: str, metric: str, count: int = 5) -> list[str]:
    totals = frame.groupby(group, dropna=False)[metric].sum().sort_values(ascending=False)
    return [f"  {name}: {money(value)}" for name, value in totals.head(count).items()]


def create_report(frame: pd.DataFrame, counts: dict[str, int]) -> str:
    sales = float(frame["Sales"].sum())
    profit = float(frame["Profit"].sum())
    orders = int(frame["Order ID"].nunique())
    quantity = int(frame["Quantity"].sum())
    margin = profit / sales if sales else 0.0
    aov = sales / orders if orders else 0.0

    yearly = frame.groupby("Year")["Sales"].sum().sort_index()
    monthly = frame.groupby("Month Start")["Sales"].sum().sort_index()
    category_sales = frame.groupby("Category")["Sales"].sum().sort_values(ascending=False)
    sub_profit = frame.groupby("Sub-Category")["Profit"].sum().sort_values()
    region_sales = frame.groupby("Region")["Sales"].sum().sort_values(ascending=False)
    segment_sales = frame.groupby("Segment")["Sales"].sum().sort_values(ascending=False)
    product_sales = frame.groupby("Product Name")["Sales"].sum().sort_values(ascending=False)

    lines = [
        "SUPERSTORE SALES PERFORMANCE ANALYSIS",
        "Dataset: Deterministic synthetic example; not the official Sample Superstore data.",
        "All results below are calculated from data/raw_superstore.csv.",
        "",
        "DATA INSPECTION AND CLEANING",
        f"Input: {counts['input_rows']:,} rows, {counts['input_columns']} columns.",
        f"Exact duplicate rows removed: {counts['duplicate_rows_removed']:,}.",
        f"Rows removed for missing/invalid required identifiers, dates, or measures: "
        f"{counts['invalid_required_rows_removed']:,}.",
        f"Clean rows: {counts['clean_rows']:,}.",
        f"Date range: {frame['Order Date'].min():%Y-%m-%d} to {frame['Order Date'].max():%Y-%m-%d}.",
        "",
        "KPIs",
        f"Total Sales: {money(sales)}",
        f"Total Profit: {money(profit)}",
        f"Total Orders (distinct Order ID): {orders:,}",
        f"Average Order Value (sales / distinct orders): {money(aov)}",
        f"Total Quantity Sold: {quantity:,}",
        f"Profit Margin (profit / sales): {margin:.2%}",
        "",
        "SALES BY REGION",
        *ranked_lines(frame, "Region", "Sales"),
        "",
        "SALES BY CATEGORY",
        *ranked_lines(frame, "Category", "Sales"),
        "",
        "PROFIT BY SUB-CATEGORY (lowest first)",
        *[f"  {name}: {money(value)}" for name, value in sub_profit.head(8).items()],
        "",
        "SALES BY SEGMENT",
        *ranked_lines(frame, "Segment", "Sales"),
        "",
        "TOP PRODUCTS BY SALES",
        *ranked_lines(frame, "Product Name", "Sales"),
        "",
        "YEARLY SALES",
        *[f"  {year}: {money(value)}" for year, value in yearly.items()],
        "",
        "MONTHLY SALES (chronological)",
        *[f"  {date:%Y-%m}: {money(value)}" for date, value in monthly.items()],
        "",
        "CALCULATED OBSERVATIONS",
    ]

    if not region_sales.empty:
        lines.append(
            f"- {region_sales.index[0]} leads sales by region at {money(float(region_sales.iloc[0]))}; "
            f"{region_sales.index[-1]} is lowest at {money(float(region_sales.iloc[-1]))}."
        )
    if not category_sales.empty:
        lines.append(
            f"- {category_sales.index[0]} is the largest sales category at "
            f"{money(float(category_sales.iloc[0]))}."
        )
    if not sub_profit.empty:
        lines.append(
            f"- {sub_profit.index[0]} has the lowest sub-category profit "
            f"({money(float(sub_profit.iloc[0]))}); investigate its pricing, discounting, and costs."
        )
        if float(sub_profit.iloc[0]) < 0:
            lines.append("- At least one sub-category has negative total profit; sales volume alone may hide a loss.")
    if len(monthly) > 1:
        peak_month = monthly.idxmax()
        low_month = monthly.idxmin()
        lines.append(
            f"- Monthly sales range from {money(float(monthly.loc[low_month]))} "
            f"({low_month:%Y-%m}) to {money(float(monthly.loc[peak_month]))} ({peak_month:%Y-%m})."
        )
    if len(yearly) > 1:
        first_year, last_year = int(yearly.index[0]), int(yearly.index[-1])
        first_sales, last_sales = float(yearly.iloc[0]), float(yearly.iloc[-1])
        change = (last_sales - first_sales) / first_sales if first_sales else 0.0
        lines.append(
            f"- Sales changed {change:+.1%} between {first_year} and {last_year} "
            f"({money(first_sales)} to {money(last_sales)})."
        )
    if not segment_sales.empty:
        lines.append(
            f"- {segment_sales.index[0]} is the largest segment by sales "
            f"({money(float(segment_sales.iloc[0]))})."
        )
    if not product_sales.empty:
        lines.append(
            f"- {product_sales.index[0]} is the top product by sales "
            f"({money(float(product_sales.iloc[0]))})."
        )

    lines.extend([
        "",
        "BUSINESS STORY",
        "What happened? The rankings and time-series above show where synthetic-example sales and profit "
        "are concentrated, and whether monthly/yearly totals rise or fall.",
        "Why did it happen? This dataset can show associations by region, category, segment, product, and "
        "time, but it does not establish cause. Check prices, discounts, costs, stock availability, and "
        "customer mix before attributing a trend to a business decision.",
        "What should improve? Review low/negative-profit sub-categories alongside discount and sales data; "
        "compare strong and weak regions and segments; investigate unusual monthly peaks or dips; and test "
        "targeted pricing or assortment changes against a baseline. Validate every recommendation on real "
        "business data before acting.",
        "",
        "Interpretation warning: Synthetic data is provided for learning and does not describe a real retailer.",
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    if not RAW_FILE.exists():
        print("No input CSV found; creating the documented synthetic practice dataset.")
        create_synthetic_source(RAW_FILE)
    try:
        frame, counts = load_and_clean(RAW_FILE)
        if frame.empty:
            raise ValueError("No valid rows remain after cleaning; check the input data.")
        print("Cleaned columns and data types:")
        for column, dtype in frame.dtypes.items():
            print(f"  {column}: {dtype}")
        CLEAN_FILE.parent.mkdir(parents=True, exist_ok=True)
        REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(CLEAN_FILE, index=False, date_format="%Y-%m-%d")
        REPORT_FILE.write_text(create_report(frame, counts), encoding="utf-8")
    except (OSError, ValueError, pd.errors.ParserError) as error:
        print(f"Analysis failed: {error}", file=sys.stderr)
        return 1
    print(f"Loaded {counts['input_rows']:,} rows and {counts['input_columns']} columns.")
    print(f"Removed {counts['duplicate_rows_removed']:,} duplicates and "
          f"{counts['invalid_required_rows_removed']:,} invalid required rows.")
    print(f"Cleaned data: {CLEAN_FILE}")
    print(f"Calculated findings: {REPORT_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
