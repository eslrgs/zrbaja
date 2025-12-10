from typing import Optional, Tuple

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
from scipy.signal import find_peaks

# Configure matplotlib for PDF output
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42


def plot_kde_distributions(
    kdes: pd.DataFrame,
    kdes_data: pd.DataFrame,
    mda_df: pd.DataFrame,
    x1_lim: int = 50,
    x2_lim: int = 252,
    save_path: Optional[str] = None,
    save_fig: bool = False,
    figsize: Tuple[int, int] = (7, 20),
) -> Tuple[plt.Figure, plt.Axes, list, list]:
    """Create split-axis KDE plots for all systems with geological time periods.

    Args:
        kdes: Transposed KDE dataframe with samples as columns
        kdes_data: Numeric KDE data for plotting
        mda_df: MDA dataframe with sample information
        x1_lim: Lower x-axis limit for left plot
        x2_lim: Upper x-axis limit for left plot (lower for right plot)
        save_path: Optional path to save figure
        save_fig: If True, saves to Output/figs/kde_distributions.png
        figsize: Figure size (width, height)

    Returns:
        Tuple of (figure, axes, units, age_peaks)
    """
    print("Creating KDE distribution plots...")
    systems = kdes_data.columns[:-1]
    fig, ax = plt.subplots(figsize=figsize, nrows=len(systems), sharey=True, ncols=2)

    units = []
    age_peaks = []

    # Pre-extract sample ages once
    sample_ages = kdes_data.Sample

    for no, unit in enumerate(systems):
        # Get MDA values
        mda = round(kdes[unit][-2], 1)
        unc = round(kdes[unit][-1], 1)
        n_samples = mda_df.loc[mda_df["Sample"] == unit, "N"].values[0]

        # Get KDE values once
        kde_values = kdes_data[unit]

        # Plot on both axes
        ax[no, 0].plot(sample_ages, kde_values, "k", lw=1.5, zorder=1)
        ax[no, 1].plot(sample_ages, kde_values * 100, "k", lw=1.5, label=f"{unit}\nYGC2σ: {mda}±{unc} Ma\nn = {n_samples}", zorder=1)

        # Configure legend
        legend = ax[no, 1].legend(loc="upper right", handlelength=0, borderpad=0.1, fontsize=12)
        legend.get_frame().set_linewidth(0)
        for t in legend.get_texts():
            t.set_ha("right")

        # Add MDA shading
        ax[no, 0].axvspan(mda - unc, mda + unc, color="grey")

        # Set axis limits
        ax[no, 0].set_ylim(0, kde_values.max() + 0.02)
        ax[no, 0].set_xlim(x1_lim, x2_lim)
        ax[no, 1].set_xlim(x2_lim, 2500)
        ax[no, 1].set_xticks([1000, 2000])

        # Remove y-ticks
        ax[no, 0].set_yticks([])
        ax[no, 1].set_yticks([])

        # Add boundary markers
        ax[no, 0].axvspan(251, 252, color="k")
        ax[no, 0].axvspan(252, 253, color="k")

        # Fill areas
        ax[no, 0].fill_between(sample_ages, 0, kde_values, color="white")
        ax[no, 1].fill_between(sample_ages, 0, kde_values * 100, color="white")

        # Find and plot peaks
        peaks, _ = find_peaks(kde_values, prominence=0.005)
        peak_values = kde_values.iloc[peaks]
        ax[no, 0].plot(peaks, peak_values, "o", color="white", markeredgecolor="k", mew=2, zorder=10)

        units.append(unit)
        age_peaks.append(peaks)

        # Add geological time period shading
        _add_time_period_shading(ax[no, 0], ax[no, 1])

        # Annotate peaks
        for i, peak in enumerate(peaks):
            ax[no, 0].annotate(peak, (peak, peak_values.iloc[i] + 0.01))
            ax[no, 1].annotate(peak, (peak, peak_values.iloc[i]))

        # Remove x-tick labels except for last row
        if no < len(systems) - 1:
            ax[no, 0].xaxis.set_ticklabels([])
            ax[no, 1].xaxis.set_ticklabels([])

    # Add labels
    fig.supylabel("relative probability", x=0.09)
    fig.supxlabel("age (Ma)", y=0.1, x=0.52)
    plt.subplots_adjust(wspace=0, hspace=0.2)

    if save_fig and not save_path:
        save_path = "Output/figs/kde_distributions.png"

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches="tight")
        print(f"KDE plot saved to {save_path}")

    print("KDE distribution plotting complete.")
    return fig, ax, units, age_peaks


def plot_age_proportions(
    age_props: pd.DataFrame, figsize: Tuple[int, int] = (5, 7), save_path: Optional[str] = None, save_fig: bool = False, colors: list = None
) -> Tuple[plt.Figure, plt.Axes]:
    """Create stacked horizontal bar chart of age proportions.

    Args:
        age_props: DataFrame with age proportions by sample
        figsize: Figure size (width, height)
        save_path: Optional path to save figure
        save_fig: If True, saves to Output/figs/age_proportions.png
        colors: Colors for geological time periods

    Returns:
        Tuple of (figure, axes)
    """
    if colors is None:
        colors = ["gold", "yellowgreen", "seagreen", "lightblue", "tab:purple", "tab:brown", "firebrick"]

    print("Creating age proportions bar chart...")
    fig, ax = plt.subplots(figsize=figsize)

    age_props.plot.barh(stacked=True, color=colors, ax=ax)
    ax.set(xlabel="proportion (%)", xlim=(0, 100), ylim=(-0.75, 16.65), ylabel="")
    ax.legend(fontsize=9, loc="lower left")
    plt.tight_layout()

    if save_fig and not save_path:
        save_path = "Output/figs/age_proportions.png"

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches="tight")
        print(f"Age proportions plot saved to {save_path}")

    print("Age proportions plotting complete.")
    return fig, ax


def plot_mda_ranges(
    mda_df: pd.DataFrame,
    filter_string: str = "",
    figsize: Tuple[int, int] = (5, 4),
    save_path: Optional[str] = None,
    save_fig: bool = False,
    reference_ages: list = None,
) -> None:
    """Plot MDA ranges with error bars for filtered samples.

    Args:
        mda_df: DataFrame with MDA values
        filter_string: String to filter sample names
        figsize: Figure size (width, height)
        save_path: Optional path to save figure
        save_fig: If True, saves to Output/figs/mda_ranges.png
        reference_ages: Reference ages for vertical lines (Ma)
    """
    if reference_ages is None:
        reference_ages = [61.6, 66, 72.1, 83.6, 86.3, 89.8]

    print("Creating MDA ranges plot...")
    mda_df = mda_df.sort_values("YC2S WM")
    mda_filtered = mda_df[mda_df.Sample.str.contains(filter_string)]

    plt.figure(figsize=figsize)

    plt.plot(mda_filtered["YC2S WM"], mda_filtered.Sample, "o", color="k")
    plt.errorbar(
        mda_filtered["YC2S WM"],
        mda_filtered.Sample,
        xerr=mda_filtered["YC2S WM 1serr"],
        fmt="o",
        markersize=0.0,
        elinewidth=10,
        color="grey",
    )

    plt.ylabel("sample")
    plt.xlabel("age (Ma)")
    plt.xlim(59, 95)
    plt.ylim(-1, 17)

    # Add reference lines
    for age in reference_ages:
        if age == 66:
            plt.vlines(age, -2, 39, "k", color="tab:orange", lw=2, zorder=0)
        else:
            plt.vlines(age, -2, 39, "k", lw=1, zorder=0)

    plt.tight_layout()

    if save_fig and not save_path:
        save_path = "Output/figs/mda_ranges.png"

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches="tight")
        print(f"MDA ranges plot saved to {save_path}")

    print("MDA ranges plotting complete.")


def _add_time_period_shading(ax_left: plt.Axes, ax_right: plt.Axes) -> None:
    """Add geological time period shading to split axes.

    Args:
        ax_left: Left axis (younger ages)
        ax_right: Right axis (older ages)
    """
    # Left axis (0-252 Ma)
    ax_left.axvspan(0, 66, alpha=0.6, color="tab:orange", zorder=0)
    ax_left.axvspan(66, 100.5, alpha=0.6, color="yellowgreen", zorder=0)
    ax_left.axvspan(100.5, 145, alpha=0.6, color="seagreen", zorder=0)
    ax_left.axvspan(145, 201, alpha=0.6, color="lightblue", zorder=0)
    ax_left.axvspan(201, 252, alpha=0.6, color="tab:purple", zorder=0)

    # Right axis (252-2500 Ma)
    ax_right.axvspan(252, 541, alpha=0.6, color="tab:brown", zorder=0)
    ax_right.axvspan(541, 2500, alpha=0.6, color="firebrick", zorder=0)
