"""
============================================================
VIDEO GAMES ANALYTICS
TRANSFORM MODULE
============================================================

Project : Video Games Analytics
Dataset : Video Game Sales (VG Sales)
Source  : Kaggle / VGChartz

Description:
    Clean, validate and transform video game sales data.

Responsibilities:
    - Extract data using src/extract.py
    - Clean text columns
    - Handle missing values
    - Convert data types
    - Validate sales values
    - Identify business duplicates
    - Remove the confirmed duplicate
    - Preserve conflicting business records
    - Generate a transformation report
    - Export cleaned data to CSV

============================================================
"""

from pathlib import Path
import logging
import sys

import pandas as pd


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"

OUTPUT_FILE = PROCESSED_DATA_DIR / "vgsales_clean.csv"


# ============================================================
# 2. IMPORT EXTRACTION MODULE
# ============================================================

try:
    from .extract import extract_data

except ImportError:
    from extract import extract_data


# ============================================================
# 3. LOGGING CONFIGURATION
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    stream=sys.stdout,
)

logger = logging.getLogger(__name__)


# ============================================================
# 4. COLUMN CONFIGURATION
# ============================================================

TEXT_COLUMNS = [
    "Name",
    "Platform",
    "Genre",
    "Publisher",
]

SALES_COLUMNS = [
    "NA_Sales",
    "EU_Sales",
    "JP_Sales",
    "Other_Sales",
    "Global_Sales",
]

BUSINESS_KEY_COLUMNS = [
    "Name",
    "Platform",
    "Year",
]

EXPECTED_COLUMNS = [
    "Rank",
    "Name",
    "Platform",
    "Year",
    "Genre",
    "Publisher",
    "NA_Sales",
    "EU_Sales",
    "JP_Sales",
    "Other_Sales",
    "Global_Sales",
]


# ============================================================
# 5. VALIDATE INPUT DATAFRAME
# ============================================================

def validate_input_dataframe(df: pd.DataFrame) -> None:
    """
    Validate the input DataFrame before transformation.
    """

    logger.info("Validating input DataFrame...")

    if not isinstance(df, pd.DataFrame):
        raise TypeError(
            "Input data must be a Pandas DataFrame."
        )

    if df.empty:
        raise ValueError(
            "Input DataFrame is empty."
        )

    if df.columns.duplicated().any():
        raise ValueError(
            "Input DataFrame contains duplicate column names."
        )

    missing_columns = [
        column
        for column in EXPECTED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    logger.info("Input DataFrame validated successfully.")


# ============================================================
# 6. CLEAN TEXT COLUMNS
# ============================================================

def clean_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean text columns.

    Operations:
        - Convert values to Pandas string type
        - Remove leading and trailing whitespace
        - Normalize repeated whitespace
        - Convert empty strings to missing values
    """

    logger.info("Cleaning text columns...")

    df = df.copy()

    for column in TEXT_COLUMNS:

        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .str.replace(
                r"\s+",
                " ",
                regex=True,
            )
        )

        df[column] = df[column].replace(
            "",
            pd.NA,
        )

    logger.info("Text columns cleaned successfully.")

    return df


# ============================================================
# 7. HANDLE MISSING VALUES
# ============================================================

def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Handle missing values.

    Rules:
        - Publisher: replace missing values with Unknown
        - Year: preserve missing values
        - Name, Platform, Genre: reject missing values
    """

    logger.info("Handling missing values...")

    df = df.copy()

    missing_publishers = int(
        df["Publisher"].isna().sum()
    )

    df["Publisher"] = df["Publisher"].fillna(
        "Unknown"
    )

    logger.info(
        "Missing publishers replaced: %s",
        missing_publishers,
    )

    missing_years = int(
        df["Year"].isna().sum()
    )

    logger.info(
        "Missing years preserved: %s",
        missing_years,
    )

    required_columns = [
        "Name",
        "Platform",
        "Genre",
    ]

    missing_required = df[
        required_columns
    ].isna().any(axis=1)

    if missing_required.any():

        invalid_count = int(
            missing_required.sum()
        )

        raise ValueError(
            f"{invalid_count} records contain missing "
            "required text values."
        )

    logger.info("Missing values handled successfully.")

    return df


# ============================================================
# 8. CONVERT DATA TYPES
# ============================================================

def convert_data_types(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert columns to appropriate data types.

    Rules:
        - Rank: integer
        - Year: nullable integer
        - Sales columns: float
    """

    logger.info("Converting data types...")

    df = df.copy()

    rank_values = pd.to_numeric(
        df["Rank"],
        errors="raise",
    )

    if rank_values.isna().any():
        raise ValueError(
            "Rank contains missing values."
        )

    if (
        (rank_values % 1 != 0).any()
        or (rank_values <= 0).any()
    ):
        raise ValueError(
            "Rank must contain positive integers."
        )

    df["Rank"] = rank_values.astype("int64")

    year_values = pd.to_numeric(
        df["Year"],
        errors="raise",
    )

    invalid_years = (
        year_values.notna()
        & (
            (year_values % 1 != 0)
            | (year_values < 1950)
            | (year_values > 2100)
        )
    )

    if invalid_years.any():
        raise ValueError(
            "Year contains invalid values."
        )

    df["Year"] = year_values.astype("Int64")

    for column in SALES_COLUMNS:

        df[column] = pd.to_numeric(
            df[column],
            errors="raise",
        ).astype("float64")

    logger.info("Data types converted successfully.")

    return df


# ============================================================
# 9. VALIDATE SALES VALUES
# ============================================================

def validate_sales_values(df: pd.DataFrame) -> None:
    """
    Validate regional and global sales.

    Checks:
        - No missing sales values
        - No negative sales values
        - Regional and global sales consistency

    Sales are expressed in millions of units.

    Small differences are expected because source
    sales figures are rounded.
    """

    logger.info("Validating sales values...")

    missing_sales = int(
        df[SALES_COLUMNS].isna().sum().sum()
    )

    if missing_sales > 0:
        raise ValueError(
            f"Missing sales values detected: {missing_sales}"
        )

    negative_values = (
        df[SALES_COLUMNS] < 0
    ).sum()

    total_negative = int(
        negative_values.sum()
    )

    if total_negative > 0:
        raise ValueError(
            f"Negative sales values detected: {total_negative}"
        )

    regional_sales = df[
        [
            "NA_Sales",
            "EU_Sales",
            "JP_Sales",
            "Other_Sales",
        ]
    ].sum(axis=1)

    differences = (
        df["Global_Sales"] - regional_sales
    ).abs()

    # Source sales values are rounded to two decimals.
    tolerance = 0.020001

    inconsistent_records = int(
        (differences > tolerance).sum()
    )

    logger.info(
        "Maximum sales difference: %.4f",
        differences.max(),
    )

    logger.info(
        "Average sales difference: %.4f",
        differences.mean(),
    )

    logger.info(
        "Records exceeding tolerance: %s",
        inconsistent_records,
    )

    if inconsistent_records > 0:
        raise ValueError(
            f"{inconsistent_records} records have "
            "inconsistent sales values."
        )

    logger.info("Sales validation completed successfully.")


# ============================================================
# 10. HANDLE BUSINESS DUPLICATES
# ============================================================

def handle_business_duplicates(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Handle known business duplicates.

    Rules:
        1. Identify records sharing Name, Platform and Year.
        2. Remove the confirmed duplicate Metroid Prime row.
        3. Preserve conflicting Madden NFL 13 records.
        4. Preserve other unresolved business duplicates.

    Rank is excluded from the duplicate comparison because
    it represents source ranking rather than game identity.
    """

    logger.info("Checking business duplicates...")

    df = df.copy()

    business_duplicates = df.duplicated(
        subset=BUSINESS_KEY_COLUMNS,
        keep=False,
    )

    logger.info(
        "Records involved in business duplicates: %s",
        int(business_duplicates.sum()),
    )

    # --------------------------------------------------------
    # Confirmed duplicate: Wii de Asobu: Metroid Prime
    # --------------------------------------------------------

    metroid_mask = (
        df["Name"].eq(
            "Wii de Asobu: Metroid Prime"
        )
        & df["Platform"].eq("Wii")
        & df["Year"].isna()
        & df["Genre"].eq("Shooter")
        & df["Publisher"].eq("Nintendo")
        & df["NA_Sales"].eq(0.00)
        & df["EU_Sales"].eq(0.00)
        & df["JP_Sales"].eq(0.02)
        & df["Other_Sales"].eq(0.00)
        & df["Global_Sales"].eq(0.02)
    )

    metroid_records = df.loc[
        metroid_mask
    ].sort_values("Rank")

    removed_count = 0

    if len(metroid_records) > 1:

        indexes_to_remove = (
            metroid_records.index[1:]
        )

        removed_count = len(
            indexes_to_remove
        )

        df = df.drop(
            index=indexes_to_remove
        )

    logger.info(
        "Confirmed Metroid Prime duplicates removed: %s",
        removed_count,
    )

    # --------------------------------------------------------
    # Preserve Madden NFL 13 conflicting records
    # --------------------------------------------------------

    madden_mask = (
        df["Name"].eq("Madden NFL 13")
        & df["Platform"].eq("PS3")
        & df["Year"].eq(2012).fillna(False)
    )

    logger.info(
        "Madden NFL 13 PS3 records preserved: %s",
        int(madden_mask.sum()),
    )

    # --------------------------------------------------------
    # Report remaining business duplicates
    # --------------------------------------------------------

    remaining_duplicates = df.duplicated(
        subset=BUSINESS_KEY_COLUMNS,
        keep=False,
    )

    remaining_count = int(
        remaining_duplicates.sum()
    )

    logger.info(
        "Remaining records involved in business duplicates: %s",
        remaining_count,
    )

    if remaining_count > 0:

        logger.warning(
            "Unresolved business duplicates remain. "
            "They are preserved for further review."
        )

    df = df.reset_index(drop=True)

    logger.info("Business duplicate handling completed.")

    return df


# ============================================================
# 11. VALIDATE TRANSFORMED DATA
# ============================================================

def validate_transformed_data(df: pd.DataFrame) -> None:
    """
    Validate the transformed dataset before export.
    """

    logger.info("Validating transformed dataset...")

    if df.empty:
        raise ValueError(
            "Transformed dataset is empty."
        )

    if df["Rank"].duplicated().any():
        logger.warning(
            "Duplicate Rank values detected."
        )

    missing_required = df[
        [
            "Rank",
            "Name",
            "Platform",
            "Genre",
            "Publisher",
        ]
    ].isna().sum().sum()

    if missing_required > 0:
        raise ValueError(
            "Missing required values remain after transformation."
        )

    if str(df["Year"].dtype) != "Int64":
        raise TypeError(
            "Year must use Pandas nullable Int64 type."
        )

    if df.duplicated().any():
        raise ValueError(
            "Complete duplicate records remain."
        )

    validate_sales_values(df)

    logger.info(
        "Transformed dataset validated successfully."
    )


# ============================================================
# 12. GENERATE TRANSFORMATION REPORT
# ============================================================

def generate_transformation_report(
    original_df: pd.DataFrame,
    transformed_df: pd.DataFrame,
) -> None:
    """
    Display transformation results.
    """

    print("\n" + "=" * 65)
    print("VIDEO GAMES ANALYTICS - TRANSFORMATION REPORT")
    print("=" * 65)

    original_rows = len(original_df)

    transformed_rows = len(transformed_df)

    removed_rows = (
        original_rows - transformed_rows
    )

    print("\n1. DATASET DIMENSIONS")

    print(f"Original rows    : {original_rows:,}")
    print(f"Transformed rows : {transformed_rows:,}")
    print(f"Removed rows     : {removed_rows:,}")

    print("\n2. MISSING VALUES")

    print(
        transformed_df.isna()
        .sum()
        .to_string()
    )

    print("\n3. DATA TYPES")

    print(
        transformed_df.dtypes.to_string()
    )

    print("\n4. DUPLICATE RECORDS")

    print(
        "Complete duplicates:",
        int(transformed_df.duplicated().sum()),
    )

    print(
        "Business duplicate groups:",
        transformed_df.loc[
            transformed_df.duplicated(
                subset=BUSINESS_KEY_COLUMNS,
                keep=False,
            ),
            BUSINESS_KEY_COLUMNS,
        ].drop_duplicates().shape[0],
    )

    print("\n5. SALES SUMMARY")

    print(
        transformed_df[SALES_COLUMNS]
        .describe()
        .round(4)
        .to_string()
    )

    print("\n6. FIRST FIVE CLEANED RECORDS")

    print(
        transformed_df.head(5)
        .to_string(index=False)
    )

    print("\n" + "=" * 65)
    print("TRANSFORMATION REPORT COMPLETED")
    print("=" * 65 + "\n")


# ============================================================
# 13. EXPORT CLEANED DATASET
# ============================================================

def export_cleaned_data(
    df: pd.DataFrame,
    output_path: Path = OUTPUT_FILE,
) -> Path:
    """
    Export transformed data to CSV.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned dataset.

    output_path : Path
        Destination CSV file.

    Returns
    -------
    Path
        Exported file path.
    """

    logger.info("Exporting cleaned dataset...")

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8",
        na_rep="",
    )

    logger.info(
        "Cleaned dataset exported to: %s",
        output_path,
    )

    logger.info(
        "Exported records: %s",
        f"{len(df):,}",
    )

    return output_path


# ============================================================
# 14. MAIN TRANSFORMATION FUNCTION
# ============================================================

def transform_data(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Execute the complete transformation process.

    Steps:
        1. Validate input
        2. Clean text columns
        3. Handle missing values
        4. Convert data types
        5. Validate sales
        6. Handle business duplicates
        7. Validate transformed data

    Returns
    -------
    pd.DataFrame
        Cleaned dataset.
    """

    logger.info("=" * 60)
    logger.info("VIDEO GAMES ANALYTICS - TRANSFORMATION STARTED")
    logger.info("=" * 60)

    validate_input_dataframe(df)

    transformed_df = clean_text_columns(df)

    transformed_df = handle_missing_values(
        transformed_df
    )

    transformed_df = convert_data_types(
        transformed_df
    )

    validate_sales_values(
        transformed_df
    )

    transformed_df = handle_business_duplicates(
        transformed_df
    )

    validate_transformed_data(
        transformed_df
    )

    logger.info(
        "Transformation completed successfully."
    )

    logger.info(
        "Final records: %s",
        f"{len(transformed_df):,}",
    )

    logger.info("=" * 60)

    return transformed_df


# ============================================================
# 15. SCRIPT ENTRY POINT
# ============================================================

def main() -> None:
    """
    Run the complete extraction and transformation workflow.
    """

    try:

        logger.info(
            "Starting Video Games Analytics ETL workflow..."
        )

        # Extract raw dataset without repeating the full report.
        original_df = extract_data(
            generate_report=False
        )

        # Transform dataset.
        transformed_df = transform_data(
            original_df
        )

        # Display transformation report.
        generate_transformation_report(
            original_df,
            transformed_df,
        )

        # Export cleaned dataset.
        export_cleaned_data(
            transformed_df
        )

        logger.info(
            "Extraction and transformation completed successfully."
        )

    except (
        FileNotFoundError,
        ValueError,
        TypeError,
        OSError,
        pd.errors.ParserError,
        UnicodeError,
    ) as exc:

        logger.error(
            "ETL workflow failed: %s",
            exc,
        )

        sys.exit(1)


if __name__ == "__main__":
    main()