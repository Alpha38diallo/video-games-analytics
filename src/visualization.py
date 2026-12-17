"""
============================================================
VIDEO GAMES ANALYTICS
PROFESSIONAL VISUALIZATION MODULE
============================================================

Project : Video Games Analytics
Dataset : Video Game Sales (VG Sales)
Source  : Kaggle / VGChartz

Description:
    Generate 10 professional visualizations from
    PostgreSQL analysis results exported to CSV.

Visualizations:
    01. Video Games KPI Dashboard
    02. Top 10 Best-Selling Video Games
    03. Top 10 Gaming Platforms
    04. Global Sales by Genre
    05. Regional Video Game Sales
    06. Top 15 Video Game Publishers
    07. Video Game Sales Over Time
    08. Top Genres by Region
    09. Top Platforms by Region
    10. Average vs Median Sales by Genre

Features:
    - Professional dark theme
    - High-contrast titles and labels
    - Modern color gradients
    - Clear numerical annotations
    - Correct handling of missing categories
    - Transparent data limitations
    - High-resolution PNG exports
    - Automatic input validation

Output:
    dashboard/*.png

============================================================
"""

from pathlib import Path
import logging
import sys
import textwrap

import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from matplotlib.colors import (
    LinearSegmentedColormap,
    Normalize,
)

from matplotlib.ticker import (
    FuncFormatter,
    MaxNLocator,
)

import seaborn as sns


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

ANALYSIS_DIR = (
    BASE_DIR / "data" / "processed" / "analysis"
)

DASHBOARD_DIR = BASE_DIR / "dashboard"

DPI = 300


# ============================================================
# 2. LOGGING CONFIGURATION
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    stream=sys.stdout,
)

logger = logging.getLogger(__name__)


# ============================================================
# 3. COLOR PALETTE
# ============================================================

BG = "#0B1020"

PANEL = "#151D33"

TEXT = "#F4F7FF"

MUTED = "#B8C5DD"

GRID = "#33405C"

CYAN = "#22D3EE"

BLUE = "#3B82F6"

PURPLE = "#A855F7"

PINK = "#EC4899"

GREEN = "#34D399"

YELLOW = "#FBBF24"

ORANGE = "#FB923C"

NA_COLOR = "#283249"


REGION_COLORS = {
    "North America": CYAN,
    "Europe": BLUE,
    "Japan": PURPLE,
    "Other": PINK,
}


GRADIENT_CMAP = LinearSegmentedColormap.from_list(
    "gaming_gradient",
    [
        CYAN,
        BLUE,
        PURPLE,
        PINK,
    ],
)


# ============================================================
# 4. PROFESSIONAL GLOBAL STYLE
# ============================================================

def configure_visual_style():
    """
    Configure a consistent high-contrast dark theme.

    Explicitly set text colors after applying
    the Seaborn theme to prevent dark labels.
    """

    sns.set_theme(
        style="darkgrid",
        context="notebook",
    )

    plt.rcParams.update({

        # Backgrounds
        "figure.facecolor": BG,
        "axes.facecolor": PANEL,
        "savefig.facecolor": BG,

        # Text
        "text.color": TEXT,
        "axes.labelcolor": MUTED,
        "axes.titlecolor": TEXT,

        # Tick labels
        "xtick.color": MUTED,
        "ytick.color": MUTED,

        # Axes
        "axes.edgecolor": GRID,
        "axes.linewidth": 0.8,

        # Grid
        "axes.grid": True,
        "grid.color": GRID,
        "grid.alpha": 0.18,
        "grid.linewidth": 0.7,
        "grid.linestyle": "--",

        # Typography
        "font.family": "DejaVu Sans",
        "font.size": 11,

        "axes.titlesize": 18,
        "axes.titleweight": "bold",

        "figure.titlesize": 24,
        "figure.titleweight": "bold",

        "axes.labelsize": 11,

        "xtick.labelsize": 10,
        "ytick.labelsize": 10,

        # Legend
        "legend.facecolor": PANEL,
        "legend.edgecolor": PANEL,
        "legend.labelcolor": TEXT,

        # Output
        "savefig.dpi": DPI,
    })


# ============================================================
# 5. INPUT FILE CONFIGURATION
# ============================================================

FILES = {

    "games":
        "01_top_10_games.csv",

    "platforms":
        "02_top_10_platforms.csv",

    "genres":
        "03_sales_by_genre.csv",

    "regions":
        "04_sales_by_region.csv",

    "publishers":
        "05_top_15_publishers.csv",

    "annual":
        "06_annual_sales.csv",

    "regional_genres":
        "07_top_genres_by_region.csv",

    "regional_platforms":
        "08_top_platforms_by_region.csv",

    "averages":
        "09_average_sales_by_genre.csv",

    "regional_share":
        "11_regional_market_share.csv",

    "kpis":
        "12_global_kpis.csv",
}


REQUIRED_COLUMNS = {

    "games": [
        "name",
        "platform",
        "global_sales_millions",
    ],

    "platforms": [
        "platform",
        "global_sales_millions",
    ],

    "genres": [
        "genre",
        "global_sales_millions",
    ],

    "regions": [
        "region",
        "sales_millions",
    ],

    "publishers": [
        "publisher",
        "global_sales_millions",
    ],

    "annual": [
        "release_year",
        "global_sales_millions",
    ],

    "regional_genres": [
        "region",
        "genre",
        "sales_millions",
    ],

    "regional_platforms": [
        "region",
        "platform",
        "sales_millions",
    ],

    "averages": [
        "genre",
        "avg_sales_millions",
        "median_sales_millions",
    ],

    "regional_share": [
        "region",
        "sales_millions",
        "share_percent",
    ],

    "kpis": [
        "game_records",
        "global_sales_millions",
        "platforms",
        "genres",
        "publishers_including_unknown",
        "missing_years",
    ],
}


# ============================================================
# 6. LOAD AND VALIDATE ANALYSIS DATA
# ============================================================

def load_analysis_data():
    """
    Load and validate all required analysis CSV files.
    """

    logger.info("Loading analysis CSV files...")

    datasets = {}

    for key, filename in FILES.items():

        file_path = ANALYSIS_DIR / filename

        if not file_path.is_file():

            raise FileNotFoundError(
                f"Missing analysis file: {file_path}"
            )

        df = pd.read_csv(
            file_path,
            encoding="utf-8",
        )

        if df.empty:

            raise ValueError(
                f"Empty analysis file: {filename}"
            )

        missing_columns = [
            column
            for column in REQUIRED_COLUMNS[key]
            if column not in df.columns
        ]

        if missing_columns:

            raise ValueError(
                f"{filename}: missing columns "
                f"{missing_columns}"
            )

        datasets[key] = df

        logger.info(
            "Loaded %-35s | %s rows",
            filename,
            len(df),
        )

    logger.info(
        "All analysis datasets loaded successfully."
    )

    return datasets


# ============================================================
# 7. HELPER FUNCTIONS
# ============================================================

def gradient_colors(n):
    """
    Generate gradient colors.
    """

    if n <= 0:
        return []

    return [
        GRADIENT_CMAP(value)
        for value in np.linspace(
            0.05,
            0.95,
            n,
        )
    ]


def format_millions(value, decimals=1):
    """
    Format sales expressed in millions.
    """

    return f"{value:,.{decimals}f}M"


def wrap_label(value, width=28):
    """
    Wrap long labels.
    """

    return "\n".join(
        textwrap.wrap(
            str(value),
            width=width,
        )
    )


def style_axis(ax, grid_axis="x"):
    """
    Apply high-contrast axis styling.
    """

    ax.set_facecolor(PANEL)

    ax.set_axisbelow(True)

    ax.grid(
        True,
        axis=grid_axis,
        color=GRID,
        alpha=0.18,
        linewidth=0.7,
        linestyle="--",
    )

    ax.grid(
        False,
        axis="y" if grid_axis == "x" else "x",
    )

    for spine in ax.spines.values():
        spine.set_visible(False)

    ax.tick_params(
        axis="both",
        colors=MUTED,
        labelcolor=MUTED,
        length=0,
        pad=8,
    )

    ax.xaxis.label.set_color(MUTED)
    ax.yaxis.label.set_color(MUTED)

    ax.title.set_color(TEXT)


def add_footer(fig, text=None):
    """
    Add source information.
    """

    if text is None:

        text = (
            "Source: VG Sales / VGChartz | "
            "Sales in millions of units"
        )

    fig.text(
        0.5,
        0.025,
        text,
        ha="center",
        va="bottom",
        fontsize=9,
        color=MUTED,
    )


def save_figure(fig, filename):
    """
    Export a figure as a 300 DPI PNG.
    """

    DASHBOARD_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = DASHBOARD_DIR / filename

    fig.savefig(
        output_path,
        dpi=DPI,
        bbox_inches="tight",
        pad_inches=0.30,
        facecolor=BG,
    )

    plt.close(fig)

    logger.info(
        "Saved visualization: %s",
        output_path,
    )

    return output_path


def set_chart_header(
    ax,
    title,
    subtitle,
):
    """
    Apply consistent chart titles and subtitles.
    """

    ax.set_title(
        title,
        loc="left",
        pad=38,
        color=TEXT,
        fontweight="bold",
    )

    ax.text(
        0,
        1.025,
        subtitle,
        transform=ax.transAxes,
        fontsize=10,
        color=MUTED,
        ha="left",
    )


# ============================================================
# 8. REUSABLE HORIZONTAL BAR CHART
# ============================================================

def horizontal_bar_chart(
    df,
    category_column,
    value_column,
    title,
    subtitle,
    filename,
    label_width=28,
    figsize=(14, 8),
):
    """
    Generate a professional horizontal bar chart.
    """

    data = df.copy()

    data[value_column] = pd.to_numeric(
        data[value_column],
        errors="raise",
    )

    if data[value_column].isna().any():
        raise ValueError(
            f"Missing values in {value_column}"
        )

    data = data.sort_values(
        value_column,
        ascending=True,
    )

    labels = [
        wrap_label(value, label_width)
        for value in data[category_column]
    ]

    values = data[
        value_column
    ].to_numpy(dtype=float)

    if len(values) == 0:
        raise ValueError("No values to plot.")

    if not np.isfinite(values).all():
        raise ValueError("Non-finite sales values detected.")

    maximum = max(
        float(values.max()),
        0.01,
    )

    fig, ax = plt.subplots(
        figsize=figsize,
    )

    bars = ax.barh(
        labels,
        values,
        color=gradient_colors(len(values)),
        height=0.68,
        edgecolor="none",
    )

    ax.set_xlim(
        0,
        maximum * 1.25,
    )

    for bar, value in zip(bars, values):

        ax.text(
            bar.get_width() + maximum * 0.018,
            bar.get_y() + bar.get_height() / 2,
            format_millions(value),
            va="center",
            ha="left",
            fontsize=10,
            fontweight="bold",
            color=TEXT,
        )

    set_chart_header(
        ax,
        title,
        subtitle,
    )

    ax.set_xlabel(
        "Sales (Millions of Units)",
        color=MUTED,
        labelpad=12,
    )

    ax.xaxis.set_major_formatter(
        FuncFormatter(
            lambda value, position:
                f"{value:,.0f}"
        )
    )

    style_axis(
        ax,
        grid_axis="x",
    )

    fig.subplots_adjust(
        left=0.30,
        right=0.95,
        top=0.85,
        bottom=0.12,
    )

    add_footer(fig)

    save_figure(
        fig,
        filename,
    )


# ============================================================
# 9. VISUALIZATION 01 - KPI DASHBOARD
# ============================================================

def plot_kpi_dashboard(data):
    """
    Create the Video Games KPI Dashboard.
    """

    logger.info(
        "Creating KPI Dashboard..."
    )

    kpi = data["kpis"].iloc[0]

    metrics = [

        (
            "GAME RECORDS",
            f"{int(kpi['game_records']):,}",
            CYAN,
        ),

        (
            "GLOBAL SALES (UNITS)",
            (
                f"{float(kpi['global_sales_millions']) / 1000:,.2f}B"
            ),
            BLUE,
        ),

        (
            "PLATFORMS",
            str(int(kpi["platforms"])),
            PURPLE,
        ),

        (
            "GENRES",
            str(int(kpi["genres"])),
            PINK,
        ),

        (
            "PUBLISHERS",
            str(
                int(
                    kpi["publishers_including_unknown"]
                )
            ),
            GREEN,
        ),

        (
            "MISSING YEARS",
            str(int(kpi["missing_years"])),
            YELLOW,
        ),
    ]

    fig, axes = plt.subplots(
        2,
        3,
        figsize=(16, 9),
    )

    fig.suptitle(
        "Video Games Analytics | KPI Dashboard",
        fontsize=25,
        fontweight="bold",
        color=TEXT,
        y=0.96,
    )

    fig.text(
        0.5,
        0.895,
        "Historical video game sales dataset overview",
        ha="center",
        fontsize=12,
        color=MUTED,
    )

    for ax, (label, value, color) in zip(
        axes.flat,
        metrics,
    ):

        ax.set_facecolor(PANEL)

        ax.set_xticks([])
        ax.set_yticks([])

        ax.grid(False)

        for spine in ax.spines.values():
            spine.set_visible(False)

        ax.text(
            0.5,
            0.62,
            value,
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=35,
            fontweight="bold",
            color=color,
        )

        ax.text(
            0.5,
            0.33,
            label,
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=12,
            fontweight="bold",
            color=MUTED,
        )

        ax.axhline(
            y=0.08,
            xmin=0.15,
            xmax=0.85,
            color=color,
            linewidth=4,
            alpha=0.85,
        )

    fig.subplots_adjust(
        left=0.06,
        right=0.94,
        top=0.82,
        bottom=0.12,
        hspace=0.25,
        wspace=0.20,
    )

    fig.text(
        0.5,
        0.075,
        (
            "Publisher count includes the Unknown category."
        ),
        ha="center",
        fontsize=10,
        color=MUTED,
    )

    add_footer(fig)

    save_figure(
        fig,
        "01_video_games_kpi_dashboard.png",
    )


# ============================================================
# 10. VISUALIZATION 02 - TOP 10 GAMES
# ============================================================

def plot_top_games(data):
    """
    Top 10 best-selling video game records.
    """

    logger.info(
        "Creating Top 10 Games..."
    )

    df = data["games"].copy()

    df["game_label"] = (
        df["name"].astype(str)
        + " ("
        + df["platform"].astype(str)
        + ")"
    )

    horizontal_bar_chart(
        df=df,
        category_column="game_label",
        value_column="global_sales_millions",
        title="Top 10 Best-Selling Video Games",
        subtitle="Worldwide sales by game and platform",
        filename="02_top_10_best_selling_games.png",
        label_width=30,
        figsize=(15, 9),
    )


# ============================================================
# 11. VISUALIZATION 03 - TOP PLATFORMS
# ============================================================

def plot_top_platforms(data):
    """
    Top 10 gaming platforms.
    """

    logger.info(
        "Creating Top Platforms..."
    )

    horizontal_bar_chart(
        df=data["platforms"],
        category_column="platform",
        value_column="global_sales_millions",
        title="Top 10 Gaming Platforms by Global Sales",
        subtitle="Cumulative worldwide sales by platform",
        filename="03_top_10_gaming_platforms.png",
        label_width=20,
        figsize=(14, 8),
    )


# ============================================================
# 12. VISUALIZATION 04 - SALES BY GENRE
# ============================================================

def plot_sales_by_genre(data):
    """
    Worldwide video game sales by genre.
    """

    logger.info(
        "Creating Sales by Genre..."
    )

    horizontal_bar_chart(
        df=data["genres"],
        category_column="genre",
        value_column="global_sales_millions",
        title="Global Video Game Sales by Genre",
        subtitle="Worldwide sales across 12 video game genres",
        filename="04_global_sales_by_genre.png",
        label_width=24,
        figsize=(14, 9),
    )


# ============================================================
# 13. VISUALIZATION 05 - REGIONAL SALES DONUT
# ============================================================

def plot_regional_sales(data):
    """
    Regional video game sales distribution.
    """

    logger.info(
        "Creating Regional Sales Donut..."
    )

    df = data["regions"].copy()

    labels = df["region"].tolist()

    values = pd.to_numeric(
        df["sales_millions"],
        errors="raise",
    ).to_numpy(dtype=float)

    if (
        not np.isfinite(values).all()
        or (values < 0).any()
        or values.sum() <= 0
    ):
        raise ValueError(
            "Invalid regional sales values."
        )

    colors = [
        REGION_COLORS.get(region, BLUE)
        for region in labels
    ]

    fig, ax = plt.subplots(
        figsize=(13, 10),
    )

    wedges, texts, autotexts = ax.pie(
        values,
        colors=colors,
        startangle=90,
        counterclock=False,
        autopct="%1.1f%%",
        pctdistance=0.80,
        wedgeprops={
            "width": 0.36,
            "edgecolor": BG,
            "linewidth": 3,
        },
        textprops={
            "color": TEXT,
            "fontsize": 12,
            "fontweight": "bold",
        },
    )

    for autotext in autotexts:

        autotext.set_color(TEXT)

        autotext.set_fontweight(
            "bold"
        )

    total_sales = values.sum()

    ax.text(
        0,
        0.08,
        f"{total_sales / 1000:,.2f}B",
        ha="center",
        va="center",
        fontsize=32,
        fontweight="bold",
        color=CYAN,
    )

    ax.text(
        0,
        -0.15,
        "Units Sold",
        ha="center",
        va="center",
        fontsize=12,
        color=MUTED,
    )

    legend_labels = [
        f"{region}: {value:,.2f}M"
        for region, value in zip(
            labels,
            values,
        )
    ]

    ax.legend(
        wedges,
        legend_labels,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.16),
        ncol=2,
        frameon=False,
        fontsize=11,
        labelcolor=TEXT,
    )

    fig.suptitle(
        "Regional Video Game Sales Distribution",
        fontsize=23,
        fontweight="bold",
        color=TEXT,
        y=0.96,
    )

    fig.text(
        0.5,
        0.90,
        "Share of reported sales across four regions",
        ha="center",
        fontsize=11,
        color=MUTED,
    )

    ax.set_aspect("equal")

    fig.subplots_adjust(
        top=0.85,
        bottom=0.19,
    )

    add_footer(fig)

    save_figure(
        fig,
        "05_regional_video_game_sales.png",
    )


# ============================================================
# 14. VISUALIZATION 06 - TOP PUBLISHERS
# ============================================================

def plot_top_publishers(data):
    """
    Top 15 video game publishers.
    """

    logger.info(
        "Creating Top Publishers..."
    )

    horizontal_bar_chart(
        df=data["publishers"],
        category_column="publisher",
        value_column="global_sales_millions",
        title="Top 15 Video Game Publishers",
        subtitle="Worldwide sales by publisher | Unknown excluded",
        filename="06_top_15_video_game_publishers.png",
        label_width=32,
        figsize=(16, 11),
    )


# ============================================================
# 15. VISUALIZATION 07 - ANNUAL SALES
# ============================================================

def plot_annual_sales(data):
    """
    Annual worldwide sales.

    Data after 2016 is sparse.

    Missing years are not interpreted as zero sales.
    """

    logger.info(
        "Creating Annual Sales Chart..."
    )

    df = data["annual"].copy()

    df["release_year"] = pd.to_numeric(
        df["release_year"],
        errors="raise",
    ).astype(int)

    df["global_sales_millions"] = pd.to_numeric(
        df["global_sales_millions"],
        errors="raise",
    )

    df = df.sort_values(
        "release_year"
    )

    historical = df[
        df["release_year"] <= 2016
    ].copy()

    sparse = df[
        df["release_year"] > 2016
    ].copy()

    if historical.empty:
        raise ValueError(
            "No historical annual sales available."
        )

    fig, ax = plt.subplots(
        figsize=(16, 9),
    )

    ax.plot(
        historical["release_year"],
        historical["global_sales_millions"],
        color=CYAN,
        linewidth=3,
        marker="o",
        markersize=5,
        label="Reported sales (1980-2016)",
    )

    ax.fill_between(
        historical["release_year"].to_numpy(),
        historical[
            "global_sales_millions"
        ].to_numpy(),
        color=CYAN,
        alpha=0.12,
    )

    if not sparse.empty:

        ax.scatter(
            sparse["release_year"],
            sparse["global_sales_millions"],
            color=ORANGE,
            marker="x",
            s=110,
            linewidths=2.5,
            label="Sparse records after 2016",
            zorder=5,
        )

        ax.axvspan(
            2016.5,
            max(
                2020.5,
                df["release_year"].max() + 0.5,
            ),
            color=ORANGE,
            alpha=0.07,
        )

    peak_index = historical[
        "global_sales_millions"
    ].idxmax()

    peak = historical.loc[
        peak_index
    ]

    ax.annotate(
        (
            f"Peak: {int(peak['release_year'])}\n"
            f"{peak['global_sales_millions']:,.1f}M"
        ),
        xy=(
            peak["release_year"],
            peak["global_sales_millions"],
        ),
        xytext=(15, 30),
        textcoords="offset points",
        color=TEXT,
        fontsize=11,
        fontweight="bold",
        arrowprops={
            "arrowstyle": "->",
            "color": CYAN,
        },
    )

    set_chart_header(
        ax,
        "Video Game Sales Over Time",
        "Annual worldwide sales recorded in the dataset",
    )

    ax.set_xlabel(
        "Release Year",
        color=MUTED,
        labelpad=12,
    )

    ax.set_ylabel(
        "Global Sales (Millions of Units)",
        color=MUTED,
        labelpad=12,
    )

    ax.xaxis.set_major_locator(
        MaxNLocator(
            integer=True,
            nbins=12,
        )
    )

    ax.yaxis.set_major_formatter(
        FuncFormatter(
            lambda value, position:
                f"{value:,.0f}M"
        )
    )

    ax.legend(
        loc="upper left",
        frameon=False,
        labelcolor=TEXT,
        fontsize=10,
    )

    style_axis(
        ax,
        grid_axis="y",
    )

    fig.subplots_adjust(
        left=0.10,
        right=0.95,
        top=0.83,
        bottom=0.17,
    )

    add_footer(
        fig,
        (
            "Source: VG Sales / VGChartz | "
            "Data after 2016 is highly incomplete; "
            "missing years are not zero sales."
        ),
    )

    save_figure(
        fig,
        "07_video_game_sales_over_time.png",
    )


# ============================================================
# 16. VISUALIZATION 08 - TOP GENRES BY REGION
# ============================================================

def plot_top_genres_by_region(data):
    """
    Compare top three genres by region.

    Missing combinations are not interpreted as zero.

    Only values returned by the SQL Top 3 query
    are displayed.
    """

    logger.info(
        "Creating Regional Genres Chart..."
    )

    df = data["regional_genres"].copy()

    regions = [
        "North America",
        "Europe",
        "Japan",
        "Other",
    ]

    genres = sorted(
        df["genre"].unique()
    )

    pivot = df.pivot_table(
        index="genre",
        columns="region",
        values="sales_millions",
        aggfunc="sum",
    )

    pivot = pivot.reindex(
        index=genres,
        columns=regions,
    )

    fig, ax = plt.subplots(
        figsize=(15, 9),
    )

    x = np.arange(
        len(genres)
    )

    width = 0.19

    maximum = np.nanmax(
        pivot.to_numpy(dtype=float)
    )

    for index, region in enumerate(regions):

        positions = (
            x + (index - 1.5) * width
        )

        values = pivot[
            region
        ].to_numpy(dtype=float)

        valid_mask = np.isfinite(
            values
        )

        bars = ax.bar(
            positions[valid_mask],
            values[valid_mask],
            width=width,
            label=region,
            color=REGION_COLORS[region],
            alpha=0.95,
        )

        for bar, value in zip(
            bars,
            values[valid_mask],
        ):

            ax.text(
                bar.get_x()
                + bar.get_width() / 2,
                bar.get_height()
                + maximum * 0.012,
                f"{value:,.0f}",
                ha="center",
                va="bottom",
                fontsize=9,
                color=TEXT,
            )

    ax.set_xticks(x)

    ax.set_xticklabels(
        genres,
        rotation=20,
        ha="right",
        color=MUTED,
    )

    ax.set_ylabel(
        "Sales (Millions of Units)",
        color=MUTED,
        labelpad=12,
    )

    set_chart_header(
        ax,
        "Top Video Game Genres by Region",
        "Top three genres within each region",
    )

    ax.legend(
        loc="upper right",
        ncol=2,
        frameon=False,
        labelcolor=TEXT,
    )

    ax.set_ylim(
        0,
        maximum * 1.20,
    )

    style_axis(
        ax,
        grid_axis="y",
    )

    fig.subplots_adjust(
        left=0.10,
        right=0.95,
        top=0.83,
        bottom=0.20,
    )

    add_footer(
        fig,
        (
            "Source: VG Sales / VGChartz | "
            "Only Top 3 genres per region are displayed. "
            "Missing combinations are not zero sales."
        ),
    )

    save_figure(
        fig,
        "08_top_genres_by_region.png",
    )


# ============================================================
# 17. VISUALIZATION 09 - REGIONAL PLATFORM HEATMAP
# ============================================================

def plot_platforms_by_region(data):
    """
    Create a heatmap of regional platform sales.

    Important:
        The SQL source contains only the top five
        platforms for each region.

        Missing platform-region combinations
        must be displayed as N/A, not zero.
    """

    logger.info(
        "Creating Regional Platform Heatmap..."
    )

    df = data["regional_platforms"].copy()

    regions = [
        "North America",
        "Europe",
        "Japan",
        "Other",
    ]

    pivot = df.pivot_table(
        index="platform",
        columns="region",
        values="sales_millions",
        aggfunc="sum",
    )

    pivot = pivot.reindex(
        columns=regions
    )

    # Keep missing values as NaN.
    # Never replace missing combinations with zero.

    pivot["total_available"] = pivot.sum(
        axis=1,
        skipna=True,
    )

    pivot = pivot.sort_values(
        "total_available",
        ascending=False,
    )

    pivot = pivot.drop(
        columns="total_available"
    )

    cmap = LinearSegmentedColormap.from_list(
        "gaming_heatmap",
        [
            "#18213A",
            "#2563EB",
            "#7C3AED",
            "#EC4899",
            "#FBBF24",
        ],
    )

    cmap.set_bad(
        color=NA_COLOR
    )

    values = pivot.to_numpy(
        dtype=float
    )

    valid_values = values[
        np.isfinite(values)
    ]

    if len(valid_values) == 0:
        raise ValueError(
            "No valid regional platform sales."
        )

    vmin = 0

    vmax = max(
        float(valid_values.max()),
        1.0,
    )

    norm = Normalize(
        vmin=vmin,
        vmax=vmax,
    )

    fig, ax = plt.subplots(
        figsize=(14, 10),
    )

    heatmap = sns.heatmap(
        pivot,
        annot=False,
        cmap=cmap,
        vmin=vmin,
        vmax=vmax,
        mask=pivot.isna(),
        linewidths=1.5,
        linecolor=BG,
        cbar_kws={
            "label": "Sales (Millions of Units)",
        },
        ax=ax,
    )

    # --------------------------------------------------------
    # Annotate real values and missing combinations.
    # --------------------------------------------------------

    for row_index in range(
        len(pivot.index)
    ):

        for col_index in range(
            len(pivot.columns)
        ):

            value = values[
                row_index,
                col_index,
            ]

            if np.isnan(value):

                label = "N/A"
                text_color = MUTED

            else:

                label = f"{value:,.1f}"

                rgba = cmap(
                    norm(value)
                )

                luminance = (
                    0.2126 * rgba[0]
                    + 0.7152 * rgba[1]
                    + 0.0722 * rgba[2]
                )

                text_color = (
                    BG
                    if luminance > 0.55
                    else TEXT
                )

            ax.text(
                col_index + 0.5,
                row_index + 0.5,
                label,
                ha="center",
                va="center",
                fontsize=10,
                fontweight="bold",
                color=text_color,
            )

    set_chart_header(
        ax,
        "Top Gaming Platforms by Region",
        (
            "Regional sales for platforms appearing "
            "in each region's top five"
        ),
    )

    ax.set_xlabel(
        "Region",
        color=MUTED,
        labelpad=12,
    )

    ax.set_ylabel(
        "Gaming Platform",
        color=MUTED,
        labelpad=12,
    )

    ax.tick_params(
        axis="x",
        rotation=0,
        colors=MUTED,
    )

    ax.tick_params(
        axis="y",
        rotation=0,
        colors=MUTED,
    )

    colorbar = heatmap.collections[0].colorbar

    if colorbar is not None:

        colorbar.ax.tick_params(
            colors=MUTED,
            labelcolor=MUTED,
        )

        colorbar.set_label(
            "Sales (Millions of Units)",
            color=MUTED,
            labelpad=12,
        )

    fig.subplots_adjust(
        left=0.15,
        right=0.94,
        top=0.85,
        bottom=0.15,
    )

    add_footer(
        fig,
        (
            "Source: VG Sales / VGChartz | "
            "N/A = not in regional Top 5; "
            "not equivalent to zero sales."
        ),
    )

    save_figure(
        fig,
        "09_top_platforms_by_region.png",
    )


# ============================================================
# 18. VISUALIZATION 10 - AVERAGE VS MEDIAN
# ============================================================

def plot_average_vs_median(data):
    """
    Compare average and median worldwide sales
    per game record across genres.
    """

    logger.info(
        "Creating Average vs Median Chart..."
    )

    df = data["averages"].copy()

    df = df.sort_values(
        "avg_sales_millions",
        ascending=True,
    )

    genres = df[
        "genre"
    ].tolist()

    averages = pd.to_numeric(
        df["avg_sales_millions"],
        errors="raise",
    ).to_numpy(dtype=float)

    medians = pd.to_numeric(
        df["median_sales_millions"],
        errors="raise",
    ).to_numpy(dtype=float)

    if (
        not np.isfinite(averages).all()
        or not np.isfinite(medians).all()
    ):
        raise ValueError(
            "Invalid average or median sales."
        )

    y = np.arange(
        len(genres)
    )

    height = 0.35

    fig, ax = plt.subplots(
        figsize=(15, 10),
    )

    bars_avg = ax.barh(
        y + height / 2,
        averages,
        height,
        color=CYAN,
        label="Average Sales",
    )

    bars_med = ax.barh(
        y - height / 2,
        medians,
        height,
        color=PURPLE,
        label="Median Sales",
    )

    maximum = max(
        float(averages.max()),
        float(medians.max()),
        0.01,
    )

    ax.set_xlim(
        0,
        maximum * 1.25,
    )

    for bars in [
        bars_avg,
        bars_med,
    ]:

        for bar in bars:

            value = bar.get_width()

            ax.text(
                value + maximum * 0.015,
                bar.get_y()
                + bar.get_height() / 2,
                f"{value:.2f}M",
                ha="left",
                va="center",
                fontsize=9,
                color=TEXT,
            )

    ax.set_yticks(y)

    ax.set_yticklabels(
        genres,
        color=MUTED,
    )

    ax.set_xlabel(
        "Sales per Game Record (Millions of Units)",
        color=MUTED,
        labelpad=12,
    )

    set_chart_header(
        ax,
        "Average vs Median Video Game Sales by Genre",
        "Comparing typical sales and high-selling outliers",
    )

    ax.legend(
        loc="lower right",
        frameon=False,
        labelcolor=TEXT,
    )

    style_axis(
        ax,
        grid_axis="x",
    )

    fig.subplots_adjust(
        left=0.20,
        right=0.95,
        top=0.85,
        bottom=0.12,
    )

    add_footer(fig)

    save_figure(
        fig,
        "10_average_vs_median_sales_by_genre.png",
    )


# ============================================================
# 19. VISUALIZATION PIPELINE
# ============================================================

def generate_all_visualizations():
    """
    Generate all 10 professional visualizations.
    """

    logger.info("=" * 65)

    logger.info(
        "VIDEO GAMES ANALYTICS - VISUALIZATION STARTED"
    )

    logger.info("=" * 65)

    configure_visual_style()

    data = load_analysis_data()

    visualizations = [

        (
            "KPI Dashboard",
            plot_kpi_dashboard,
        ),

        (
            "Top 10 Games",
            plot_top_games,
        ),

        (
            "Top Platforms",
            plot_top_platforms,
        ),

        (
            "Sales by Genre",
            plot_sales_by_genre,
        ),

        (
            "Regional Sales",
            plot_regional_sales,
        ),

        (
            "Top Publishers",
            plot_top_publishers,
        ),

        (
            "Annual Sales",
            plot_annual_sales,
        ),

        (
            "Genres by Region",
            plot_top_genres_by_region,
        ),

        (
            "Platforms by Region",
            plot_platforms_by_region,
        ),

        (
            "Average vs Median",
            plot_average_vs_median,
        ),
    ]

    completed = 0

    generated_files = []

    for name, function in visualizations:

        logger.info("-" * 65)

        logger.info(
            "Generating visualization %02d/%02d: %s",
            completed + 1,
            len(visualizations),
            name,
        )

        function(data)

        completed += 1

    generated_files = sorted(
        DASHBOARD_DIR.glob("*.png")
    )

    logger.info("=" * 65)

    logger.info(
        "Visualizations generated successfully: %s",
        completed,
    )

    logger.info(
        "Output directory: %s",
        DASHBOARD_DIR,
    )

    logger.info("=" * 65)

    print("\n" + "=" * 65)

    print(
        "VIDEO GAMES ANALYTICS - VISUALIZATION REPORT"
    )

    print("=" * 65)

    print(
        f"\nGenerated visualizations: {completed}"
    )

    print(
        f"Output directory: {DASHBOARD_DIR}"
    )

    print("\nPNG files found:")

    for file_path in generated_files:

        print(
            f" - {file_path.name}"
        )

    print("\n" + "=" * 65)

    print(
        "VISUALIZATION PIPELINE COMPLETED SUCCESSFULLY"
    )

    print("=" * 65 + "\n")


# ============================================================
# 20. SCRIPT ENTRY POINT
# ============================================================

def main():
    """
    Run the complete visualization pipeline.
    """

    try:

        generate_all_visualizations()

    except (
        FileNotFoundError,
        ValueError,
        KeyError,
        TypeError,
        OSError,
    ) as exc:

        logger.error(
            "Visualization pipeline failed: %s",
            exc,
        )

        sys.exit(1)


if __name__ == "__main__":
    main()