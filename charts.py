"""Chart functions. Each one takes a dataframe and returns a Matplotlib figure."""
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import FuncFormatter

# ---- Change the theme here and every chart changes ----
MAIN = "#1F6F78"
ACCENT = "#E07A5F"
PALETTE = ["#1F6F78", "#E07A5F", "#E9B44C", "#5B8E7D", "#8D6A9F", "#7A8B99"]

sns.set_theme(style="whitegrid", palette=PALETTE)
plt.rcParams.update({"axes.titlesize": 14, "axes.titleweight": "bold",
                     "axes.labelsize": 11, "font.size": 10})


# Friendly names for columns that are hard to understand
LABELS = {"adr": "Price per Night", "lead_time": "Days Booked in Advance",
          "is_canceled": "Booking Outcome", "is_repeated_guest": "Guest Type",
          "total_of_special_requests": "Special Requests",
          "required_car_parking_spaces": "Parking Spaces",
          "previous_bookings_not_canceled": "Past Bookings Kept",
          "previous_cancellations": "Past Cancellations"}


def nice(name):
    if name in LABELS:
        return LABELS[name]
    return name.replace("_", " ").title()


def new_figure(title, xlabel="", ylabel="", size=(7, 4.3)):
    fig, ax = plt.subplots(figsize=size)
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
    return fig, ax


def finish(fig):
    fig.tight_layout()
    return fig


def commas(axis):
    axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))


def top_categories(df, col, n):
    return df[col].value_counts().head(n).index.tolist()


def pie_chart(df, cat):
    counts = df[cat].value_counts()
    if len(counts) > 5:  # small slices are hard to read, so join them
        other = counts.iloc[4:].sum()
        counts = counts.iloc[:4]
        counts["All others"] = other
    fig, ax = new_figure(f"Share of Records by {nice(cat)}")
    wedges, _, _ = ax.pie(counts, autopct=lambda p: f"{p:.1f}%" if p >= 4 else "",
                          startangle=90, counterclock=False, colors=PALETTE,
                          pctdistance=0.7, wedgeprops={"edgecolor": "white"},
                          textprops={"color": "white", "fontweight": "bold"})
    labels = [f"{k} ({v / counts.sum():.1%})" for k, v in counts.items()]
    ax.legend(wedges, labels, title=nice(cat), loc="center left", bbox_to_anchor=(1, 0.5))
    return finish(fig)


def histogram(df, num):
    fig, ax = new_figure(f"Distribution of {nice(num)}")
    sns.histplot(data=df, x=num, bins=30, color=MAIN, ax=ax)
    ax.axvline(df[num].mean(), color=ACCENT, ls="--", label=f"Mean: {df[num].mean():,.1f}")
    ax.set(xlabel=nice(num), ylabel="Number of records")
    commas(ax.yaxis)
    ax.legend()
    return finish(fig)


def line_chart(df, date, num):
    monthly = df.set_index(date)[num].resample("MS").mean()
    fig, ax = new_figure(f"Monthly Average {nice(num)}", "Month", f"Average {nice(num)}")
    ax.plot(monthly.index, monthly.values, marker="o", ms=4, color=MAIN)
    fig.autofmt_xdate()
    return finish(fig)


def bar_chart(df, cat, num):
    data = df[df[cat].isin(top_categories(df, cat, 10))]
    means = data.groupby(cat)[num].mean().sort_values(ascending=False)
    fig, ax = new_figure(f"Average {nice(num)} by {nice(cat)}")
    sns.barplot(x=means.values, y=means.index.astype(str), color=MAIN, ax=ax)
    ax.bar_label(ax.containers[0], fmt="{:,.1f}", padding=3)
    ax.margins(x=0.12)
    ax.set(xlabel=f"Average {nice(num)}", ylabel=nice(cat))
    return finish(fig)


def scatter_plot(df, x, y, hue):
    data = df.sample(min(len(df), 2000), random_state=1)  # too many dots hide the pattern
    order = top_categories(data, hue, 5)
    fig, ax = new_figure(f"{nice(x)} vs {nice(y)}")
    sns.scatterplot(data=data[data[hue].isin(order)], x=x, y=y, hue=hue, hue_order=order,
                    palette=PALETTE[:len(order)], alpha=0.5, s=22, ax=ax)
    ax.set(xlabel=nice(x), ylabel=nice(y))
    ax.legend(title=nice(hue), loc="center left", bbox_to_anchor=(1, 0.5))
    return finish(fig)


def box_plot(df, cat, num):
    order = top_categories(df, cat, 6)
    fig, ax = new_figure(f"{nice(num)} Spread by {nice(cat)}")
    sns.boxplot(data=df[df[cat].isin(order)], x=num, y=cat, order=order, color=MAIN,
                fliersize=2, boxprops={"alpha": 0.7}, ax=ax)
    ax.set(xlabel=nice(num), ylabel=nice(cat))
    return finish(fig)


def heatmap(df, nums):
    corr = df[nums].corr()
    labels = [nice(c) for c in nums]
    size = max(6, 0.75 * len(nums))
    fig, ax = new_figure("Correlation Between Numerical Features", size=(size + 2, size))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="vlag", center=0, vmin=-1, vmax=1,
                linewidths=0.5, annot_kws={"size": 9}, xticklabels=labels,
                yticklabels=labels, cbar_kws={"label": "Correlation"}, ax=ax)
    ax.set(xlabel="Feature", ylabel="Feature")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    return finish(fig)


def area_chart(df, date, cat):
    order = top_categories(df, cat, 5)
    data = df[df[cat].isin(order)]
    table = (data.groupby([data[date].dt.to_period("M"), cat]).size()
             .unstack(fill_value=0)[order])
    full = table.reindex(
        table.index.min() + i for i in range((table.index.max() - table.index.min()).n + 1))
    total = full.fillna(0).cumsum()
    fig, ax = new_figure(f"Cumulative Records by {nice(cat)}", "Month", "Cumulative records")
    ax.stackplot(total.index.to_timestamp(), total.T.values, labels=order,
                 colors=PALETTE, alpha=0.85)
    commas(ax.yaxis)
    ax.legend(title=nice(cat), loc="upper left")
    fig.autofmt_xdate()
    return finish(fig)


def count_plot(df, cat):
    order = top_categories(df, cat, 10)
    fig, ax = new_figure(f"Number of Records by {nice(cat)}")
    sns.countplot(data=df[df[cat].isin(order)], y=cat, order=order, color=MAIN, ax=ax)
    ax.bar_label(ax.containers[0], fmt="{:,.0f}", padding=3)
    ax.margins(x=0.14)
    commas(ax.xaxis)
    ax.set(xlabel="Number of records", ylabel=nice(cat))
    return finish(fig)


def violin_plot(df, cat, num):
    order = top_categories(df, cat, 4)
    fig, ax = new_figure(f"{nice(num)} Density by {nice(cat)}")
    sns.violinplot(data=df[df[cat].isin(order)], x=cat, y=num, order=order, color=MAIN,
                   cut=0, inner="quartile", alpha=0.7, ax=ax)
    ax.set(xlabel=nice(cat), ylabel=nice(num))
    return finish(fig)


def rate_chart(df, cat, flag, value):
    """Percentage of records in each category where column `flag` equals `value`."""
    order = [c for c in top_categories(df, cat, 10) if (df[cat] == c).sum() >= 30]
    order = order or top_categories(df, cat, 10)
    rate = (df[flag] == value).groupby(df[cat]).mean().loc[order].sort_values(ascending=False) * 100
    fig, ax = new_figure(f"{value} Bookings by {nice(cat)}")
    sns.barplot(x=rate.values, y=rate.index.astype(str), color=ACCENT, ax=ax)
    ax.bar_label(ax.containers[0], fmt="{:.1f}%", padding=3)
    ax.margins(x=0.14)
    ax.set(xlabel=f"{value} (% of bookings)", ylabel=nice(cat))
    return finish(fig)


def bubble_chart(df, cat, x, y):
    """One bubble per category: average x, average y, size = number of records."""
    data = df[df[cat].isin(top_categories(df, cat, 6))]
    table = data.groupby(cat).agg(x=(x, "mean"), y=(y, "mean"), n=(y, "size"))
    table = table.sort_values("n", ascending=False)
    fig, ax = new_figure(f"{nice(cat)}: {nice(x)} vs {nice(y)}",
                         f"Average {nice(x)}", f"Average {nice(y)}")
    for color, (name, row) in zip(PALETTE, table.iterrows()):
        ax.scatter(row["x"], row["y"], s=60 + 1400 * row["n"] / table["n"].max(),
                   color=color, alpha=0.7, edgecolor="white")
        ax.scatter([], [], s=60, color=color, label=f"{name} ({row['n']:,.0f})")
    ax.margins(0.25)
    ax.legend(title=f"{nice(cat)} (records)", loc="center left", bbox_to_anchor=(1, 0.5))
    return finish(fig)


def funnel_chart(steps):
    """steps: list of (label, count) from the widest stage to the narrowest."""
    top = max(steps[0][1], 1)
    fig, ax = new_figure("From Booking to Completed Stay", "Number of bookings (bars are centered)",
                         "Stage")
    for i, (label, n) in enumerate(steps):
        ax.barh(i, n, left=(top - n) / 2, color=PALETTE[i], height=0.7)
        ax.text(top / 2, i, f"{n:,}  ({n / top:.0%})", ha="center", va="center",
                color="white" if n / top > 0.3 else "black", fontweight="bold")
    ax.set_yticks(range(len(steps)), [s[0] for s in steps])
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.grid(False)
    return finish(fig)
