from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(page_title="Netflix Content Type Analysis", layout="wide")

# Apply a charcoal theme with Netflix-red accents to the dashboard.
st.markdown(
    """
    <style>
    .stApp {
        background: #141414;
        color: #FFFFFF;
    }

    [data-testid="stHeader"] {
        background: rgba(20, 20, 20, 0.92);
    }

    [data-testid="stAppViewContainer"] > .main .block-container {
        max-width: 1280px;
        margin-top: 1.5rem;
        margin-bottom: 2rem;
        padding: 2.5rem 3rem 3rem;
        background: #1F1F1F;
        border: 1px solid #303030;
        border-radius: 18px;
        box-shadow: 0 16px 48px rgba(0, 0, 0, 0.3);
    }

    .dashboard-header {
        display: flex;
        align-items: center;
        gap: 1.25rem;
        margin: 0 0 2.25rem;
        padding: 0.25rem 0 1.5rem;
        border-bottom: 1px solid #3A3A3A;
    }

    .dashboard-header-mark {
        display: flex;
        flex: 0 0 58px;
        height: 68px;
        align-items: center;
        justify-content: center;
        border-radius: 10px;
        background: #E50914;
        color: #FFFFFF;
        font-size: 2.5rem;
        font-weight: 800;
        line-height: 1;
    }

    .dashboard-eyebrow {
        margin-bottom: 0.35rem;
        color: #E50914;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.16em;
    }

    .dashboard-header h1 {
        margin: 0;
        color: #FFFFFF;
        font-size: 2rem;
        font-weight: 750;
        letter-spacing: -0.035em;
    }

    .dashboard-header p {
        margin: 0.45rem 0 0;
        color: #BDBDBD;
        font-size: 1rem;
    }

    h2, h3 {
        color: #F5F5F5 !important;
        font-weight: 650 !important;
        letter-spacing: -0.02em;
    }

    h2 {
        padding-left: 0.75rem;
        border-left: 3px solid #E50914;
    }

    p, label, [data-testid="stCaptionContainer"] {
        color: #D0D0D0;
    }

    [data-testid="stMetric"] {
        min-height: 128px;
        justify-content: center;
        background: #292929;
        border: 1px solid #3A3A3A;
        border-top: 3px solid #E50914;
        border-radius: 14px;
        padding: 1.1rem 1.35rem;
        box-shadow: 0 8px 22px rgba(0, 0, 0, 0.2);
        transition: transform 160ms ease, border-color 160ms ease;
    }

    [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-color: #595959;
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"] {
        color: #FFFFFF;
    }

    [data-testid="stMetricLabel"] {
        font-size: 0.95rem;
    }

    [data-testid="stMetricValue"] {
        font-size: 2.1rem;
        font-weight: 700;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #191919;
        border-color: #383838;
        border-radius: 14px;
        padding: 0.75rem;
    }

    [data-testid="stAlert"] {
        background: #292020;
        border: 1px solid #E50914;
        color: #FFFFFF;
        border-radius: 12px;
        padding: 1rem 1.2rem;
    }

    [data-testid="stAlert"] p {
        color: #FFFFFF;
    }

    @media (max-width: 700px) {
        [data-testid="stAppViewContainer"] > .main .block-container {
            margin: 0.5rem;
            padding: 1.5rem 1rem 2rem;
        }

        .dashboard-header {
            align-items: flex-start;
            gap: 0.9rem;
        }

        .dashboard-header-mark {
            flex-basis: 46px;
            height: 54px;
            font-size: 2rem;
        }

        .dashboard-header h1 {
            font-size: 1.5rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="dashboard-header">
        <div class="dashboard-header-mark">N</div>
        <div>
            <div class="dashboard-eyebrow">NETFLIX · CONTENT ANALYTICS</div>
            <h1>Content Type Analysis</h1>
            <p>Explore the balance of movies and series across the catalog.</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Read the CSV stored beside this app.py file.
csv_path = Path(__file__).parent / "netflix_cleaned.csv"

if not csv_path.exists():
    st.error(
        "Could not find netflix_cleaned.csv. Place the CSV in the same folder "
        "as app.py, then refresh this page."
    )
    st.stop()

data = pd.read_csv(csv_path)

if "type" not in data.columns:
    st.error("The CSV must contain a 'type' column with Movie and TV Show values.")
    st.stop()

total_titles = len(data)
type_counts = data["type"].value_counts().reindex(["Movie", "TV Show"], fill_value=0)
movie_count = int(type_counts["Movie"])
tv_show_count = int(type_counts["TV Show"])

if total_titles == 0 or movie_count + tv_show_count == 0:
    st.error("The CSV has no Movie or TV Show records to analyze.")
    st.stop()

movie_percentage = movie_count / total_titles * 100
tv_show_percentage = tv_show_count / total_titles * 100

st.subheader("Catalog summary")
total_column, movie_column, tv_show_column = st.columns(3)

total_column.metric("Total titles", f"{total_titles:,}")
movie_column.metric("Movies", f"{movie_count:,}")
movie_column.caption(f"{movie_percentage:.1f}% of all titles")
tv_show_column.metric("TV Shows", f"{tv_show_count:,}")
tv_show_column.caption(f"{tv_show_percentage:.1f}% of all titles")

chart_columns = st.columns(2)

with chart_columns[0]:
    with st.container(border=True):
        st.subheader("Movies vs. TV Shows")
        bar_figure = go.Figure(
            go.Bar(
                x=type_counts.index.tolist(),
                y=type_counts.values.tolist(),
                marker_color=["#E50914", "#777777"],
                text=[f"{int(count):,}" for count in type_counts.values],
                textposition="outside",
                textfont={"color": "#FFFFFF"},
                hovertemplate="%{x}<br>Titles: %{y:,}<extra></extra>",
            )
        )
        bar_figure.update_layout(
            clickmode="event+select",
            height=400,
            margin={"t": 35, "r": 20, "b": 55, "l": 45},
            plot_bgcolor="#191919",
            paper_bgcolor="#191919",
            font={"color": "#E0E0E0"},
            xaxis={
                "title": "Content type",
                "showgrid": False,
                "linecolor": "#555555",
            },
            yaxis={
                "title": "Number of titles",
                "gridcolor": "#444444",
                "linecolor": "#555555",
                "rangemode": "tozero",
            },
            showlegend=False,
        )
        chart_event = st.plotly_chart(
            bar_figure,
            key="content_type_bar_chart",
            on_select="rerun",
            selection_mode="points",
            theme=None,
            config={"displayModeBar": False},
        )

        selected_points = chart_event.selection.points
        if selected_points:
            selected_type = selected_points[0].get("x")
            if selected_type in type_counts.index:
                selected_count = int(type_counts[selected_type])
                st.info(f"Selected: **{selected_type}** — **{selected_count:,} titles**")
        else:
            st.caption("Click a bar to see its content type and title count here.")

with chart_columns[1]:
    with st.container(border=True):
        st.subheader("Share of the catalog")
        pie_figure, pie_axis = plt.subplots(figsize=(7, 4))
        pie_axis.pie(
            type_counts.values,
            labels=type_counts.index,
            autopct="%1.1f%%",
            startangle=90,
            colors=["#E50914", "#555555"],
            textprops={"color": "#FFFFFF"},
            wedgeprops={
                "width": 0.42,
                "edgecolor": "#191919",
                "linewidth": 2,
            },
        )
        pie_figure.patch.set_facecolor("#191919")
        pie_axis.axis("equal")
        pie_figure.tight_layout()
        st.pyplot(pie_figure)
        plt.close(pie_figure)

if movie_count > tv_show_count:
    insight = (
        f"Movies make up the larger part of this catalog "
        f"({movie_percentage:.1f}% vs. {tv_show_percentage:.1f}% for TV Shows). "
        "This suggests the available title mix is more movie-focused."
    )
elif tv_show_count > movie_count:
    insight = (
        f"TV Shows make up the larger part of this catalog "
        f"({tv_show_percentage:.1f}% vs. {movie_percentage:.1f}% for Movies). "
        "This suggests the available title mix is more series-focused."
    )
else:
    insight = "The catalog is evenly split between Movies and TV Shows."

st.subheader("Business insight")
st.info(
    insight
    + " Catalog share describes the titles available; it does not by itself "
    "show what viewers watch or prefer."
)

