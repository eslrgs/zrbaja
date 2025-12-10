import detritalpy.detritalFuncs as dFunc
import matplotlib.pyplot as plt

from zrbaja.plotting import plot_age_proportions, plot_kde_distributions, plot_mda_ranges
from zrbaja.processing import get_sample_list, load_age_proportions_data, load_excel_data, load_kde_data


def main():
    """Run complete Baja zircon analysis."""

    # Load Excel data and get samples
    print("Loading data...")
    main_df, main_byid_df, _, _ = load_excel_data(data_path="data/baja_2018_2022.xlsx")
    sample_list = get_sample_list(main_df=main_df, filter_string="SFU")
    ages, errors, num_grains, labels = dFunc.sampleToData(sampleList=sample_list, main_byid_df=main_byid_df, sigma="2sigma")

    # Export KDE and age proportions
    print("Exporting data...")
    dFunc.exportDist(
        ages=ages,
        errors=errors,
        labels=labels,
        exportType="KDE",
        cumulative=False,
        x1=0,
        x2=3500,
        xdif=1,
        bw="optimizedFixed",
        fileName="kde_2018_2022.csv",
        normalize=True,
    )

    dFunc.ageProportionsCSV(
        ages=ages,
        errors=errors,
        numGrains=num_grains,
        labels=labels,
        agebins=[0, 66, 101, 145, 201, 252, 540, 4500],
        fileName="age_proportions_2018_2022.csv",
    )

    # Create plots
    print("Creating plots...")

    # MDA plot and export
    dFunc.MDAtoCSV(
        sampleList=sample_list,
        ages=ages,
        errors=errors,
        numGrains=num_grains,
        labels=labels,
        fileName="mda_2018_2022.csv",
        sortBy="mean",
        barWidth=0.25,
        plotWidth=8,
        plotHeight=5,
        ageColors=["blue", "red", "green"],
        alpha=0.5,
        makePlot=True,
        fillMDACalcs=True,
    )
    plt.savefig("Output/figs/mda_plot.png", dpi=300, bbox_inches="tight")
    print("MDA plot saved to Output/figs/mda_plot.png")

    # MDS analysis
    model = dFunc.MDS_class(
        ages=ages,
        errors=errors,
        labels=labels,
        sampleList=sample_list,
        metric=False,
        criteria="Vmax",
        bw="optimizedFixed",
        n_init="metric",
        max_iter=1000,
        x1=0,
        x2=4500,
        xdif=1,
        min_dim=1,
        max_dim=3,
        dim=2,
    )

    model.MDSplot(
        figsize=(10, 10),
        savePlot=False,
        plotLabels=True,
        plotPie=True,
        pieType="Age",
        pieSize=0.04,
        agebins=[0, 66, 101, 145, 201, 252, 540, 4500],
        agebinsc=["gold", "yellowgreen", "seagreen", "lightblue", "tab:purple", "tab:brown", "firebrick"],
        equalAspect=False,
    )
    plt.savefig("Output/figs/mds_plot.png", dpi=300, bbox_inches="tight")

    # Load exported data for kde and age proportion plots
    mda_df, kdes, kdes_data = load_kde_data()
    age_props = load_age_proportions_data(mda_df=mda_df)

    # KDE plots
    for x1_lim in [50, 0]:
        save_path = f"Output/figs/kde_distributions_{x1_lim}.png"
        plot_kde_distributions(
            kdes=kdes,
            kdes_data=kdes_data,
            mda_df=mda_df,
            x1_lim=x1_lim,
            x2_lim=252,
            figsize=(7, 20),
            save_path=save_path,
        )

    # Age proportions and MDA ranges
    plot_age_proportions(age_props=age_props, figsize=(8, 10), save_fig=True)
    plot_mda_ranges(mda_df=mda_df, filter_string="", figsize=(6, 8), save_fig=True)

    plt.show()


if __name__ == "__main__":
    main()
