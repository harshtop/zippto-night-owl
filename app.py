import json
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Ziptto Night Owl | Business Dashboard", page_icon="🌙", layout="wide")
st.title("🌙 Ziptto Night Owl — Late-night unit economics")
st.caption("Round 2 • Data Analyst (Gen AI) • Night = 00:00–03:59 IST")

DATA = Path(__file__).parent / "data"
def load_csv(name):
    path = DATA / name
    if not path.exists():
        st.error(f"Missing data file: {path}")
        st.stop()
    return pd.read_csv(path)

@st.cache_data
def prepare():
    orders = load_csv("cleaned_all_unique_orders.csv")
    delivered = load_csv("cleaned_delivered_orders.csv")
    cost = load_csv("cost_rider_by_hour.csv")
    stores = load_csv("stores.csv")
    assignment = load_csv("experiment_assignment.csv")

    for df in [orders, delivered]:
        # Cleaning pipeline exports created_at_ist. Fallback supports original exports.
        col = "created_at_ist" if "created_at_ist" in df else "created_at"
        df["created_at_ist"] = pd.to_datetime(df[col], errors="coerce", utc=True).dt.tz_convert("Asia/Kolkata")
    launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
    delivered["hour"] = delivered.created_at_ist.dt.hour
    delivered["night"] = delivered.hour.between(0, 3)
    delivered["week"] = delivered.created_at_ist.dt.strftime("%G-W%V")
    delivered["since_launch"] = delivered.created_at_ist >= launch
    delivered["on_time"] = delivered.delivered_minutes <= delivered.promised_minutes
    delivered["net_revenue"] = .22 * (delivered.gmv - delivered.discount) + delivered.delivery_fee
    delivered = delivered.merge(cost, left_on="hour", right_on="hour", how="left")
    delivered["variable_cm"] = delivered.net_revenue - delivered.rider_cost_per_order - 7
    enabled = stores[stores.night_enabled.astype(str).str.lower().isin(["true","1","yes"])]
    # 56-night window from launch through 22 Nov 2026 inclusive.
    total_night_store_cost = len(enabled) * 56 * 2300
    night_orders = max(int((delivered.since_launch & delivered.night).sum()), 1)
    delivered["cm_after_store_alloc"] = delivered.variable_cm
    delivered.loc[delivered.night & delivered.since_launch, "cm_after_store_alloc"] -= total_night_store_cost / night_orders
    delivered = delivered.merge(assignment[["customer_id","experiment_group"]], on="customer_id", how="left")
    return delivered, orders, stores, assignment, total_night_store_cost

df, all_orders, stores, assignment, fixed_cost = prepare()
cities = sorted(df.city_clean.dropna().unique()) if "city_clean" in df else sorted(df.city.dropna().unique())
city_col = "city_clean" if "city_clean" in df else "city"
df["city_label"] = df[city_col].astype(str)
df["night_day"] = df.night.map({True:"Night (00–04)",False:"Day"})
min_date, max_date = df.created_at_ist.min().date(), df.created_at_ist.max().date()

with st.sidebar:
    st.header("Filters")
    city = st.multiselect("City", sorted(df.city_label.unique()), default=sorted(df.city_label.unique()))
    date_range = st.date_input("Order date range", value=(min_date,max_date), min_value=min_date, max_value=max_date)
    period = st.selectbox("Order time", ["All","Night (00–04)","Day"])
    launch_only = st.checkbox("Since night launch (28 Sep 2026)", value=True)
    groups = sorted(df.experiment_group.dropna().unique()) if "experiment_group" in df else []
    exp = st.multiselect("Experiment group", groups, default=groups)

filtered = df[df.city_label.isin(city)].copy()
if isinstance(date_range, tuple) and len(date_range)==2:
    filtered=filtered[filtered.created_at_ist.dt.date.between(date_range[0],date_range[1])]
if period != "All":
    filtered=filtered[filtered.night_day==period]
if launch_only:
    filtered=filtered[filtered.since_launch]
if "experiment_group" in filtered:
    filtered=filtered[filtered.experiment_group.isin(exp)]

if filtered.empty:
    st.warning("No delivered orders match these filters.")
    st.stop()

night = filtered[filtered.night]
day = filtered[~filtered.night]
def safe_pct(n,d): return 100*n/d if d else 0
k1,k2,k3,k4,k5=st.columns(5)
k1.metric("Delivered orders",f"{len(filtered):,}")
k2.metric("GMV",f"₹{filtered.gmv.sum():,.0f}")
k3.metric("AOV",f"₹{filtered.gmv.mean():,.2f}")
k4.metric("On-time rate",f"{safe_pct(filtered.on_time.sum(),len(filtered)):.1f}%")
k5.metric("Night share",f"{safe_pct(filtered.night.sum(),len(filtered)):.1f}%")

st.subheader("Night vs day")
comp = filtered.groupby("night_day").agg(Orders=("order_id","count"),GMV=("gmv","sum"),AOV=("gmv","mean"),On_time=("on_time","mean"),Variable_CM=("variable_cm","mean"),CM_after_store=("cm_after_store_alloc","mean")).reset_index()
comp["On_time"]*=100
st.dataframe(comp, use_container_width=True, hide_index=True)
left,right=st.columns(2)
with left:
    st.markdown("**Orders by week**")
    weekly=filtered.groupby(["week","night_day"]).size().unstack(fill_value=0)
    st.line_chart(weekly)
with right:
    st.markdown("**GMV by city**")
    city_gmv=filtered.groupby("city_label").gmv.sum().sort_values(ascending=False)
    st.bar_chart(city_gmv)

st.subheader("Contribution margin")
st.caption("Variable CM = 22% × (GMV − discount) + delivery fee − rider cost/hour − ₹7 packaging. Night store cost is allocated across the full post-launch night order base in the reference analysis; filtered results show per-order CM before that fixed-cost allocation unless all launch-period night orders are included.")
margin=filtered.groupby(["city_label","night_day"]).agg(Orders=("order_id","size"),Variable_CM_per_order=("variable_cm","mean"),GMV=("gmv","sum")).reset_index()
st.dataframe(margin, use_container_width=True, hide_index=True)
st.metric("Fixed night-store cost in analysis window",f"₹{fixed_cost:,.0f}",help="16 night-enabled stores × 56 nights × ₹2,300/store/night.")

st.subheader("Experiment: free delivery vs control")
if "experiment_group" in filtered:
    exp_summary=filtered[filtered.night].groupby("experiment_group").agg(Night_orders=("order_id","size"),Unique_customers=("customer_id","nunique")).reset_index()
    all_users=assignment.groupby("experiment_group").customer_id.nunique().rename("Assigned_users")
    exp_summary=exp_summary.merge(all_users,on="experiment_group",how="left")
    exp_summary["Night_orders_per_assigned_user"]=exp_summary.Night_orders/exp_summary.Assigned_users
    st.dataframe(exp_summary,use_container_width=True,hide_index=True)
    st.caption("For a rigorous experiment readout, use all assigned users including zero-order users and compare user-level outcomes; this filtered dashboard table is descriptive.")

st.subheader("Order-level detail")
show_cols=[c for c in ["order_id","created_at_ist","city_label","customer_id","gmv","discount","delivery_fee","night_day","delivered_minutes","promised_minutes","on_time","experiment_group"] if c in filtered]
st.dataframe(filtered[show_cols].sort_values("created_at_ist",ascending=False),use_container_width=True,hide_index=True)
st.download_button("Download filtered orders CSV",filtered[show_cols].to_csv(index=False).encode("utf-8"),"filtered_orders.csv","text/csv")
