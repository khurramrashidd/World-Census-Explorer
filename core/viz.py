"""Plotly figures for the UI and Matplotlib PNGs for reports."""
from __future__ import annotations

import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import plotly.graph_objects as go  # noqa: E402

from .branding import BRAND  # noqa: E402

GRID = "#e5e7eb"
PALETTE = ["#0F4784", "#F2A93B", "#2E8B57", "#C8423B", "#8E6CC0", "#1B9AAA", "#B07A10", "#5B6B7A"]
CONTINUOUS = "Blues"


def _layout(fig: go.Figure, height: int = 380, title: str | None = None) -> go.Figure:
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=44 if title else 12, b=10),
        title=dict(text=title, x=0.01, font=dict(size=15)) if title else None,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, Noto Sans, sans-serif", color=BRAND["ink"]),
    )
    return fig


def lines(df: pd.DataFrame, value_col: str, title: str, y_title: str, suffix: str = "") -> go.Figure:
    """df: name, year, <value_col>. One line per name."""
    fig = go.Figure()
    for i, (name, g) in enumerate(df.groupby("name", sort=False)):
        fig.add_trace(go.Scatter(x=g["year"], y=g[value_col], mode="lines", name=name,
                                 line=dict(color=PALETTE[i % len(PALETTE)], width=2.6),
                                 hovertemplate=f"{name}<br>%{{x}}: %{{y:,.2f}}{suffix}<extra></extra>"))
    fig.update_xaxes(gridcolor=GRID)
    fig.update_yaxes(title=y_title, gridcolor=GRID)
    fig.update_layout(legend=dict(orientation="h", y=-0.18, x=0), hovermode="x unified")
    return _layout(fig, height=400, title=title)


def stacked_area(df: pd.DataFrame, cols: list[str], names: list[str], title: str) -> go.Figure:
    fig = go.Figure()
    colors = ["#7CB7E8", "#0F4784", "#F2A93B"]
    for c, n, col in zip(cols, names, colors):
        fig.add_trace(go.Scatter(x=df["year"], y=df[c], name=n, stackgroup="one", mode="none",
                                 fillcolor=col, hovertemplate=f"{n}: %{{y:.1f}}%<extra></extra>"))
    fig.update_yaxes(range=[0, 100], ticksuffix="%", gridcolor=GRID)
    fig.update_xaxes(gridcolor=GRID)
    fig.update_layout(legend=dict(orientation="h", y=-0.18, x=0), hovermode="x unified")
    return _layout(fig, height=360, title=title)


def choropleth(snap: pd.DataFrame, title: str, label: str, reverse: bool = False) -> go.Figure:
    fig = px.choropleth(snap, locations="iso3", color="value", hover_name="name",
                        hover_data={"iso3": False, "value": ":,.2f", "year": True},
                        color_continuous_scale="RdYlBu" if reverse else "YlGnBu", labels={"value": label})
    fig.update_geos(showframe=False, showcoastlines=False, projection_type="natural earth",
                    bgcolor="rgba(0,0,0,0)", showcountries=True, countrycolor="#ffffff")
    fig.update_layout(coloraxis_colorbar=dict(title="", thickness=12, len=0.7))
    return _layout(fig, height=520, title=title)


def rank_bars(df: pd.DataFrame, label_col: str, value_col: str, title: str, color: str = BRAND["primary"],
              text=None) -> go.Figure:
    d = df.iloc[::-1]
    fig = go.Figure(go.Bar(x=d[value_col], y=d[label_col], orientation="h", marker_color=color,
                           text=None if text is None else list(text)[::-1], textposition="outside",
                           hovertemplate="%{y}: %{x:,.2f}<extra></extra>"))
    fig.update_xaxes(gridcolor=GRID)
    return _layout(fig, height=max(300, 26 * len(d) + 80), title=title)


def region_box(snap: pd.DataFrame, title: str, label: str) -> go.Figure:
    fig = px.box(snap, x="region", y="value", points="all", hover_name="name", color="region",
                 color_discrete_sequence=PALETTE, labels={"value": label, "region": ""})
    fig.update_layout(showlegend=False)
    fig.update_yaxes(gridcolor=GRID)
    return _layout(fig, height=400, title=title)


def compare_bars(names: list[str], values: list[float], title: str, suffix: str = "") -> go.Figure:
    fig = go.Figure(go.Bar(x=names, y=values, marker_color=[PALETTE[i % len(PALETTE)] for i in range(len(names))],
                           text=[f"{v:,.1f}{suffix}" for v in values], textposition="outside"))
    fig.update_yaxes(gridcolor=GRID)
    return _layout(fig, height=360, title=title)


def profile_bars(labels: list[str], here: list[float], ref: list[float], here_name: str, ref_name: str,
                 title: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(name=here_name, y=labels, x=here, orientation="h", marker_color=BRAND["primary"],
                         text=[f"{v:.1f}%" for v in here], textposition="outside"))
    fig.add_trace(go.Bar(name=ref_name, y=labels, x=ref, orientation="h", marker_color="#C9D6E8"))
    fig.update_layout(barmode="group", legend=dict(orientation="h", y=-0.12, x=0))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(range=[0, 105], ticksuffix="%", gridcolor=GRID)
    return _layout(fig, height=max(320, 46 * len(labels) + 90), title=title)


def composition(labels: list[str], values: list[float], title: str) -> go.Figure:
    fig = go.Figure(go.Pie(labels=labels, values=values, hole=0.5, sort=False,
                           marker=dict(colors=PALETTE), textinfo="percent", hovertemplate="%{label}: %{percent}<extra></extra>"))
    fig.update_layout(legend=dict(orientation="v"))
    return _layout(fig, height=340, title=title)


def share_bars(df: pd.DataFrame, by: str, title: str, x_title: str) -> go.Figure:
    fig = go.Figure(go.Bar(x=df["high"] * 100, y=df[by].astype(str), orientation="h", marker_color=BRAND["primary"],
                           text=[f"{v * 100:.0f}% · n={n:,}" for v, n in zip(df["high"], df["people"])],
                           textposition="outside", hovertemplate="%{y}: %{x:.1f}%<extra></extra>"))
    fig.update_xaxes(title=x_title, range=[0, 100], ticksuffix="%", gridcolor=GRID)
    fig.update_yaxes(autorange="reversed")
    return _layout(fig, height=max(300, 26 * len(df) + 90), title=title)


def histogram(df: pd.DataFrame, x: str, color: str, title: str, labels: dict) -> go.Figure:
    fig = px.histogram(df, x=x, color=color, barmode="overlay", nbins=40, opacity=0.75,
                       color_discrete_sequence=[BRAND["primary"], BRAND["accent"]], labels=labels)
    fig.update_yaxes(gridcolor=GRID)
    fig.update_layout(legend=dict(orientation="h", y=-0.2, x=0))
    return _layout(fig, height=360, title=title)


def box(df: pd.DataFrame, x: str, y: str, color: str, title: str, labels: dict) -> go.Figure:
    fig = px.box(df, x=x, y=y, color=color, color_discrete_sequence=[BRAND["primary"], BRAND["accent"]],
                 labels=labels)
    fig.update_yaxes(gridcolor=GRID)
    fig.update_layout(legend=dict(orientation="h", y=-0.2, x=0))
    return _layout(fig, height=360, title=title)


# ---------------------------------------------------------------- PNGs for reports
def _png(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return buf.getvalue()


def trend_png(df: pd.DataFrame, value_col: str, title: str) -> bytes:
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    for i, (name, g) in enumerate(df.groupby("name", sort=False)):
        ax.plot(g["year"], g[value_col], color=PALETTE[i % len(PALETTE)], lw=2, label=name)
    ax.set_title(title, fontsize=10)
    ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    if df["name"].nunique() > 1:
        ax.legend(fontsize=7, frameon=False)
    return _png(fig)


def bars_png(labels: list[str], values: list[float], title: str, ref: list[float] | None = None) -> bytes:
    fig, ax = plt.subplots(figsize=(6.4, max(2.2, 0.32 * len(labels) + 0.8)))
    y = np.arange(len(labels))
    if ref is not None:
        ax.barh(y + 0.2, ref, 0.38, color="#C9D6E8", label="India")
        ax.barh(y - 0.2, values, 0.38, color=BRAND["primary"], label="Selected")
        ax.legend(fontsize=7, frameon=False)
    else:
        ax.barh(y, values, color=BRAND["primary"])
    ax.set_yticks(y, labels, fontsize=7.5)
    ax.invert_yaxis()
    ax.set_title(title, fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    return _png(fig)
