# Group 7 - Prairie Pantry Grocers
# Part 3 - Analytics and Dashboards

import os
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

from plotly.subplots import make_subplots
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, URL


# ==================================================
# 1. Configuration
# ==================================================

ROOT = Path(__file__).resolve().parent.parent

load_dotenv(ROOT / ".env")

DASHBOARD_DIR = ROOT / "dashboards"
SCREENSHOT_DIR = ROOT / "screenshots"
EVIDENCE_DIR = ROOT / "evidence" / "analytics"

GREEN = "#367E68"
DARK_GREEN = "#163B30"
LIGHT_GREEN = "#83B5A5"
ORANGE = "#F59E0B"
RED = "#DC2626"
BLUE = "#4682B4"
BACKGROUND = "#F5F7F6"

CATEGORY_COLORS = [
    "#367E68",
    "#4682B4",
    "#E9B949",
    "#9275C1",
    "#94A3B8"
]


def get_engine():
    db_url = URL.create(
        drivername="postgresql+psycopg",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "retail_dw")
    )

    return create_engine(
        db_url,
        connect_args={"connect_timeout": 5}
    )


def read_query(conn, query):
    return pd.read_sql_query(text(query), conn)


# ==================================================
# 2. Sales Analytics
# ==================================================

def load_sales_data(conn):

    summary = read_query(conn, """
        SELECT
            COUNT(*) AS sales_lines,
            COUNT(DISTINCT (
                store_code, sale_date, receipt_no
            )) AS total_transactions,
            SUM(quantity) AS net_units_sold,
            SUM(net_sales) AS total_net_sales,
            ROUND(
                SUM(net_sales) /
                NULLIF(COUNT(DISTINCT (
                    store_code, sale_date, receipt_no
                )), 0), 2
            ) AS average_transaction_value,
            MIN(sale_date) AS start_date,
            MAX(sale_date) AS end_date
        FROM dw.fact_sales
    """)

    by_store = read_query(conn, """
        SELECT
            s.store_name,
            SUM(f.net_sales) AS net_sales
        FROM dw.fact_sales f
        JOIN dw.dim_store s
            ON f.store_code = s.store_code
        GROUP BY s.store_code, s.store_name
        ORDER BY net_sales DESC
    """)

    weekly = read_query(conn, """
        SELECT
            d.week_start,
            SUM(f.net_sales) AS net_sales
        FROM dw.fact_sales f
        JOIN dw.dim_date d
            ON f.sale_date = d.full_date
        GROUP BY d.week_start
        ORDER BY d.week_start
    """)

    top_products = read_query(conn, """
        SELECT
            p.product_name,
            SUM(f.quantity) AS net_units_sold,
            SUM(f.net_sales) AS net_sales
        FROM dw.fact_sales f
        JOIN dw.dim_product p
            ON f.product_code = p.product_code
        GROUP BY p.product_code, p.product_name
        ORDER BY net_sales DESC, p.product_code
        LIMIT 5
    """)

    by_category = read_query(conn, """
        SELECT
            p.category,
            SUM(f.net_sales) AS net_sales
        FROM dw.fact_sales f
        JOIN dw.dim_product p
            ON f.product_code = p.product_code
        GROUP BY p.category
        ORDER BY net_sales DESC
    """)

    return {
        "summary": summary,
        "by_store": by_store,
        "weekly": weekly,
        "top_products": top_products,
        "by_category": by_category
    }


# ==================================================
# 3. Inventory Analytics
# ==================================================

def load_inventory_data(conn):

    summary = read_query(conn, """
        SELECT
            snapshot_date,
            SUM(on_hand) AS total_units_on_hand,
            COUNT(*) AS inventory_items,

            COUNT(*) FILTER (
                WHERE on_hand = 0
            ) AS out_of_stock,

            COUNT(*) FILTER (
                WHERE on_hand > 0
                AND on_hand <= reorder_point
            ) AS low_stock,

            COUNT(*) FILTER (
                WHERE on_hand > reorder_point
            ) AS healthy_stock

        FROM dw.fact_inventory

        WHERE snapshot_date = (
            SELECT MAX(snapshot_date)
            FROM dw.fact_inventory
        )

        GROUP BY snapshot_date
    """)

    by_store = read_query(conn, """
        SELECT
            s.store_name,
            SUM(f.on_hand) AS units_on_hand,

            COUNT(*) FILTER (
                WHERE f.on_hand = 0
            ) AS out_of_stock,

            COUNT(*) FILTER (
                WHERE f.on_hand > 0
                AND f.on_hand <= f.reorder_point
            ) AS low_stock,

            COUNT(*) FILTER (
                WHERE f.on_hand > f.reorder_point
            ) AS healthy_stock

        FROM dw.fact_inventory f

        JOIN dw.dim_store s
            ON f.store_code = s.store_code

        WHERE f.snapshot_date = (
            SELECT MAX(snapshot_date)
            FROM dw.fact_inventory
        )

        GROUP BY s.store_code, s.store_name
        ORDER BY s.store_name
    """)

    weekly = read_query(conn, """
        SELECT
            snapshot_date,
            SUM(units_restocked) AS restocked_units
        FROM dw.fact_inventory
        GROUP BY snapshot_date
        ORDER BY snapshot_date
    """)

    restock = read_query(conn, """
        SELECT
            s.store_name,
            p.product_name,
            f.on_hand,
            f.reorder_point,
            f.reorder_point - f.on_hand AS stock_gap

        FROM dw.fact_inventory f

        JOIN dw.dim_store s
            ON f.store_code = s.store_code

        JOIN dw.dim_product p
            ON f.product_code = p.product_code

        WHERE f.snapshot_date = (
            SELECT MAX(snapshot_date)
            FROM dw.fact_inventory
        )

        AND f.on_hand <= f.reorder_point

        ORDER BY
            stock_gap DESC,
            s.store_name,
            p.product_name
    """)

    by_category = read_query(conn, """
        SELECT
            p.category,
            SUM(f.on_hand) AS units_on_hand

        FROM dw.fact_inventory f

        JOIN dw.dim_product p
            ON f.product_code = p.product_code

        WHERE f.snapshot_date = (
            SELECT MAX(snapshot_date)
            FROM dw.fact_inventory
        )

        GROUP BY p.category
        ORDER BY units_on_hand DESC
    """)

    return {
        "summary": summary,
        "by_store": by_store,
        "weekly": weekly,
        "restock": restock,
        "by_category": by_category
    }


# ==================================================
# 4. Data Validation
# ==================================================

def validate_results(sales, inventory):

    if sales["summary"].empty:
        raise RuntimeError("Sales data is empty.")

    if inventory["summary"].empty:
        raise RuntimeError("Inventory data is empty.")

    s = sales["summary"].iloc[0]
    i = inventory["summary"].iloc[0]

    if int(s["sales_lines"]) == 0:
        raise RuntimeError(
            "No sales data. Run Part 2 ETL first."
        )

    total_sales = float(s["total_net_sales"])
    total_inventory = int(i["total_units_on_hand"])

    results = []

    def check(name, actual, expected, tolerance=0):

        passed = (
            abs(float(actual) - float(expected))
            <= tolerance
        )

        status = "PASS" if passed else "FAIL"

        message = (
            f"{status}: {name} | "
            f"Actual: {actual} | Expected: {expected}"
        )

        results.append(message)
        print(message)

        if not passed:
            raise RuntimeError(
                f"Validation failed: {name}"
            )

    check(
        "Sales by store",
        round(sales["by_store"]["net_sales"].sum(), 2),
        total_sales,
        0.01
    )

    check(
        "Weekly sales",
        round(sales["weekly"]["net_sales"].sum(), 2),
        total_sales,
        0.01
    )

    check(
        "Sales by category",
        round(sales["by_category"]["net_sales"].sum(), 2),
        total_sales,
        0.01
    )

    check(
        "Inventory by store",
        inventory["by_store"]["units_on_hand"].sum(),
        total_inventory
    )

    check(
        "Inventory by category",
        inventory["by_category"]["units_on_hand"].sum(),
        total_inventory
    )

    check(
        "Inventory status total",
        i["healthy_stock"]
        + i["low_stock"]
        + i["out_of_stock"],
        i["inventory_items"]
    )

    check(
        "Low stock by store",
        inventory["by_store"]["low_stock"].sum(),
        i["low_stock"]
    )

    check(
        "Out of stock by store",
        inventory["by_store"]["out_of_stock"].sum(),
        i["out_of_stock"]
    )

    check(
        "Restocking priority records",
        len(inventory["restock"]),
        i["low_stock"] + i["out_of_stock"]
    )

    return results


# ==================================================
# 5. Dashboard Helpers
# ==================================================

def add_kpi(
    fig, row, col, label, value,
    prefix="", valueformat=",d",
    color=DARK_GREEN
):

    fig.add_trace(
        go.Indicator(
            mode="number",
            value=float(value),
            title={
                "text": label,
                "font": {
                    "size": 16,
                    "color": "#64748B"
                }
            },
            number={
                "prefix": prefix,
                "valueformat": valueformat,
                "font": {
                    "size": 34,
                    "color": color
                }
            }
        ),
        row=row,
        col=col
    )


def apply_layout(fig, title, subtitle):

    fig.update_layout(
        title={
            "text": (
                f"<b>{title}</b><br>"
                f"<sup>{subtitle}</sup>"
            ),
            "x": 0.03,
            "y": 0.98,
            "xanchor": "left"
        },

        template="plotly_white",

        font={
            "family": "Arial",
            "size": 13,
            "color": DARK_GREEN
        },

        paper_bgcolor=BACKGROUND,
        plot_bgcolor="#FFFFFF",

        width=1400,
        height=1000,

        margin={
            "l": 65,
            "r": 55,
            "t": 130,
            "b": 70
        },

        hoverlabel={
            "bgcolor": "#FFFFFF",
            "font_size": 13
        }
    )

    fig.update_annotations(
        font_size=16,
        font_color=DARK_GREEN
    )

    fig.update_xaxes(
        showgrid=False,
        automargin=True
    )

    fig.update_yaxes(
        gridcolor="#E5E7EB",
        automargin=True
    )


# ==================================================
# 6. Sales Performance Dashboard
# ==================================================

def create_sales_dashboard(data):

    summary = data["summary"].iloc[0]

    stores = data["by_store"]
    weekly = data["weekly"]

    products = data["top_products"].sort_values(
        "net_sales",
        ascending=True
    )

    categories = data["by_category"]

    fig = make_subplots(
        rows=3,
        cols=4,

        specs=[
            [
                {"type": "indicator"},
                {"type": "indicator"},
                {"type": "indicator"},
                {"type": "indicator"}
            ],
            [
                {"type": "xy", "colspan": 2},
                None,
                {"type": "xy", "colspan": 2},
                None
            ],
            [
                {"type": "xy", "colspan": 2},
                None,
                {"type": "domain", "colspan": 2},
                None
            ]
        ],

        subplot_titles=(
            "",
            "",
            "",
            "",
            "Sales by Store",
            "Weekly Sales Trend",
            "Top 5 Products by Net Sales",
            "Sales by Category"
        ),

        row_heights=[0.20, 0.40, 0.40],
        horizontal_spacing=0.09,
        vertical_spacing=0.13
    )

    # KPI cards

    add_kpi(
        fig, 1, 1,
        "Total Net Sales",
        summary["total_net_sales"],
        prefix="$",
        valueformat=",.2f"
    )

    add_kpi(
        fig, 1, 2,
        "Total Transactions",
        summary["total_transactions"]
    )

    add_kpi(
        fig, 1, 3,
        "Net Units Sold",
        summary["net_units_sold"]
    )

    add_kpi(
        fig, 1, 4,
        "Average Transaction Value",
        summary["average_transaction_value"],
        prefix="$",
        valueformat=",.2f"
    )

    # Sales by store

    fig.add_trace(
        go.Bar(
            x=stores["store_name"],
            y=stores["net_sales"],
            marker_color=GREEN,
            texttemplate="$%{y:,.2f}",
            textposition="inside",
            hovertemplate=(
                "%{x}<br>"
                "Net sales: $%{y:,.2f}"
                "<extra></extra>"
            ),
            showlegend=False
        ),
        row=2,
        col=1
    )

    # Weekly sales trend

    fig.add_trace(
        go.Scatter(
            x=weekly["week_start"],
            y=weekly["net_sales"],
            mode="lines+markers",
            line={
                "color": GREEN,
                "width": 3
            },
            marker={"size": 7},
            fill="tozeroy",
            fillcolor="rgba(54,126,104,0.10)",
            hovertemplate=(
                "%{x|%b %d, %Y}<br>"
                "Net sales: $%{y:,.2f}"
                "<extra></extra>"
            ),
            showlegend=False
        ),
        row=2,
        col=3
    )

    # Top products

    fig.add_trace(
        go.Bar(
            x=products["net_sales"],
            y=products["product_name"],
            orientation="h",
            marker_color=GREEN,
            texttemplate="$%{x:,.2f}",
            textposition="inside",
            hovertemplate=(
                "%{y}<br>"
                "Net sales: $%{x:,.2f}"
                "<extra></extra>"
            ),
            showlegend=False
        ),
        row=3,
        col=1
    )

    # Sales by category

    fig.add_trace(
        go.Pie(
            labels=categories["category"],
            values=categories["net_sales"],
            hole=0.55,
            marker={
                "colors": CATEGORY_COLORS
            },
            textinfo="label+percent",
            hovertemplate=(
                "%{label}<br>"
                "Net sales: $%{value:,.2f}<br>"
                "%{percent}"
                "<extra></extra>"
            ),
            showlegend=False
        ),
        row=3,
        col=3
    )

    start = pd.Timestamp(
        summary["start_date"]
    ).strftime("%b %d, %Y")

    end = pd.Timestamp(
        summary["end_date"]
    ).strftime("%b %d, %Y")

    apply_layout(
        fig,
        "Prairie Pantry Grocers | Sales Performance",
        f"Sales period: {start} - {end}"
    )

    fig.update_yaxes(
        tickprefix="$",
        rangemode="tozero",
        row=2,
        col=1
    )

    fig.update_yaxes(
        tickprefix="$",
        row=2,
        col=3
    )

    fig.update_xaxes(
        tickformat="%b %d",
        row=2,
        col=3
    )

    fig.update_xaxes(
        tickprefix="$",
        rangemode="tozero",
        row=3,
        col=1
    )

    return fig


# ==================================================
# 7. Inventory Performance Dashboard
# ==================================================

def create_inventory_dashboard(data):

    summary = data["summary"].iloc[0]
    stores = data["by_store"]
    weekly = data["weekly"]
    categories = data["by_category"]
    restock = data["restock"].head(5)

    fig = make_subplots(
        rows=3,
        cols=4,

        specs=[
            [
                {"type": "indicator"},
                {"type": "indicator"},
                {"type": "indicator"},
                {"type": "indicator"}
            ],
            [
                {"type": "xy", "colspan": 2},
                None,
                {"type": "xy", "colspan": 2},
                None
            ],
            [
                {"type": "xy", "colspan": 2},
                None,
                {"type": "table", "colspan": 2},
                None
            ]
        ],

        subplot_titles=(
            "",
            "",
            "",
            "",
            "Stock Status by Store",
            "Weekly Restocking Trend",
            "Inventory by Category",
            "Top 5 Restocking Priorities"
        ),

        row_heights=[0.20, 0.40, 0.40],
        horizontal_spacing=0.09,
        vertical_spacing=0.13
    )

    # KPI cards

    add_kpi(
        fig, 1, 1,
        "Units on Hand",
        summary["total_units_on_hand"]
    )

    add_kpi(
        fig, 1, 2,
        "Low Stock Items",
        summary["low_stock"],
        color=ORANGE
    )

    add_kpi(
        fig, 1, 3,
        "Out of Stock Items",
        summary["out_of_stock"],
        color=RED if summary["out_of_stock"] else GREEN
    )

    add_kpi(
        fig, 1, 4,
        "Healthy Stock Items",
        summary["healthy_stock"],
        color=GREEN
    )

    # Stock status by store

    statuses = [
        ("Healthy Stock", "healthy_stock", GREEN),
        ("Low Stock", "low_stock", ORANGE),
        ("Out of Stock", "out_of_stock", RED)
    ]

    for label, column, color in statuses:

        fig.add_trace(
            go.Bar(
                x=stores["store_name"],
                y=stores[column],
                name=label,
                marker_color=color,
                text=[
                    str(value) if value > 0 else ""
                    for value in stores[column]
                ],
                textposition="inside",
                hovertemplate=(
                    "%{x}<br>"
                    + label
                    + ": %{y}"
                    "<extra></extra>"
                )
            ),
            row=2,
            col=1
        )

    # Weekly restocking trend

    fig.add_trace(
        go.Scatter(
            x=weekly["snapshot_date"],
            y=weekly["restocked_units"],
            mode="lines+markers",
            line={
                "color": BLUE,
                "width": 3
            },
            marker={"size": 7},
            fill="tozeroy",
            fillcolor="rgba(70,130,180,0.10)",
            hovertemplate=(
                "%{x|%b %d, %Y}<br>"
                "Restocked units: %{y:,}"
                "<extra></extra>"
            ),
            showlegend=False
        ),
        row=2,
        col=3
    )

    # Inventory by category

    fig.add_trace(
        go.Bar(
            x=categories["category"],
            y=categories["units_on_hand"],
            marker_color=GREEN,
            texttemplate="%{y:,}",
            textposition="inside",
            hovertemplate=(
                "%{x}<br>"
                "Units on hand: %{y:,}"
                "<extra></extra>"
            ),
            showlegend=False
        ),
        row=3,
        col=1
    )

    # Restocking priorities

    fig.add_trace(
        go.Table(
            columnwidth=[105, 140, 65, 75, 55],

            header={
                "values": [
                    "Store",
                    "Product",
                    "On Hand",
                    "Reorder",
                    "Gap"
                ],
                "fill_color": DARK_GREEN,
                "font": {
                    "color": "#FFFFFF",
                    "size": 12
                },
                "align": "left",
                "height": 35
            },

            cells={
                "values": [
                    restock["store_name"],
                    restock["product_name"],
                    restock["on_hand"],
                    restock["reorder_point"],
                    restock["stock_gap"]
                ],
                "fill_color": "#FFFFFF",
                "align": "left",
                "font": {
                    "color": DARK_GREEN,
                    "size": 12
                },
                "height": 35
            }
        ),
        row=3,
        col=3
    )

    snapshot = pd.Timestamp(
        summary["snapshot_date"]
    ).strftime("%b %d, %Y")

    apply_layout(
        fig,
        "Prairie Pantry Grocers | Inventory Performance",
        f"Latest inventory snapshot: {snapshot}"
    )

    fig.update_layout(
        barmode="stack",
        legend={
            "orientation": "h",
            "x": 0,
            "y": -0.08
        }
    )

    fig.update_yaxes(
        title_text="Store-product items",
        rangemode="tozero",
        row=2,
        col=1
    )

    fig.update_yaxes(
        title_text="Restocked units",
        rangemode="tozero",
        row=2,
        col=3
    )

    fig.update_xaxes(
        tickformat="%b %d",
        row=2,
        col=3
    )

    fig.update_yaxes(
        title_text="Units on hand",
        rangemode="tozero",
        row=3,
        col=1
    )

    return fig


# ==================================================
# 8. Export Dashboards
# ==================================================

def export_dashboard(fig, filename):

    html_path = DASHBOARD_DIR / f"{filename}.html"
    png_path = SCREENSHOT_DIR / f"{filename}.png"

    fig.write_html(
        str(html_path),
        include_plotlyjs=True,
        full_html=True
    )

    fig.write_image(
        str(png_path),
        width=1400,
        height=1000,
        scale=2
    )

    print("HTML:", html_path.relative_to(ROOT))
    print("PNG: ", png_path.relative_to(ROOT))


# ==================================================
# 9. Export Validation Evidence
# ==================================================

def export_evidence(sales, inventory, results):

    output = EVIDENCE_DIR / "validation.txt"

    sections = [
        "GROUP 7 - PRAIRIE PANTRY GROCERS",
        "PART 3 - ANALYTICS VALIDATION",
        "=" * 60,
        "",
        "SALES SUMMARY",
        sales["summary"].to_string(index=False),
        "",
        "SALES BY STORE",
        sales["by_store"].to_string(index=False),
        "",
        "WEEKLY SALES",
        sales["weekly"].to_string(index=False),
        "",
        "TOP 5 PRODUCTS",
        sales["top_products"].to_string(index=False),
        "",
        "SALES BY CATEGORY",
        sales["by_category"].to_string(index=False),
        "",
        "INVENTORY SUMMARY",
        inventory["summary"].to_string(index=False),
        "",
        "INVENTORY BY STORE",
        inventory["by_store"].to_string(index=False),
        "",
        "WEEKLY RESTOCKING",
        inventory["weekly"].to_string(index=False),
        "",
        "RESTOCKING PRIORITIES",
        inventory["restock"].to_string(index=False),
        "",
        "INVENTORY BY CATEGORY",
        inventory["by_category"].to_string(index=False),
        "",
        "VALIDATION RESULTS",
        *results,
        "",
        "All analytical validations passed."
    ]

    output.write_text(
        "\n".join(sections),
        encoding="utf-8"
    )

    print("Evidence:", output.relative_to(ROOT))


# ==================================================
# 10. Main Program
# ==================================================

def main():

    print("=" * 60)
    print("Group 7 - Prairie Pantry Grocers")
    print("Part 3 - Analytics and Dashboards")
    print("=" * 60)

    for folder in [
        DASHBOARD_DIR,
        SCREENSHOT_DIR,
        EVIDENCE_DIR
    ]:
        folder.mkdir(
            parents=True,
            exist_ok=True
        )

    engine = get_engine()

    try:

        print("\n[1] Connecting to PostgreSQL...")

        with engine.connect() as conn:

            conn.execute(text("""
                SET TRANSACTION
                ISOLATION LEVEL REPEATABLE READ,
                READ ONLY
            """))

            database = conn.execute(
                text("SELECT current_database()")
            ).scalar()

            print("Database:", database)
            print("Connection successful.")

            print("\n[2] Loading sales data...")

            sales = load_sales_data(conn)

            print(
                sales["summary"].to_string(
                    index=False
                )
            )

            print("\n[3] Loading inventory data...")

            inventory = load_inventory_data(conn)

            print(
                inventory["summary"].to_string(
                    index=False
                )
            )

        print("\n[4] Validating analytical results...")

        results = validate_results(
            sales,
            inventory
        )

        print("\n[5] Creating sales dashboard...")

        sales_fig = create_sales_dashboard(sales)

        export_dashboard(
            sales_fig,
            "sales_dashboard"
        )

        print("\n[6] Creating inventory dashboard...")

        inventory_fig = create_inventory_dashboard(
            inventory
        )

        export_dashboard(
            inventory_fig,
            "inventory_dashboard"
        )

        print("\n[7] Exporting validation evidence...")

        export_evidence(
            sales,
            inventory,
            results
        )

        print("\n" + "=" * 60)
        print("Analytics completed successfully.")
        print("All analytical validations passed.")
        print("Two dashboards created.")
        print("Database data was not modified.")
        print("=" * 60)

    finally:
        engine.dispose()


if __name__ == "__main__":

    try:
        main()

    except Exception as error:
        print("\nAnalytics failed:", error)
        raise SystemExit(1)