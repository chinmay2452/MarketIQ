import os
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="MarketIQ | Analytics", page_icon="📊", layout="wide")

BASE = Path(__file__).parent
DATA = BASE / "data"

@st.cache_data
def load_data():
    sales = pd.read_csv(DATA / "sales.csv")
    purchase = pd.read_csv(DATA / "purchase.csv")
    products = pd.read_csv(DATA / "product_sales.csv")

    sales.columns = [c.strip() for c in sales.columns]
    purchase.columns = [c.strip() for c in purchase.columns]
    products.columns = [c.strip() for c in products.columns]

    sales["TOTAL SALES"] = pd.to_numeric(sales["TOTAL SALES"], errors="coerce")
    purchase["ITEM AMOUNT"] = pd.to_numeric(purchase["ITEM AMOUNT"], errors="coerce")
    sales["DATE"] = pd.to_datetime(sales["DATE"], errors="coerce")
    purchase["ORDER DATE"] = pd.to_datetime(purchase["ORDER DATE"], errors="coerce")
    return sales, purchase, products

sales, purchase, products = load_data()

st.markdown("""
<style>
.block-container {padding-top: 1.7rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background: #111d31; border: 1px solid #263a55; padding: 15px; border-radius: 12px;}
h1, h2, h3 {letter-spacing: -0.4px;}
</style>
""", unsafe_allow_html=True)

st.title("📊 MarketIQ")
st.caption("Sales, Product & Supplier Intelligence | SAS Viya analytics, presented through an interactive dashboard")

with st.sidebar:
    st.header("Dashboard filters")
    valid_dates = sales["DATE"].dropna()
    if not valid_dates.empty:
        min_date, max_date = valid_dates.min().date(), valid_dates.max().date()
        selected_dates = st.date_input("Sales date range", value=(min_date, max_date),
                                       min_value=min_date, max_value=max_date)
        if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
            start, end = pd.Timestamp(selected_dates[0]), pd.Timestamp(selected_dates[1])
            filtered = sales[sales["DATE"].between(start, end)]
        else:
            filtered = sales.copy()
    else:
        filtered = sales.copy()
    types = sorted(filtered["PRODUCT CODE TYPE"].dropna().astype(str).unique())
    selected_types = st.multiselect("Product code type", types, default=types)
    if selected_types:
        filtered = filtered[filtered["PRODUCT CODE TYPE"].astype(str).isin(selected_types)]
    else:
        filtered = filtered.iloc[0:0]

    st.divider()
    st.caption("Data source: CSV exports from SAS Viya")

total_sales = filtered["TOTAL SALES"].sum()
transactions = filtered["ID"].nunique()
avg_sale = filtered["TOTAL SALES"].mean()
unique_products = filtered["PRODUCT  NUMBER"].nunique()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total sales", f"{total_sales:,.2f}")
c2.metric("Transactions", f"{transactions:,}")
c3.metric("Average sale", f"{avg_sale:,.2f}" if pd.notna(avg_sale) else "—")
c4.metric("Unique products", f"{unique_products:,}")

tab1, tab2, tab3, tab4 = st.tabs(["Sales overview", "Product intelligence", "Supplier intelligence", "SAS model results"])

with tab1:
    st.subheader("Sales performance")
    trend = (filtered.dropna(subset=["DATE"])
             .groupby(pd.Grouper(key="DATE", freq="MS"))["TOTAL SALES"].sum()
             .reset_index())
    if not trend.empty:
        st.plotly_chart(px.line(trend, x="DATE", y="TOTAL SALES", markers=True,
                                title="Monthly sales trend"), use_container_width=True)
    else:
        st.info("No valid dates available for the selected filters.")
    left, right = st.columns(2)
    with left:
        by_type = filtered.groupby("PRODUCT CODE TYPE", dropna=False)["TOTAL SALES"].sum().reset_index()
        st.plotly_chart(px.bar(by_type, x="PRODUCT CODE TYPE", y="TOTAL SALES",
                               title="Sales by product code type"), use_container_width=True)
    with right:
        st.plotly_chart(px.histogram(filtered.dropna(subset=["TOTAL SALES"]), x="TOTAL SALES",
                                     nbins=30, title="Sales amount distribution"),
                        use_container_width=True)
    st.subheader("Filtered sales records")
    st.dataframe(filtered[["ID", "DATE", "TOTAL SALES", "PRODUCT  NUMBER",
                           "PRODUCT CODE", "PRODUCT CODE TYPE"]].head(500),
                 use_container_width=True, hide_index=True)

with tab2:
    st.subheader("Product performance")
    product_perf = (filtered.groupby("PRODUCT  NUMBER", dropna=False)
                    .agg(Transactions=("ID", "nunique"), Revenue=("TOTAL SALES", "sum"),
                         Average_Sale=("TOTAL SALES", "mean"))
                    .reset_index().sort_values("Revenue", ascending=False))
    l, r = st.columns(2)
    with l:
        st.plotly_chart(px.bar(product_perf.head(15), x="PRODUCT  NUMBER", y="Revenue",
                               title="Top 15 products by sales"), use_container_width=True)
    with r:
        st.plotly_chart(px.scatter(product_perf, x="Transactions", y="Revenue",
                                   hover_name="PRODUCT  NUMBER",
                                   title="Product transactions vs revenue"), use_container_width=True)
    st.dataframe(product_perf, use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Supplier and purchase overview")
    supplier = (purchase.groupby(["SUPPLIER NAME", "DEPARTMENT"], dropna=False)
                .agg(Purchase_Records=("ID", "nunique"),
                     Recorded_Item_Amount=("ITEM AMOUNT", "sum"))
                .reset_index().sort_values("Recorded_Item_Amount", ascending=False))
    a, b, c = st.columns(3)
    a.metric("Purchase records", f"{purchase['ID'].nunique():,}")
    b.metric("Suppliers", f"{purchase['SUPPLIER NAME'].nunique():,}")
    c.metric("Recorded item amount", f"{purchase['ITEM AMOUNT'].sum():,.2f}")
    st.plotly_chart(px.bar(supplier.head(15), x="SUPPLIER NAME", y="Recorded_Item_Amount",
                           color="DEPARTMENT", title="Recorded item amount by supplier"),
                    use_container_width=True)
    st.dataframe(supplier, use_container_width=True, hide_index=True)
    st.caption("Recorded item amounts are shown as provided in PURCHASE; they are not interpreted as verified supplier costs, profit, or margin.")

with tab4:
    st.subheader("Regression results imported from SAS Viya")
    st.caption("Existing PROC GLMSELECT output for LOG_SALES. These are SAS model results, not a model retrained by this dashboard.")
    m1, m2, m3 = st.columns(3)
    m1.metric("R-Square", "0.0005")
    m2.metric("Adjusted R-Square", "-0.0004")
    m3.metric("Overall model p-value", "0.5497")
    st.markdown("""
    **Model:** `LOG_SALES = YEARS_FROM_START + PRODUCT_CODE_TYPE`

    | Metric | SAS result |
    |---|---:|
    | Root MSE | 0.97754 |
    | Training ASE | 0.95433 |
    | Validation ASE | 0.91762 |
    | Model F-value | 0.60 |
    | Model degrees of freedom | 2 |
    | Error degrees of freedom | 2275 |

    **Interpretation:** The model is not statistically significant at the 5% level (p = 0.5497), and explains approximately 0.05% of the variation in log-sales. The selected predictors provide very little explanatory power.
    """)
    st.info("The previously reported 17.07% within-20% prediction figure was calculated over all 3,246 scored rows, not confirmed as validation-only accuracy.")

st.divider()
st.caption("MarketIQ | Academic analytics project | Data exported from SAS Viya")
