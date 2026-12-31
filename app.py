"""Main dashboard. Run with: streamlit run app.py"""
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import charts
import filters
from charts import nice

# ---------------- SETTINGS: change these for your own dataset ----------------
TITLE = "Hotel Bookings Dashboard"
AUTHOR = "By Abdul Naafay, BSES Section B"
DESCRIPTION = ("Bookings at one city hotel and one resort hotel in Portugal, July 2015 to August 2017. "
               "See who books, what they pay and who cancels. The sidebar filters update every chart.")
# Write your own findings here, one per line in quotes. They appear under the KPI cards.
MY_INSIGHTS = [
]
# Column shown first in each menu. If a name is not in your data, the first column is used.
DEFAULT_DATE = "arrival_date"
DEFAULT_CATEGORY = "market_segment"
DEFAULT_GROUP = "hotel"
DEFAULT_NUMBER = "adr"
DEFAULT_SECOND_NUMBER = "lead_time"
# -----------------------------------------------------------------------------

st.set_page_config(page_title=TITLE, page_icon="🏨", layout="wide")
st.markdown("""<style>
[data-testid="stMetric"] {background:#fff; border:1px solid #DDE5E6; border-left:5px solid #1F6F78;
  border-radius:8px; padding:14px 16px;}
[data-testid="stMetricValue"] {font-size:1.7rem;}
.block-container {padding-top:3rem;}
</style>""", unsafe_allow_html=True)


@st.cache_data
def get_data(path):
    return filters.clean_data(pd.read_csv(path))


def pick(label, options, default, key):
    """Dropdown that starts on the default column when it exists."""
    index = options.index(default) if default in options else 0
    return st.selectbox(label, options, index=index, format_func=nice, key=key)


def show(fig, note):
    """Draw one chart in a white card with a short reading tip."""
    with st.container(border=True):
        st.pyplot(fig)
        st.caption(note)
    plt.close(fig)


path = filters.find_dataset()
if path is None:
    st.error("No CSV found. Put your dataset inside the data/ folder and refresh.")
    st.stop()

df, report = get_data(str(path))
dates, numbers, categories, text = filters.column_types(df)
if len(numbers) < 2 or not categories:
    st.error("This dataset needs at least 2 numerical columns and 1 categorical column.")
    st.stop()

# ---------------- SIDEBAR FILTERS ----------------
# Every widget key contains this number. Reset increases it, so all widgets start fresh.
st.session_state.setdefault("version", 0)
v = st.session_state.version


def reset_filters():
    st.session_state.version += 1


with st.sidebar:
    st.header("Filters")
    st.button("Reset all filters", on_click=reset_filters, width="stretch")

    date_col = date_range = None
    if dates:
        date_col = DEFAULT_DATE if DEFAULT_DATE in dates else dates[0]
        low, high = df[date_col].min().date(), df[date_col].max().date()
        date_range = st.date_input(f"{nice(date_col)} range", (low, high),
                                   min_value=low, max_value=high, key=f"date_{v}")

    cat_col = pick("Category column", categories, DEFAULT_GROUP, f"catcol_{v}")
    cat_value = st.selectbox(f"Choose {nice(cat_col)}",
                             ["All"] + sorted(df[cat_col].unique()), key=f"cat_{cat_col}_{v}")

    multi_col = pick("Multi-select column", categories, DEFAULT_CATEGORY, f"multicol_{v}")
    multi_values = st.multiselect(f"Choose one or more {nice(multi_col)}",
                                  sorted(df[multi_col].unique()), key=f"multi_{multi_col}_{v}")

    num_col = pick("Numerical column", numbers, DEFAULT_NUMBER, f"numcol_{v}")
    low, high = float(df[num_col].min()), float(df[num_col].max())
    num_range = None
    if low < high:
        num_range = st.slider(f"{nice(num_col)} range", low, high, (low, high),
                              key=f"num_{num_col}_{v}")

    search = st.text_input("Search keyword", placeholder="e.g. a country code",
                           key=f"search_{v}")

data = filters.apply_filters(df, date_col, date_range, cat_col, cat_value, multi_col,
                             multi_values, num_col, num_range, search, text)

# ---------------- HEADER AND KPI CARDS ----------------
st.title(TITLE)
st.caption(AUTHOR)
st.write(DESCRIPTION)
if data.empty:
    st.warning("No records match these filters. Change a filter or press Reset.")
    st.stop()

main = DEFAULT_NUMBER if DEFAULT_NUMBER in numbers else numbers[0]
second = DEFAULT_SECOND_NUMBER if DEFAULT_SECOND_NUMBER in numbers else numbers[1]
kpis = [("Total records", f"{len(data):,}"),
        (f"Average {nice(main)}", f"{data[main].mean():,.1f}"),
        (f"Highest {nice(main)}", f"{data[main].max():,.1f}"),
        (f"Lowest {nice(main)}", f"{data[main].min():,.1f}"),
        (f"Average {nice(second)}", f"{data[second].mean():,.1f}")]
has_outcome = "is_canceled" in data.columns
if has_outcome:
    kpis.append(("Cancellation rate", f"{(data['is_canceled'] == 'Canceled').mean():.1%}"))
if date_col:
    by_month = data[date_col].dt.to_period("M").value_counts().sort_index()
    kpis.append(("Busiest month", by_month.idxmax().strftime("%b %Y")))
    kpis.append(("Quietest month", by_month.idxmin().strftime("%b %Y")))
for start in range(0, len(kpis), 4):
    for column, (label, value) in zip(st.columns(4), kpis[start:start + 4]):
        column.metric(label, value)

if MY_INSIGHTS:
    st.header("Main insights (full dataset)")
    st.markdown("\n".join(f"- {line}" for line in MY_INSIGHTS))

# ---------------- CHART COLUMN CHOICES ----------------
with st.expander("Choose which columns the charts use"):
    a, b, c, d = st.columns(4)
    with a:
        cat = pick("Main category", categories, DEFAULT_CATEGORY, "c_cat")
    with b:
        group = pick("Group", categories, DEFAULT_GROUP, "c_group")
    with c:
        num = pick("Main number", numbers, DEFAULT_NUMBER, "c_num")
    with d:
        others = [n for n in numbers if n != num]
        num2 = pick("Second number", others, DEFAULT_SECOND_NUMBER, "c_num2")

# ---------------- CHARTS (all use the filtered `data`) ----------------
st.header("Who is booking?")
left, right = st.columns(2)
with left:
    show(charts.pie_chart(data, group), "Each slice is a share of the filtered records.")
with right:
    show(charts.count_plot(data, cat), "A longer bar means more records.")

if date_col:
    st.header("How does it change over time?")
    left, right = st.columns(2)
    with left:
        show(charts.line_chart(data, date_col, num), "Each point is the average for one month.")
    with right:
        show(charts.area_chart(data, date_col, group),
             "A running total: a steeper slope means a busier month.")

st.header(f"How does {nice(num)} vary?")
left, right = st.columns(2)
with left:
    show(charts.histogram(data, num), "Taller bars are more common values.")
    show(charts.box_plot(data, cat, num),
         "Line = median, box = middle half of the records, dots = outliers.")
with right:
    show(charts.bar_chart(data, cat, num), "Averages for the most common categories.")
    show(charts.violin_plot(data, group, num),
         "Wider parts hold more records. Dashed line = median, dotted lines = quartiles.")

if has_outcome and "reservation_status" in data.columns:
    st.header("Who cancels?")
    left, right = st.columns(2)
    with left:
        show(charts.rate_chart(data, cat, "is_canceled", "Canceled"),
             "Includes no-shows. Very small groups (under 30 bookings) are hidden.")
    with right:
        status = data["reservation_status"]
        show(charts.funnel_chart([
            ("Booked", len(data)),
            ("Not canceled", int((status != "Canceled").sum())),
            ("Guest stayed", int((status == "Check-Out").sum()))]),
            "The gap between the last two bars is guests who never arrived.")

st.header("How are the numbers related?")
left, right = st.columns(2)
with left:
    show(charts.scatter_plot(data, num2, num, group),
         "Each dot is one record (a random sample of up to 2,000).")
with right:
    show(charts.bubble_chart(data, cat, num2, num), "Bigger bubble = more records.")
_, middle, _ = st.columns([1, 6, 1])
with middle:
    # The two chosen numbers always come first, then others up to 10 columns
    show(charts.heatmap(data, list(dict.fromkeys([num, num2] + numbers))[:10]),
         "+1 = rise together, -1 = move in opposite directions, 0 = no straight-line link.")

# ---------------- DATA ----------------
st.header("The data")
st.download_button("Download filtered data (CSV)", lambda: data.to_csv(index=False).encode(),
                   file_name="filtered_data.csv", mime="text/csv")
with st.expander("Filtered data (first 500 rows)"):
    st.dataframe(data.head(500))
with st.expander("Data cleaning report"):
    st.table(pd.DataFrame({"Step": report.keys(), "Result": [str(x) for x in report.values()]}))
