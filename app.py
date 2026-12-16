import pandas as pd
import streamlit as st
import ai
REQUIRED = ["order_id", "restaurant", "cuisine", "delivery_minutes",
            "food_rating", "delivery_rating", "comment"]

st.set_page_config(page_title="Food Delivery Rating Analyzer", layout="wide")
st.title("Food Delivery Rating Analyzer")

# 1. Upload the file
file = st.file_uploader("Upload delivery_ratings.csv", type="csv")
if file is None:
    st.info("Upload a CSV file to begin.")
    st.stop()

# 2. Check that the file is valid
try:
    df = pd.read_csv(file)
except pd.errors.EmptyDataError:
    st.error("This file is empty. Please upload a CSV with order data.")
    st.stop()
except Exception as e:
    st.error(f"Could not read this file as a CSV: {e}")
    st.stop()

df.columns = df.columns.str.strip()
missing = [c for c in REQUIRED if c not in df.columns]
if missing:
    st.error("Wrong file. Missing columns: " + ", ".join(missing))
    st.stop()
if df.empty:
    st.error("This file has column names but no orders.")
    st.stop()

for col in ["delivery_minutes", "food_rating", "delivery_rating"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")
    if df[col].isna().any():
        st.error(f"Column '{col}' has blank or non-numeric values. Please fix the file.")
        st.stop()

for col in ["food_rating", "delivery_rating"]:
    if not df[col].isin([1, 2, 3, 4, 5]).all():
        st.error(f"Column '{col}' must contain only whole numbers from 1 to 5.")
        st.stop()

df["comment"] = df["comment"].fillna("").astype(str)

st.subheader("Data preview")
st.dataframe(df, hide_index=True)

# 3. Find low-rated orders
low = df[(df["food_rating"] <= 2) | (df["delivery_rating"] <= 2)]

c1, c2, c3 = st.columns(3)
c1.metric("Total orders", len(df))
c2.metric("Low-rated orders", len(low))
c3.metric("Low-rated %", f"{len(low) / len(df):.1%}")

# 4. Averages for each restaurant
st.subheader("Average ratings per restaurant")
summary = (df.groupby("restaurant")
             .agg(orders=("order_id", "count"),
                  avg_food=("food_rating", "mean"),
                  avg_delivery=("delivery_rating", "mean"),
                  avg_minutes=("delivery_minutes", "mean"))
             .round(2))
st.dataframe(summary)

# 5. Do late deliveries get worse ratings?
st.subheader("Delivery time vs delivery rating")
if df["delivery_minutes"].nunique() > 1 and df["delivery_rating"].nunique() > 1:
    corr = df["delivery_minutes"].corr(df["delivery_rating"])
    st.metric("Correlation", f"{corr:.2f}")
    st.caption("Near -1: longer deliveries go with lower ratings. "
               "Near 0: little linear link. Near +1: longer deliveries go with higher ratings.")
else:
    st.info("Not enough variation in the data to calculate a correlation.")

bands = pd.cut(df["delivery_minutes"], [0, 30, 45, 60, float("inf")],
               labels=["0-30 min", "31-45 min", "46-60 min", "60+ min"], include_lowest=True)
by_time = (df.groupby(bands, observed=True)
             .agg(orders=("order_id", "count"), avg_delivery_rating=("delivery_rating", "mean"))
             .round(2))
by_time.index.name = "delivery time"
st.dataframe(by_time)

# 6. AI analysis
st.divider()
st.header("AI analysis")

if st.session_state.get("file_id") != getattr(file, "file_id", None):
    st.session_state.pop("results", None)
    st.session_state["file_id"] = getattr(file, "file_id", None)

if low.empty:
    st.success("No low-rated orders, so there is nothing to analyze.")
    st.stop()

if st.button("Analyze complaints with AI", type="primary"):
    try:
        with st.spinner("Reading the complaints..."):
            labelled = low.copy()
            labelled["category"] = ai.classify(low)
            st.session_state["results"] = {
                "labelled": labelled,
                "advice": ai.advice(labelled),
                "replies": ai.replies(low),
            }
    except Exception as e:
        st.error(f"AI analysis failed: {e}")

results = st.session_state.get("results")
if results:
    st.subheader("Complaints by category")
    st.dataframe(results["labelled"]["category"].value_counts())
    st.dataframe(results["labelled"][["order_id", "comment", "category"]], hide_index=True)

    st.subheader("What to improve")
    st.markdown(results["advice"])

    st.subheader("Suggested replies to the worst reviews")
    for row in results["replies"].itertuples():
        with st.container(border=True):
            st.markdown(f"**{row.order_id}**: {row.comment}")
            st.write(row.reply)
            
# 7. Chart and downloads
if results:
    import plotly.express as px

    st.subheader("Complaints chart")
    counts = results["labelled"]["category"].value_counts().reset_index()
    fig = px.bar(counts, x="category", y="count", text="count",
                 labels={"category": "Problem", "count": "Number of orders"})
    st.plotly_chart(fig)

    st.subheader("Download results")
    report = "WHAT TO IMPROVE\n\n" + results["advice"] + "\n\nSUGGESTED REPLIES\n"
    for row in results["replies"].itertuples():
        report += f"\n{row.order_id}\nCustomer: {row.comment}\nReply: {row.reply}\n"

    d1, d2 = st.columns(2)
    d1.download_button("Download advice and replies (.txt)", report,
                       file_name="advice_and_replies.txt", on_click="ignore")
    d2.download_button("Download labelled complaints (.csv)",
                       results["labelled"].to_csv(index=False),
                       file_name="labelled_complaints.csv", mime="text/csv", on_click="ignore")
