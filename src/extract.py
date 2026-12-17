"""
============================================================
VIDEO GAMES ANALYTICS
EXTRACT MODULE
============================================================

Project : Video Games Analytics
Dataset : Video Game Sales (VG Sales)
Source  : Kaggle / VGChartz

Description:
    Extract video game sales data from a CSV file.

Responsibilities:
    - Locate the raw dataset
    - Validate file existence
    - Load CSV data using Pandas
    - Validate expected columns
    - Check dataset dimensions
    - Report missing values
    - Report duplicate records
    - Display extraction summary
    - Return a Pandas DataFrame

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

RAW_DATA_DIR = BASE_DIR / "data" / "raw"

DATASET_PATH = RAW_DATA_DIR / "vgsales.csv"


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
# 3. VALIDATE DATASET PATH
# ============================================================

def validate_dataset_path(file_path: Path) -> None:
    """
    Validate that the dataset exists and is not empty.

    Parameters
    ----------
    file_path : Path
        Path to the raw CSV dataset.

    Raises
    ------
    FileNotFoundError
        If the dataset does not exist.

    ValueError
        If the dataset is empty.
    """

    logger.info("Checking dataset path...")

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    file_size = file_path.stat().st_size

    if file_size == 0:
        raise ValueError(
            f"Dataset is empty: {file_path}"
        )

    logger.info("Dataset found successfully.")

    logger.info(
        "Dataset size: %.2f MB",
        file_size / (1024 * 1024),
    )


# ============================================================
# 4. LOAD CSV DATASET
# ============================================================

def load_csv_dataset(file_path: Path) -> pd.DataFrame:
    """
    Load the raw video game sales CSV dataset.

    Parameters
    ----------
    file_path : Path
        Path to the CSV file.

    Returns
    -------
    pd.DataFrame
        Raw dataset loaded into memory.
    """

    logger.info("Loading CSV dataset...")

    try:
        df = pd.read_csv(
            file_path,
            encoding="utf-8-sig",
            low_memory=False,
        )

    except (pd.errors.ParserError, UnicodeError) as exc:
        logger.error(
            "Failed to parse CSV dataset: %s",
            exc,
        )
        raise

    except OSError as exc:
        logger.error(
            "Failed to read CSV dataset: %s",
            exc,
        )
        raise

    if df.empty:
        raise ValueError(
            "The loaded dataset contains no records."
        )

    logger.info("CSV dataset loaded successfully.")

    return df


# ============================================================
# 5. VALIDATE DATASET SCHEMA
# ============================================================

def validate_dataset_schema(df: pd.DataFrame) -> None:
    """
    Validate the dataset structure.

    Checks:
        - Expected columns
        - Unexpected columns
        - Duplicate column names
        - Dataset dimensions
    """

    logger.info("Validating dataset schema...")

    if df.columns.duplicated().any():
        duplicated_columns = df.columns[
            df.columns.duplicated()
        ].tolist()

        raise ValueError(
            f"Duplicate column names: {duplicated_columns}"
        )

    missing_columns = [
        column
        for column in EXPECTED_COLUMNS
        if column not in df.columns
    ]

    unexpected_columns = [
        column
        for column in df.columns
        if column not in EXPECTED_COLUMNS
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if unexpected_columns:
        logger.warning(
            "Unexpected columns detected: %s",
            unexpected_columns,
        )

    logger.info("Dataset schema validated successfully.")

    logger.info(
        "Dataset dimensions: %s rows x %s columns",
        df.shape[0],
        df.shape[1],
    )


# ============================================================
# 6. DATA QUALITY REPORT
# ============================================================

def generate_data_quality_report(df: pd.DataFrame) -> None:
    """
    Generate an initial data quality report.

    Checks:
        - Missing values
        - Complete duplicate rows
        - Data types
        - Dataset dimensions

    This function does not modify the dataset.
    """

    logger.info("Generating data quality report...")

    print("\n" + "=" * 65)
    print("VIDEO GAMES ANALYTICS - DATA QUALITY REPORT")
    print("=" * 65)

    print("\n1. DATASET DIMENSIONS")
    print(f"Rows    : {df.shape[0]:,}")
    print(f"Columns : {df.shape[1]}")

    print("\n2. COLUMN NAMES")

    for index, column in enumerate(df.columns, start=1):
        print(f"{index:02d}. {column}")

    print("\n3. DATA TYPES")
    print(df.dtypes.to_string())

    print("\n4. MISSING VALUES")

    missing_values = df.isna().sum()

    print(missing_values.to_string())

    total_missing = int(missing_values.sum())

    print(f"\nTotal missing values: {total_missing:,}")

    print("\n5. COMPLETE DUPLICATE RECORDS")

    duplicate_count = int(df.duplicated().sum())

    print(f"Duplicate records: {duplicate_count:,}")

    print("\n6. SALES SUMMARY")

    sales_columns = [
        "NA_Sales",
        "EU_Sales",
        "JP_Sales",
        "Other_Sales",
        "Global_Sales",
    ]

    print(
        df[sales_columns]
        .describe()
        .round(4)
        .to_string()
    )

    print("\n7. FIRST FIVE RECORDS")

    print(
        df.head(5).to_string(index=False)
    )

    print("\n" + "=" * 65)
    print("DATA QUALITY REPORT COMPLETED")
    print("=" * 65 + "\n")


# ============================================================
# 7. MAIN EXTRACTION FUNCTION
# ============================================================

def extract_data(
    file_path: Path = DATASET_PATH,
    generate_report: bool = True,
) -> pd.DataFrame:
    """
    Execute the complete extraction process.

    Steps:
        1. Validate dataset path
        2. Load CSV dataset
        3. Validate dataset schema
        4. Generate data quality report
        5. Return raw DataFrame

    Parameters
    ----------
    file_path : Path
        Path to the source dataset.

    generate_report : bool
        Whether to display the quality report.

    Returns
    -------
    pd.DataFrame
        Extracted raw dataset.
    """

    file_path = Path(file_path)

    logger.info("=" * 60)
    logger.info("VIDEO GAMES ANALYTICS - EXTRACTION STARTED")
    logger.info("=" * 60)

    validate_dataset_path(file_path)

    df = load_csv_dataset(file_path)

    validate_dataset_schema(df)

    if generate_report:
        generate_data_quality_report(df)

    logger.info(
        "Extraction completed successfully."
    )

    logger.info(
        "Total extracted records: %s",
        f"{len(df):,}",
    )

    logger.info("=" * 60)

    return df


# ============================================================
# 8. SCRIPT ENTRY POINT
# ============================================================

def main() -> None:
    """
    Run the extraction pipeline.
    """

    try:
        extract_data()

    except (
        FileNotFoundError,
        ValueError,
        OSError,
        pd.errors.ParserError,
        UnicodeError,
    ) as exc:

        logger.error(
            "Extraction failed: %s",
            exc,
        )

        sys.exit(1)


if __name__ == "__main__":
    main()