"""
============================================================
VIDEO GAMES ANALYTICS
LOAD MODULE
============================================================

Project : Video Games Analytics
Dataset : Video Game Sales (VG Sales)
Database: PostgreSQL
Table   : public.video_game_sales

Description:
    Load cleaned video game sales data into PostgreSQL.

Responsibilities:
    - Locate the cleaned CSV dataset
    - Validate dataset structure
    - Validate data quality
    - Connect to PostgreSQL
    - Verify database table structure
    - Load records using batch inserts
    - Prevent duplicate records
    - Handle database transactions
    - Verify loaded records
    - Generate a loading report

============================================================
"""

from pathlib import Path
import logging
import os
import sys
import time

import pandas as pd
import psycopg
from psycopg import sql


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"

INPUT_FILE = PROCESSED_DATA_DIR / "vgsales_clean.csv"

DATABASE_NAME = os.getenv(
    "PGDATABASE",
    "video_games_analytics",
)

DATABASE_HOST = os.getenv(
    "PGHOST",
    "",
)

DATABASE_PORT = os.getenv(
    "PGPORT",
    "5432",
)

DATABASE_USER = os.getenv(
    "PGUSER",
    "",
)

DATABASE_PASSWORD = os.getenv(
    "PGPASSWORD",
    "",
)

DATABASE_SCHEMA = "public"

DATABASE_TABLE = "video_game_sales"

BATCH_SIZE = 1000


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
# 3. COLUMN CONFIGURATION
# ============================================================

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

COLUMN_MAPPING = {
    "Rank": "rank",
    "Name": "name",
    "Platform": "platform",
    "Year": "release_year",
    "Genre": "genre",
    "Publisher": "publisher",
    "NA_Sales": "na_sales",
    "EU_Sales": "eu_sales",
    "JP_Sales": "jp_sales",
    "Other_Sales": "other_sales",
    "Global_Sales": "global_sales",
}

DATABASE_COLUMNS = list(
    COLUMN_MAPPING.values()
)

SALES_COLUMNS = [
    "na_sales",
    "eu_sales",
    "jp_sales",
    "other_sales",
    "global_sales",
]


# ============================================================
# 4. VALIDATE INPUT FILE
# ============================================================

def validate_input_file(file_path: Path) -> None:
    """
    Verify that the cleaned CSV file exists
    and contains data.
    """

    logger.info("Checking cleaned dataset path...")

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Cleaned dataset not found: {file_path}"
        )

    file_size = file_path.stat().st_size

    if file_size == 0:
        raise ValueError(
            "Cleaned dataset is empty."
        )

    logger.info(
        "Cleaned dataset found: %s",
        file_path,
    )

    logger.info(
        "Dataset size: %.2f MB",
        file_size / (1024 * 1024),
    )


# ============================================================
# 5. LOAD CLEANED CSV
# ============================================================

def load_cleaned_csv(
    file_path: Path = INPUT_FILE,
) -> pd.DataFrame:
    """
    Read the cleaned CSV dataset.

    Returns
    -------
    pd.DataFrame
        Cleaned dataset ready for validation.
    """

    logger.info("Reading cleaned CSV dataset...")

    validate_input_file(file_path)

    df = pd.read_csv(
        file_path,
        encoding="utf-8",
        low_memory=False,
    )

    if df.empty:
        raise ValueError(
            "Cleaned CSV contains no records."
        )

    logger.info(
        "Cleaned CSV loaded successfully."
    )

    logger.info(
        "Records found: %s",
        f"{len(df):,}",
    )

    return df


# ============================================================
# 6. VALIDATE DATASET STRUCTURE
# ============================================================

def validate_dataset_structure(
    df: pd.DataFrame,
) -> None:
    """
    Validate expected CSV columns.
    """

    logger.info("Validating dataset structure...")

    if df.columns.duplicated().any():
        raise ValueError(
            "Duplicate column names detected."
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
            f"Missing columns: {missing_columns}"
        )

    if unexpected_columns:
        raise ValueError(
            f"Unexpected columns: {unexpected_columns}"
        )

    logger.info(
        "Dataset structure validated: %s columns.",
        len(EXPECTED_COLUMNS),
    )


# ============================================================
# 7. PREPARE DATABASE DATA
# ============================================================

def prepare_database_data(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Prepare the cleaned dataset for PostgreSQL.

    Operations:
        - Rename columns
        - Validate numeric fields
        - Convert Rank to integer
        - Convert Year to nullable integer
        - Validate required text fields
        - Validate sales values
        - Detect duplicate primary keys
    """

    logger.info("Preparing data for PostgreSQL...")

    df = df.copy()

    validate_dataset_structure(df)

    # --------------------------------------------------------
    # Rename columns
    # --------------------------------------------------------

    df = df.rename(
        columns=COLUMN_MAPPING
    )

    df = df[DATABASE_COLUMNS]

    # --------------------------------------------------------
    # Validate Rank
    # --------------------------------------------------------

    rank_values = pd.to_numeric(
        df["rank"],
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

    df["rank"] = rank_values.astype("int64")

    # --------------------------------------------------------
    # Validate primary key uniqueness
    # --------------------------------------------------------

    duplicate_ranks = int(
        df["rank"].duplicated().sum()
    )

    if duplicate_ranks > 0:
        raise ValueError(
            f"Duplicate Rank values: {duplicate_ranks}"
        )

    # --------------------------------------------------------
    # Convert release year
    # --------------------------------------------------------

    year_values = pd.to_numeric(
        df["release_year"],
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
            "Invalid release years detected."
        )

    df["release_year"] = year_values.astype(
        "Int64"
    )

    # --------------------------------------------------------
    # Validate required text fields
    # --------------------------------------------------------

    text_columns = [
        "name",
        "platform",
        "genre",
        "publisher",
    ]

    for column in text_columns:

        if df[column].isna().any():
            raise ValueError(
                f"Missing values in column: {column}"
            )

        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
        )

        if df[column].eq("").any():
            raise ValueError(
                f"Empty strings in column: {column}"
            )

    if df["platform"].str.len().gt(30).any():
        raise ValueError(
            "Platform exceeds VARCHAR(30)."
        )

    if df["genre"].str.len().gt(100).any():
        raise ValueError(
            "Genre exceeds VARCHAR(100)."
        )

    # --------------------------------------------------------
    # Validate sales columns
    # --------------------------------------------------------

    for column in SALES_COLUMNS:

        df[column] = pd.to_numeric(
            df[column],
            errors="raise",
        )

        if df[column].isna().any():
            raise ValueError(
                f"Missing sales values in {column}"
            )

        if (df[column] < 0).any():
            raise ValueError(
                f"Negative sales values in {column}"
            )

        if (df[column] >= 100000000).any():
            raise ValueError(
                f"Sales value exceeds NUMERIC(10,2) "
                f"in {column}"
            )

        # PostgreSQL stores sales with two decimals.
        if (
            (df[column] - df[column].round(2))
            .abs()
            .gt(1e-8)
            .any()
        ):
            raise ValueError(
                f"Sales values have more than "
                f"two decimal places in {column}"
            )

        df[column] = df[column].round(2)

    logger.info(
        "Data preparation completed successfully."
    )

    logger.info(
        "Records ready for loading: %s",
        f"{len(df):,}",
    )

    return df


# ============================================================
# 8. DATABASE CONNECTION
# ============================================================

def get_database_connection():
    """
    Establish a PostgreSQL connection.

    Uses local PostgreSQL defaults unless
    environment variables are configured.
    """

    logger.info(
        "Connecting to PostgreSQL database: %s",
        DATABASE_NAME,
    )

    connection_parameters = {
        "dbname": DATABASE_NAME,
        "port": DATABASE_PORT,
        "connect_timeout": 10,
    }

    if DATABASE_HOST:
        connection_parameters["host"] = DATABASE_HOST

    if DATABASE_USER:
        connection_parameters["user"] = DATABASE_USER

    if DATABASE_PASSWORD:
        connection_parameters["password"] = DATABASE_PASSWORD

    connection = psycopg.connect(
        **connection_parameters
    )

    logger.info(
        "PostgreSQL connection established successfully."
    )

    return connection


# ============================================================
# 9. VERIFY DATABASE TABLE
# ============================================================

def verify_database_table(
    connection,
) -> None:
    """
    Verify that the destination table exists
    and contains the expected columns.
    """

    logger.info("Verifying destination table...")

    query = """
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = %s
          AND table_name = %s
        ORDER BY ordinal_position;
    """

    with connection.cursor() as cursor:

        cursor.execute(
            query,
            (
                DATABASE_SCHEMA,
                DATABASE_TABLE,
            ),
        )

        columns = [
            row[0]
            for row in cursor.fetchall()
        ]

    if not columns:
        raise ValueError(
            "Destination table does not exist. "
            "Run sql/schema.sql first."
        )

    missing_columns = [
        column
        for column in DATABASE_COLUMNS
        if column not in columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing database columns: {missing_columns}"
        )

    logger.info(
        "Destination table verified successfully."
    )


# ============================================================
# 10. CONVERT DATAFRAME TO RECORDS
# ============================================================

def dataframe_to_records(
    df: pd.DataFrame,
) -> list:
    """
    Convert Pandas DataFrame to PostgreSQL-compatible
    Python records.

    Missing values are converted to None.
    """

    logger.info(
        "Converting DataFrame to database records..."
    )

    clean_df = df.astype(object).where(
        pd.notna(df),
        None,
    )

    records = []

    for row in clean_df.itertuples(
        index=False,
        name=None,
    ):

        record = []

        for value in row:

            if isinstance(value, pd.Timestamp):
                value = value.to_pydatetime()

            if hasattr(value, "item"):
                value = value.item()

            record.append(value)

        records.append(tuple(record))

    logger.info(
        "Records converted successfully: %s",
        f"{len(records):,}",
    )

    return records


# ============================================================
# 11. COUNT DATABASE RECORDS
# ============================================================

def count_database_records(
    connection,
) -> int:
    """
    Return the number of records
    currently stored in PostgreSQL.
    """

    query = sql.SQL(
        "SELECT COUNT(*) FROM {}.{}"
    ).format(
        sql.Identifier(DATABASE_SCHEMA),
        sql.Identifier(DATABASE_TABLE),
    )

    with connection.cursor() as cursor:

        cursor.execute(query)

        result = cursor.fetchone()

    return int(result[0])


# ============================================================
# 12. INSERT RECORDS INTO POSTGRESQL
# ============================================================

def insert_records(
    connection,
    records: list,
) -> int:
    """
    Insert records using PostgreSQL batch operations.

    Uses ON CONFLICT (rank) DO UPDATE to make
    repeated executions safe.

    All batches run inside one transaction.
    """

    logger.info("Starting PostgreSQL data loading...")

    if not records:
        logger.warning(
            "No records available for insertion."
        )
        return 0

    column_identifiers = [
        sql.Identifier(column)
        for column in DATABASE_COLUMNS
    ]

    update_columns = [
        column
        for column in DATABASE_COLUMNS
        if column != "rank"
    ]

    update_assignments = [
        sql.SQL("{} = EXCLUDED.{}").format(
            sql.Identifier(column),
            sql.Identifier(column),
        )
        for column in update_columns
    ]

    insert_query = sql.SQL(
        """
        INSERT INTO {}.{} ({})
        VALUES ({})
        ON CONFLICT (rank)
        DO UPDATE SET {}
        """
    ).format(
        sql.Identifier(DATABASE_SCHEMA),
        sql.Identifier(DATABASE_TABLE),
        sql.SQL(", ").join(column_identifiers),
        sql.SQL(", ").join(
            sql.Placeholder()
            for _ in DATABASE_COLUMNS
        ),
        sql.SQL(", ").join(update_assignments),
    )

    total_processed = 0

    with connection.cursor() as cursor:

        for start in range(
            0,
            len(records),
            BATCH_SIZE,
        ):

            batch = records[
                start:start + BATCH_SIZE
            ]

            cursor.executemany(
                insert_query,
                batch,
            )

            total_processed += len(batch)

            logger.info(
                "Processed %s / %s records",
                f"{total_processed:,}",
                f"{len(records):,}",
            )

    logger.info(
        "PostgreSQL loading completed."
    )

    return total_processed


# ============================================================
# 13. VERIFY LOADED DATA
# ============================================================

def verify_loaded_data(
    connection,
    source_df: pd.DataFrame,
) -> dict:
    """
    Verify that every source Rank exists in PostgreSQL.

    Checks:
        - Total table records
        - Missing source ranks
        - Duplicate primary keys
        - Missing release years
        - Unknown publishers
    """

    logger.info("Verifying loaded data...")

    table_reference = sql.SQL("{}.{}").format(
        sql.Identifier(DATABASE_SCHEMA),
        sql.Identifier(DATABASE_TABLE),
    )

    total_records = count_database_records(
        connection
    )

    source_ranks = set(
        source_df["rank"].tolist()
    )

    query = sql.SQL(
        """
        SELECT
            rank,
            release_year,
            publisher
        FROM {}
        """
    ).format(table_reference)

    with connection.cursor() as cursor:

        cursor.execute(query)

        rows = cursor.fetchall()

    database_ranks = {
        row[0]
        for row in rows
    }

    missing_ranks = (
        source_ranks - database_ranks
    )

    if missing_ranks:
        raise ValueError(
            f"{len(missing_ranks)} source records "
            "are missing from PostgreSQL."
        )

    duplicate_count = (
        len(rows) - len(database_ranks)
    )

    if duplicate_count > 0:
        raise ValueError(
            "Duplicate primary keys detected."
        )

    missing_years = sum(
        row[1] is None
        for row in rows
    )

    unknown_publishers = sum(
        row[2] == "Unknown"
        for row in rows
    )

    results = {
        "source_records": len(source_df),
        "database_records": total_records,
        "missing_source_records": len(missing_ranks),
        "duplicate_primary_keys": duplicate_count,
        "missing_release_years": missing_years,
        "unknown_publishers": unknown_publishers,
    }

    logger.info(
        "Database verification completed successfully."
    )

    return results


# ============================================================
# 14. GENERATE LOADING REPORT
# ============================================================

def generate_loading_report(
    results: dict,
    processed_records: int,
    duration: float,
) -> None:
    """
    Display PostgreSQL loading results.
    """

    print("\n" + "=" * 65)
    print("VIDEO GAMES ANALYTICS - POSTGRESQL LOADING REPORT")
    print("=" * 65)

    print("\n1. DATABASE INFORMATION")

    print(f"Database : {DATABASE_NAME}")

    print(
        f"Table    : "
        f"{DATABASE_SCHEMA}.{DATABASE_TABLE}"
    )

    print("\n2. LOADING RESULTS")

    print(
        "Source records          :",
        f"{results['source_records']:,}",
    )

    print(
        "Processed records       :",
        f"{processed_records:,}",
    )

    print(
        "Database records        :",
        f"{results['database_records']:,}",
    )

    print(
        "Missing source records  :",
        results["missing_source_records"],
    )

    print(
        "Duplicate primary keys  :",
        results["duplicate_primary_keys"],
    )

    print("\n3. DATA QUALITY")

    print(
        "Missing release years   :",
        results["missing_release_years"],
    )

    print(
        "Unknown publishers      :",
        results["unknown_publishers"],
    )

    print("\n4. PERFORMANCE")

    print(
        f"Execution time          : {duration:.2f} seconds"
    )

    print("\n" + "=" * 65)
    print("POSTGRESQL LOADING COMPLETED SUCCESSFULLY")
    print("=" * 65 + "\n")


# ============================================================
# 15. MAIN LOADING FUNCTION
# ============================================================

def load_data() -> None:
    """
    Execute the complete PostgreSQL loading workflow.

    Steps:
        1. Read cleaned CSV
        2. Validate dataset
        3. Prepare database records
        4. Connect to PostgreSQL
        5. Verify destination table
        6. Insert or update records
        7. Verify loaded data
        8. Commit transaction
        9. Generate loading report
    """

    start_time = time.perf_counter()

    logger.info("=" * 60)
    logger.info("VIDEO GAMES ANALYTICS - LOAD STARTED")
    logger.info("=" * 60)

    # --------------------------------------------------------
    # Load and validate cleaned dataset
    # --------------------------------------------------------

    df = load_cleaned_csv()

    prepared_df = prepare_database_data(
        df
    )

    records = dataframe_to_records(
        prepared_df
    )

    # --------------------------------------------------------
    # Connect and load within a transaction
    # --------------------------------------------------------

    with get_database_connection() as connection:

        verify_database_table(
            connection
        )

        processed_records = insert_records(
            connection,
            records,
        )

        results = verify_loaded_data(
            connection,
            prepared_df,
        )

        # The connection context commits automatically
        # when this block exits without an exception.
        # Otherwise PostgreSQL rolls back the transaction.

    duration = (
        time.perf_counter() - start_time
    )

    generate_loading_report(
        results,
        processed_records,
        duration,
    )

    logger.info(
        "Database transaction committed successfully."
    )

    logger.info(
        "Video Games Analytics loading completed."
    )

    logger.info("=" * 60)


# ============================================================
# 16. SCRIPT ENTRY POINT
# ============================================================

def main() -> None:
    """
    Run the PostgreSQL loading pipeline.
    """

    try:

        load_data()

    except (
        FileNotFoundError,
        ValueError,
        TypeError,
        OSError,
        psycopg.Error,
        pd.errors.ParserError,
        UnicodeError,
    ) as exc:

        logger.error(
            "PostgreSQL loading failed: %s",
            exc,
        )

        sys.exit(1)


if __name__ == "__main__":
    main()