from typing import Tuple

import detritalpy.detritalFuncs as dFunc
import pandas as pd


def load_excel_data(data_path: str = "data/baja_2018_2022.xlsx") -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load zircon data from Excel and apply stratigraphic naming.

    Args:
        data_path: Path to Excel data file

    Returns:
        Tuple of (main_df, main_byid_df, samples_df, analyses_df)
    """
    print(f"Loading data from {data_path}...")

    # Load using detritalpy
    main_df, main_byid_df, samples_df, analyses_df = dFunc.loadDataExcel([data_path])

    # Load stratigraphic names from sheet 3
    strat_df = pd.read_excel(data_path, sheet_name=2)
    strat_dict = dict(zip(strat_df.Sample_ID, strat_df.Strat))

    # Apply stratigraphic naming to all dataframes
    for df in [main_df, main_byid_df, samples_df, analyses_df]:
        df.rename(index=strat_dict, inplace=True)
        df.replace({"Sample_ID": strat_dict}, inplace=True)

    print("Data loaded successfully.")
    return main_df, main_byid_df, samples_df, analyses_df


def get_sample_list(main_df: pd.DataFrame, filter_string: str = "SFU") -> list:
    """Get samples with grains matching a filter string.

    Args:
        main_df: Main dataframe with sample information
        filter_string: String to filter sample names (e.g., 'SFU')

    Returns:
        List of sample IDs matching filter
    """
    # Get samples that have grains (Grain_ID != '[]') and match filter
    samples_with_grains = main_df[main_df.astype(str)["Grain_ID"] != "[]"].Sample_ID
    sample_list = [s for s in samples_with_grains if filter_string in s]

    print(f"Found {len(sample_list)} samples matching '{filter_string}'")
    return sample_list


def load_kde_data(
    kde_file: str = "Output/kde_2018_2022.csv", mda_file: str = "Output/mda_2018_2022.csv"
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load KDE data and merge with MDA ages for plotting.

    Args:
        kde_file: Path to KDE CSV file
        mda_file: Path to MDA CSV file

    Returns:
        Tuple of (mda_df, kdes_transposed, kdes_numeric)
    """
    print(f"Loading KDE data from {kde_file}...")

    # Load MDA data
    mda_df = pd.read_csv(mda_file)

    # Load KDE and merge with MDA ages
    kdes = pd.read_csv(kde_file)
    kdes.rename(columns={kdes.columns[0]: "Sample"}, inplace=True)
    kdes = kdes.merge(mda_df[["Sample", "YC2S WM", "YC2S WM 1serr"]], on="Sample", how="left").sort_values("YC2S WM")

    # Transpose: samples as columns, ages as rows
    kdes = kdes.T
    kdes.columns = kdes.iloc[0]  # Use first row as column names
    kdes = kdes.drop(kdes.index[0])  # Drop the 'Sample' row
    kdes["Sample"] = kdes.index

    # Extract numeric age data (exclude MDA rows at end)
    kdes_numeric = kdes.iloc[:-2].apply(pd.to_numeric)

    print("KDE data loaded.")
    return mda_df, kdes, kdes_numeric


def load_age_proportions_data(
    age_props_file: str = "Output/age_proportions_2018_2022.csv", mda_file: str = "Output/mda_2018_2022.csv", mda_df: pd.DataFrame = None
) -> pd.DataFrame:
    """Load and prepare age proportions data for plotting.

    Args:
        age_props_file: Path to age proportions CSV file
        mda_file: Path to MDA CSV file (ignored if mda_df provided)
        mda_df: Optional pre-loaded MDA DataFrame (avoids re-reading file)

    Returns:
        DataFrame with formatted age proportions
    """
    print("Loading age proportions data...")
    age_props = pd.read_csv(age_props_file)
    age_props.rename(columns={"Sample": "Sample_ID"}, inplace=True)

    # Convert to percentages
    proportion_cols = [
        "0-66 Ma (%)",
        "66-101 Ma (%)",
        "101-145 Ma (%)",
        "145-201 Ma (%)",
        "201-252 Ma (%)",
        "252-540 Ma (%)",
        "540-4500 Ma (%)",
    ]
    age_props[proportion_cols] = age_props[proportion_cols] * 100

    # Load or use provided MDA data
    if mda_df is None:
        mda_df = pd.read_csv(mda_file)

    # Merge with MDA data and sort
    mda_df_copy = mda_df.copy()
    mda_df_copy["Sample_ID"] = mda_df_copy["Sample"]
    age_props = (
        age_props.merge(mda_df_copy[["Sample_ID", "YC2S WM", "YC2S WM 1serr"]], how="left", on="Sample_ID")
        .sort_values("YC2S WM", ascending=False)
        .set_index("Sample_ID")
    )

    print("Age proportions data loaded.")
    return age_props[proportion_cols]
