"""
Atlantic Recording Corporation
Audience Sensitivity, Content Compliance & Format Preference Analysis
France Top 50 Playlist — Streamlit Dashboard
"""

import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# ----------------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Atlantic | France Top 50 Content Compliance",
    page_icon="🇫🇷",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY = "#14213D"
GOLD = "#C9A227"
RED = "#B23A48"
TEAL = "#2A9D8F"
GREY = "#6C757D"

st.markdown(
    """
    <style>
    .main {background-color: #FAFAFA;}
    .stMetric {background-color: white; padding: 12px; border-radius: 10px;
               box-shadow: 0 1px 3px rgba(0,0,0,0.08);}
    h1, h2, h3 {color: #14213D;}
    .block-container {padding-top: 1.5rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# DATA LOADING & CLEANING
# ----------------------------------------------------------------------------
@st.cache_data
def load_data(path="Atlantic_France.csv"):
    df = pd.read_csv(path)

    # Validation & preparation -----------------------------------------
    df = df.drop_duplicates()
    df = df.dropna(subset=["song"])
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df = df.dropna(subset=["date"])

    df["album_type"] = df["album_type"].astype(str).str.strip().str.lower()
    df.loc[df["album_type"] == "compilation", "album_type"] = "album"
    df = df[df["album_type"].isin(["single", "album"])]

    df["is_explicit"] = df["is_explicit"].astype(bool)

    df["duration_min"] = df["duration_ms"] / 60000
    df = df[df["duration_ms"] > 0]

    def dur_bucket(m):
        if m < 2.5:
            return "Short (<2.5 min)"
        elif m <= 4:
            return "Medium (2.5-4 min)"
        else:
            return "Long (>4 min)"

    df["duration_bucket"] = df["duration_min"].apply(dur_bucket)

    def size_bucket(n):
        if n <= 1:
            return "Single (1)"
        elif n <= 6:
            return "EP (2-6)"
        elif n <= 14:
            return "Standard Album (7-14)"
        else:
            return "Deluxe / Large (15+)"

    df["album_size_bucket"] = df["total_tracks"].apply(size_bucket)

    df["rank_tier"] = pd.cut(
        df["position"], bins=[0, 10, 25, 50],
        labels=["Top 10", "Top 25", "Top 50"], include_lowest=True
    )
    return df


df_raw = load_data()

# ----------------------------------------------------------------------------
# SIDEBAR — USER CAPABILITIES / FILTERS
# ----------------------------------------------------------------------------
st.sidebar.image(
    "https://upload.wikimedia.org/wikipedia/commons/thumb/9/92/Flag_of_France.svg/320px-Flag_of_France.svg.png",
    width=60,
)
st.sidebar.title("Atlantic Recording Corp.")
st.sidebar.caption("France Top 50 — Content Compliance Dashboard")
st.sidebar.markdown("---")

min_date, max_date = df_raw["date"].min().date(), df_raw["date"].max().date()
date_range = st.sidebar.date_input(
    "📅 Date Range Selector",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

rank_tier = st.sidebar.radio(
    "🏆 Rank Tier Filter", options=["Top 10", "Top 25", "Top 50"], index=2
)

explicit_toggle = st.sidebar.selectbox(
    "🔞 Explicit Content Toggle",
    options=["All Tracks", "Explicit Only", "Clean Only"],
    index=0,
)

album_type_filter = st.sidebar.multiselect(
    "💿 Album Type Filter",
    options=["single", "album"],
    default=["single", "album"],
    format_func=lambda x: x.capitalize(),
)

st.sidebar.markdown("---")
st.sidebar.caption(
    f"Dataset window: **{min_date} → {max_date}**  \n"
    f"{df_raw['date'].nunique()} daily snapshots · {df_raw['song'].nunique()} unique songs"
)

# ----------------------------------------------------------------------------
# APPLY FILTERS
# ----------------------------------------------------------------------------
mask = (
    (df_raw["date"].dt.date >= start_date)
    & (df_raw["date"].dt.date <= end_date)
)
df = df_raw[mask]

tier_cutoff = {"Top 10": 10, "Top 25": 25, "Top 50": 50}[rank_tier]
df = df[df["position"] <= tier_cutoff]

if explicit_toggle == "Explicit Only":
    df = df[df["is_explicit"] == True]
elif explicit_toggle == "Clean Only":
    df = df[df["is_explicit"] == False]

if album_type_filter:
    df = df[df["album_type"].isin(album_type_filter)]
else:
    st.sidebar.warning("Select at least one album type to see results.")

# ----------------------------------------------------------------------------
# HEADER
# ----------------------------------------------------------------------------
st.title("🇫🇷 France Top 50 — Content Compliance & Format Intelligence")
st.markdown(
    "Audience Sensitivity, Content Compliance & Format Preference Analysis "
    "for **Atlantic Recording Corporation** · Unified Mentor Project"
)
st.markdown("---")

if df.empty:
    st.warning("No data matches the current filter selection. Please broaden your filters.")
    st.stop()

# ----------------------------------------------------------------------------
# KPI ROW
# ----------------------------------------------------------------------------
explicit_share = df["is_explicit"].mean() * 100
clean_share = 100 - explicit_share
clean_dom_ratio = clean_share / explicit_share if explicit_share > 0 else np.nan
single_share = (df["album_type"] == "single").mean() * 100
album_share = 100 - single_share
single_album_ratio = single_share / album_share if album_share > 0 else np.nan
avg_duration = df["duration_min"].mean()
album_size_impact = df["total_tracks"].corr(df["popularity"]) * 100 if df["album_type"].nunique() else np.nan
df["rank_weight"] = (51 - df["position"]) / 50
content_acceptance = df["rank_weight"].mean() * 100

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Explicit Content Share", f"{explicit_share:.1f}%")
k2.metric("Clean Dominance Ratio", f"{clean_dom_ratio:.2f}x" if not np.isnan(clean_dom_ratio) else "N/A")
k3.metric("Single : Album Ratio", f"{single_album_ratio:.2f}" if not np.isnan(single_album_ratio) else "N/A")
k4.metric("Avg. Song Duration", f"{avg_duration:.2f} min")
k5.metric("Album Size Impact Index", f"{album_size_impact:.1f}")
k6.metric("Content Acceptance Score", f"{content_acceptance:.1f}")

st.markdown("---")

# ----------------------------------------------------------------------------
# TABS = CORE MODULES
# ----------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "🔞 Explicit vs Clean",
        "💿 Format Distribution",
        "⏱️ Duration Histograms",
        "🏆 Rank-Tier Comparison",
        "📋 Compliance Summary",
    ]
)

# ---- TAB 1: Explicit vs Clean --------------------------------------------
with tab1:
    st.subheader("Explicit vs. Clean Content Analysis")
    c1, c2 = st.columns([1, 1.3])

    with c1:
        share_df = df["is_explicit"].map({True: "Explicit", False: "Clean"}).value_counts().reset_index()
        share_df.columns = ["Content Type", "Entries"]
        fig = px.pie(
            share_df, names="Content Type", values="Entries",
            color="Content Type",
            color_discrete_map={"Explicit": RED, "Clean": TEAL},
            hole=0.45, title="Explicit vs Clean Share",
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        rw = df.groupby("rank_tier", observed=True)["is_explicit"].mean().mul(100).reset_index()
        rw.columns = ["Rank Tier", "% Explicit"]
        fig2 = px.bar(
            rw, x="Rank Tier", y="% Explicit", color="Rank Tier",
            color_discrete_sequence=[NAVY, GOLD, RED],
            title="Explicit Share by Rank Tier (within current filter)",
            text_auto=".1f",
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("##### Popularity: Explicit vs Clean")
    fig3 = px.box(
        df, x=df["is_explicit"].map({True: "Explicit", False: "Clean"}), y="popularity",
        color=df["is_explicit"].map({True: "Explicit", False: "Clean"}),
        color_discrete_map={"Explicit": RED, "Clean": TEAL},
        labels={"x": "Content Type", "popularity": "Popularity Score"},
        title="Popularity Distribution by Content Type",
    )
    fig3.update_layout(showlegend=False, xaxis_title="Content Type")
    st.plotly_chart(fig3, use_container_width=True)

    pop_compare = df.groupby("is_explicit")["popularity"].mean()
    if True in pop_compare.index and False in pop_compare.index:
        diff = pop_compare[False] - pop_compare[True]
        direction = "higher" if diff > 0 else "lower"
        st.info(
            f"Clean tracks average **{pop_compare[False]:.1f}** popularity vs. "
            f"**{pop_compare[True]:.1f}** for explicit tracks — clean content runs "
            f"**{abs(diff):.1f} pts {direction}** in this selection."
        )

# ---- TAB 2: Format Distribution -------------------------------------------
with tab2:
    st.subheader("Release Format Preference Analysis")
    c1, c2 = st.columns(2)

    with c1:
        fmt_df = df["album_type"].value_counts(normalize=True).mul(100).reset_index()
        fmt_df.columns = ["Format", "Share (%)"]
        fig4 = px.bar(
            fmt_df, x="Format", y="Share (%)", color="Format",
            color_discrete_map={"single": NAVY, "album": GOLD},
            title="Single vs Album Track Share", text_auto=".1f",
        )
        st.plotly_chart(fig4, use_container_width=True)

    with c2:
        pop_fmt = df.groupby("album_type")["popularity"].mean().reset_index()
        pop_fmt.columns = ["Format", "Avg Popularity"]
        fig5 = px.bar(
            pop_fmt, x="Format", y="Avg Popularity", color="Format",
            color_discrete_map={"single": NAVY, "album": GOLD},
            title="Average Popularity by Format", text_auto=".1f",
        )
        st.plotly_chart(fig5, use_container_width=True)

    st.markdown("##### Format Share Across Rank Tiers")
    tier_fmt = (
        df_raw[mask]
        .groupby("rank_tier", observed=True)["album_type"]
        .value_counts(normalize=True)
        .mul(100)
        .rename("pct")
        .reset_index()
    )
    fig6 = px.bar(
        tier_fmt, x="rank_tier", y="pct", color="album_type", barmode="stack",
        color_discrete_map={"single": NAVY, "album": GOLD},
        labels={"rank_tier": "Rank Tier", "pct": "Share (%)", "album_type": "Format"},
        title="Format Composition by Rank Tier (Top 10 / 25 / 50 — full dataset)",
    )
    st.plotly_chart(fig6, use_container_width=True)

    st.markdown("##### Album Structure Impact")
    order = ["Single (1)", "EP (2-6)", "Standard Album (7-14)", "Deluxe / Large (15+)"]
    size_df = df.groupby("album_size_bucket", observed=True).agg(
        Entries=("song", "count"), Avg_Popularity=("popularity", "mean")
    ).reindex(order).dropna().reset_index()
    fig7 = go.Figure()
    fig7.add_bar(x=size_df["album_size_bucket"], y=size_df["Entries"], name="Chart Entries", marker_color=GREY, opacity=0.6, yaxis="y1")
    fig7.add_trace(go.Scatter(x=size_df["album_size_bucket"], y=size_df["Avg_Popularity"], name="Avg Popularity", marker_color=RED, yaxis="y2", mode="lines+markers"))
    fig7.update_layout(
        title="Album Size Distribution vs. Average Track Popularity",
        yaxis=dict(title="Chart Entries"),
        yaxis2=dict(title="Avg Popularity", overlaying="y", side="right"),
        legend=dict(orientation="h", y=1.15),
    )
    st.plotly_chart(fig7, use_container_width=True)
    corr = df["total_tracks"].corr(df["popularity"])
    dilution = "dilutes" if corr < 0 else "strengthens"
    st.info(
        f"Correlation between album size (total tracks) and popularity is **{corr:.2f}** — "
        f"larger albums tend to **{dilution}** individual track performance in this selection."
    )

# ---- TAB 3: Duration Histograms --------------------------------------------
with tab3:
    st.subheader("Song Duration Preference Analysis")
    c1, c2 = st.columns([1.3, 1])

    with c1:
        fig8 = px.histogram(
            df, x="duration_min", nbins=40, color_discrete_sequence=[NAVY],
            title="Song Duration Distribution (minutes)",
            labels={"duration_min": "Duration (minutes)"},
        )
        fig8.add_vline(x=df["duration_min"].mean(), line_dash="dash", line_color=GOLD,
                        annotation_text=f"Mean = {df['duration_min'].mean():.2f} min")
        st.plotly_chart(fig8, use_container_width=True)

    with c2:
        db = df["duration_bucket"].value_counts(normalize=True).mul(100).reindex(
            ["Short (<2.5 min)", "Medium (2.5-4 min)", "Long (>4 min)"]
        ).dropna().reset_index()
        db.columns = ["Bucket", "Share (%)"]
        fig9 = px.bar(
            db, x="Bucket", y="Share (%)", color="Bucket",
            color_discrete_sequence=[TEAL, NAVY, GOLD],
            title="Duration Bucket Share", text_auto=".1f",
        )
        fig9.update_layout(showlegend=False)
        st.plotly_chart(fig9, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        dur_pop = df.groupby("duration_bucket", observed=True)["popularity"].mean().reindex(
            ["Short (<2.5 min)", "Medium (2.5-4 min)", "Long (>4 min)"]
        ).dropna().reset_index()
        dur_pop.columns = ["Bucket", "Avg Popularity"]
        fig10 = px.bar(dur_pop, x="Bucket", y="Avg Popularity", color="Bucket",
                        color_discrete_sequence=[TEAL, NAVY, GOLD], text_auto=".1f",
                        title="Popularity by Duration Bucket")
        fig10.update_layout(showlegend=False)
        st.plotly_chart(fig10, use_container_width=True)

    with c4:
        fig11 = px.scatter(
            df.sample(min(3000, len(df)), random_state=1), x="duration_min", y="position",
            opacity=0.25, color_discrete_sequence=[NAVY],
            title="Duration vs Chart Position (sampled)",
            labels={"duration_min": "Duration (min)", "position": "Position"},
            trendline="ols", trendline_color_override=RED,
        )
        fig11.update_yaxes(autorange="reversed")
        st.plotly_chart(fig11, use_container_width=True)

    corr_pop = df["duration_min"].corr(df["popularity"])
    corr_pos = df["duration_min"].corr(df["position"])
    st.info(
        f"Duration correlates **{corr_pop:.2f}** with popularity and **{corr_pos:.2f}** with chart "
        f"position — duration alone shows a weak relationship with chart performance in this selection, "
        f"reinforcing that the ~2.5–4 minute band is a structural market norm rather than a performance lever."
    )

# ---- TAB 4: Rank-Tier Comparison -------------------------------------------
with tab4:
    st.subheader("Rank-Tier Content Attribute Comparison")
    rows = []
    for label, cutoff in [("Top 10", 10), ("Top 25", 25), ("Top 50", 50)]:
        td = df_raw[mask]
        td = td[td["position"] <= cutoff]
        rows.append({
            "Rank Tier": label,
            "Explicit %": round(td["is_explicit"].mean() * 100, 2),
            "Single %": round((td["album_type"] == "single").mean() * 100, 2),
            "Album %": round((td["album_type"] == "album").mean() * 100, 2),
            "Avg Duration (min)": round(td["duration_min"].mean(), 2),
            "Avg Total Tracks": round(td["total_tracks"].mean(), 2),
            "Avg Popularity": round(td["popularity"].mean(), 2),
        })
    tier_table = pd.DataFrame(rows)
    st.dataframe(tier_table, use_container_width=True, hide_index=True)

    fig12 = px.bar(
        tier_table.melt(id_vars="Rank Tier", value_vars=["Explicit %", "Single %"]),
        x="Rank Tier", y="value", color="variable", barmode="group",
        color_discrete_sequence=[RED, GOLD],
        labels={"value": "%", "variable": "Attribute"},
        title="Explicit % and Single % across Rank Tiers",
    )
    st.plotly_chart(fig12, use_container_width=True)

    st.markdown("##### Preferred Content Profile — France Top 10")
    top10 = tier_table.iloc[0]
    st.success(
        f"France's Top 10 skews toward **{top10['Explicit %']:.0f}% explicit** content, "
        f"a near-even **{top10['Single %']:.0f}% single / {top10['Album %']:.0f}% album** split, "
        f"and an average duration of **{top10['Avg Duration (min)']:.2f} minutes** — "
        f"the highest explicit concentration of any tier, sitting above the Top 25 and Top 50 averages."
    )

# ---- TAB 5: Compliance Summary Panel --------------------------------------
with tab5:
    st.subheader("Content Compliance Summary Panel")

    total_entries = len(df)
    total_songs = df["song"].nunique()
    total_artists = df["artist"].nunique()

    st.markdown("##### Current Selection Overview")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Chart Entries in View", f"{total_entries:,}")
    m2.metric("Unique Songs", f"{total_songs:,}")
    m3.metric("Unique Artists", f"{total_artists:,}")
    m4.metric("Days Covered", f"{df['date'].nunique():,}")

    st.markdown("##### Compliance Risk Flags")
    risk_note = []
    if explicit_share > 50:
        risk_note.append(
            f"🔴 **Explicit majority**: {explicit_share:.1f}% of entries in this selection are explicit — "
            "above the clean-content threshold typically preferred for family/mainstream playlist pitching."
        )
    else:
        risk_note.append(
            f"🟢 **Clean majority**: {clean_share:.1f}% of entries are clean — favorable for broad "
            "playlist and radio placement."
        )
    if album_size_impact < 0:
        risk_note.append(
            f"🟡 **Album dilution signal**: Album size correlates negatively with popularity "
            f"(index {album_size_impact:.1f}) — larger track counts are associated with lower average "
            "per-track popularity, suggesting oversized tracklists may dilute individual song visibility."
        )
    else:
        risk_note.append(
            f"🟢 **Album concentration signal**: Larger albums are associated with *higher* per-track "
            f"popularity (index {album_size_impact:.1f}) in this selection."
        )
    for r in risk_note:
        st.markdown(r)

    st.markdown("##### Top Artists by Chart Presence (current selection)")
    top_art = df["artist"].value_counts().head(10).reset_index()
    top_art.columns = ["Artist", "Chart Appearances"]
    fig13 = px.bar(top_art, x="Chart Appearances", y="Artist", orientation="h",
                    color_discrete_sequence=[NAVY], title="Top 10 Artists by Appearances")
    fig13.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig13, use_container_width=True)

    st.markdown("##### Recommendations for Atlantic")
    st.markdown(
        """
- **Release format**: album-type tracks make up a larger share of the full Top 50 than the Top 10,
  where singles slightly lead — prioritize strong single-first pushes for peak-chart pitching, then
  let album cuts sustain lower-tier chart presence.
- **Explicit-content risk**: explicit tracks are common in France's Top 10 but average *lower* popularity
  than clean tracks overall — pair explicit lead singles with a clean/radio-edit companion version to
  widen playlist eligibility.
- **Duration**: keep masters in the 2.5–4 minute band; it is the overwhelming market norm and shows
  no meaningful popularity penalty at shorter or longer runtimes.
- **Album sizing**: avoid oversized tracklists (15+ tracks) for lead-single strategy — they show the
  weakest average per-track popularity, consistent with a dilution effect.
        """
    )

st.markdown("---")
st.caption(
    "Atlantic Recording Corporation × Unified Mentor — Audience Sensitivity, Content Compliance & "
    "Format Preference Analysis of the France Top 50 Playlist. Data source: Atlantic API playlist snapshots."
)
