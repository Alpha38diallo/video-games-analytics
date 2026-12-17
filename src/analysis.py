"""
============================================================
VIDEO GAMES ANALYTICS
PYTHON ANALYSIS MODULE
============================================================

Project : Video Games Analytics
Dataset : Video Game Sales (VG Sales)
Database: PostgreSQL
Table   : public.video_game_sales

Description:
    Execute SQL analyses and export results using
    Python, Pandas and PostgreSQL.

Responsibilities:
    - Connect to PostgreSQL
    - Validate database availability
    - Validate source data
    - Read SQL queries from sql/queries.sql
    - Execute the 12 SQL analyses
    - Convert query results into Pandas DataFrames
    - Validate analysis results
    - Export analysis results to CSV
    - Generate an execution report

============================================================
"""

from pathlib import Path
from datetime import datetime
import logging
import os
import re
import sys
import time

import pandas as pd
import psycopg


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

SQL_DIR = BASE_DIR / "sql"

SQL_FILE = SQL_DIR / "queries.sql"

PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"

ANALYSIS_OUTPUT_DIR = PROCESSED_DATA_DIR / "analysis"


# ============================================================
# 2. DATABASE CONFIGURATION
# ============================================================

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
# 4. ANALYSIS CONFIGURATION
# ============================================================

ANALYSIS_NAMES = {
    1: "top_10_games",
    2: "top_10_platforms",
    3: "sales_by_genre",
    4: "sales_by_region",
    5: "top_15_publishers",
    6: "annual_sales",
    7: "top_genres_by_region",
    8: "top_platforms_by_region",
    9: "average_sales_by_genre",
    10: "top_games_by_decade",
    11: "regional_market_share",
    12: "global_kpis",
}

EXPECTED_ANALYSIS_COUNT = len(ANALYSIS_NAMES)

EXPECTED_SOURCE_RECORDS = 16597


# ============================================================
# 5. DATABASE CONNECTION
# ============================================================

def get_database_connection():
    """
    Establish a PostgreSQL connection.

    Uses local PostgreSQL defaults unless
    environment variables are configured.

    Returns
    -------
    psycopg.Connection
        Active PostgreSQL connection.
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
# 6. VERIFY DATABASE TABLE
# ============================================================

def verify_database_table(connection) -> None:
    """
    Verify that the destination table exists.
    """

    logger.info("Verifying database table...")

    query = """
        SELECT EXISTS (
            SELECT 1
            FROM information_schema.tables
            WHERE table_schema = %s
              AND table_name = %s
        );
    """

    with connection.cursor() as cursor:

        cursor.execute(
            query,
            (
                DATABASE_SCHEMA,
                DATABASE_TABLE,
            ),
        )

        table_exists = cursor.fetchone()[0]

    if not table_exists:

        raise ValueError(
            "Database table not found: "
            f"{DATABASE_SCHEMA}.{DATABASE_TABLE}"
        )

    logger.info(
        "Database table verified successfully."
    )


# ============================================================
# 7. VALIDATE SOURCE DATA
# ============================================================

def validate_source_data(connection) -> dict:
    """
    Validate the PostgreSQL source dataset.

    Checks:
        - Total records
        - Distinct platforms
        - Distinct genres
        - Missing release years
        - Unknown publishers
        - Global sales total

    Returns
    -------
    dict
        Source dataset statistics.
    """

    logger.info("Validating source data...")

    query = """
        SELECT
            COUNT(*) AS total_records,

            COUNT(DISTINCT platform)
                AS total_platforms,

            COUNT(DISTINCT genre)
                AS total_genres,

            COUNT(DISTINCT publisher)
                AS total_publishers,

            COUNT(*) FILTER (
                WHERE release_year IS NULL
            ) AS missing_years,

            COUNT(*) FILTER (
                WHERE publisher = 'Unknown'
            ) AS unknown_publishers,

            ROUND(
                SUM(global_sales),
                2
            ) AS total_global_sales

        FROM public.video_game_sales;
    """

    with connection.cursor() as cursor:

        cursor.execute(query)

        result = cursor.fetchone()

    statistics = {
        "total_records": int(result[0]),
        "total_platforms": int(result[1]),
        "total_genres": int(result[2]),
        "total_publishers": int(result[3]),
        "missing_years": int(result[4]),
        "unknown_publishers": int(result[5]),
        "total_global_sales": (
            float(result[6])
            if result[6] is not None
            else 0.0
        ),
    }

    if statistics["total_records"] == 0:

        raise ValueError(
            "PostgreSQL source table is empty."
        )

    if (
        statistics["total_records"]
        != EXPECTED_SOURCE_RECORDS
    ):

        logger.warning(
            "Expected %s records, found %s.",
            EXPECTED_SOURCE_RECORDS,
            statistics["total_records"],
        )

    logger.info(
        "Source records: %s",
        f"{statistics['total_records']:,}",
    )

    logger.info(
        "Platforms: %s",
        statistics["total_platforms"],
    )

    logger.info(
        "Genres: %s",
        statistics["total_genres"],
    )

    logger.info(
        "Publishers: %s",
        statistics["total_publishers"],
    )

    logger.info(
        "Source data validated successfully."
    )

    return statistics


# ============================================================
# 8. VALIDATE SQL FILE
# ============================================================

def validate_sql_file(
    file_path: Path = SQL_FILE,
) -> None:
    """
    Validate the SQL analysis file.

    The SQL file must exist and contain data.
    """

    logger.info("Checking SQL analysis file...")

    if not file_path.is_file():

        raise FileNotFoundError(
            f"SQL analysis file not found: {file_path}"
        )

    if file_path.stat().st_size == 0:

        raise ValueError(
            "SQL analysis file is empty."
        )

    logger.info(
        "SQL analysis file found: %s",
        file_path,
    )


# ============================================================
# 9. READ AND PARSE SQL ANALYSES
# ============================================================

def load_sql_queries(
    file_path: Path = SQL_FILE,
) -> dict:
    """
    Read and parse the 12 SQL analyses.
    """

    logger.info("Reading SQL analyses...")

    validate_sql_file(file_path)

    sql_content = file_path.read_text(
        encoding="utf-8"
    )

    queries = {}

    separator_pattern = re.compile(
        r"""^\s*\\echo\s+['"]?(\d{2})\s*\|"""
    )

    sections = re.split(
        r"(?=^\s*\\echo\s+['\"]?\d{2}\s*\|)",
        sql_content,
        flags=re.MULTILINE,
    )

    for section in sections:

        section = section.strip()

        if not section:
            continue

        match = separator_pattern.match(section)

        if not match:
            continue

        analysis_number = int(match.group(1))

        lines = section.splitlines()[1:]

        query = "\n".join(
            line
            for line in lines
            if not line.strip().startswith("--")
        ).strip()

        if not query:
            raise ValueError(
                f"Analysis {analysis_number:02d} is empty."
            )

        if not re.match(
            r"^(SELECT|WITH)\b",
            query,
            flags=re.IGNORECASE,
        ):
            raise ValueError(
                f"Invalid SQL query: {analysis_number:02d}"
            )

        if analysis_number in queries:
            raise ValueError(
                f"Duplicate analysis: {analysis_number:02d}"
            )

        queries[analysis_number] = query

    expected = set(ANALYSIS_NAMES.keys())

    actual = set(queries.keys())

    if actual != expected:
        raise ValueError(
            f"SQL analyses mismatch. "
            f"Missing: {sorted(expected - actual)}. "
            f"Unexpected: {sorted(actual - expected)}"
        )

    logger.info(
        "SQL analyses loaded successfully: %s",
        len(queries),
    )

    return dict(sorted(queries.items()))


# ============================================================
# 10. EXECUTE SQL ANALYSIS
# ============================================================

def execute_sql_analysis(
    connection,
    query: str,
    analysis_name: str,
) -> pd.DataFrame:
    """
    Execute a SQL query and return a Pandas DataFrame.

    Parameters
    ----------
    connection
        Active PostgreSQL connection.

    query : str
        SQL SELECT query.

    analysis_name : str
        Analysis identifier.

    Returns
    -------
    pd.DataFrame
        Query results.
    """

    logger.info(
        "Executing analysis: %s",
        analysis_name,
    )

    with connection.cursor() as cursor:

        cursor.execute(query)

        if cursor.description is None:

            raise ValueError(
                f"Analysis {analysis_name} "
                "did not return a result set."
            )

        column_names = [
            column.name
            for column in cursor.description
        ]

        rows = cursor.fetchall()

    df = pd.DataFrame(
        rows,
        columns=column_names,
    )

    logger.info(
        "Analysis completed: %s | Rows: %s",
        analysis_name,
        len(df),
    )

    return df


# ============================================================
# 11. VALIDATE ANALYSIS RESULTS
# ============================================================

def validate_analysis_results(
    df: pd.DataFrame,
    analysis_name: str,
) -> None:
    """
    Validate SQL analysis results.

    Checks:
        - DataFrame structure
        - Presence of columns
        - Non-empty result
        - Duplicate column names

    Missing values are allowed because some
    analyses may legitimately contain NULLs.
    """

    if not isinstance(df, pd.DataFrame):

        raise TypeError(
            f"{analysis_name}: "
            "Result must be a Pandas DataFrame."
        )

    if df.empty:

        raise ValueError(
            f"{analysis_name}: "
            "SQL analysis returned no records."
        )

    if len(df.columns) == 0:

        raise ValueError(
            f"{analysis_name}: "
            "No result columns found."
        )

    if df.columns.duplicated().any():

        raise ValueError(
            f"{analysis_name}: "
            "Duplicate result columns detected."
        )

    logger.info(
        "Analysis results validated: %s",
        analysis_name,
    )


# ============================================================
# 12. EXPORT ANALYSIS RESULTS
# ============================================================

def export_analysis_results(
    df: pd.DataFrame,
    analysis_number: int,
    analysis_name: str,
) -> Path:
    """
    Export analysis results to CSV.

    Example:
        01_top_10_games.csv

    Returns
    -------
    Path
        Exported CSV file path.
    """

    ANALYSIS_OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    filename = (
        f"{analysis_number:02d}_"
        f"{analysis_name}.csv"
    )

    output_path = (
        ANALYSIS_OUTPUT_DIR / filename
    )

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8",
        na_rep="",
    )

    logger.info(
        "Analysis exported: %s",
        output_path,
    )

    return output_path


# ============================================================
# 13. GENERATE ANALYSIS REPORT
# ============================================================

def generate_analysis_report(
    source_statistics: dict,
    analysis_results: dict,
    execution_time: float,
) -> None:
    """
    Generate a summary of the SQL analysis workflow.
    """

    print("\n" + "=" * 70)
    print("VIDEO GAMES ANALYTICS - PYTHON ANALYSIS REPORT")
    print("=" * 70)

    print("\n1. DATABASE INFORMATION")

    print(f"Database : {DATABASE_NAME}")

    print(
        f"Table    : "
        f"{DATABASE_SCHEMA}.{DATABASE_TABLE}"
    )

    print("\n2. SOURCE DATASET")

    print(
        "Total records      :",
        f"{source_statistics['total_records']:,}",
    )

    print(
        "Total platforms    :",
        source_statistics["total_platforms"],
    )

    print(
        "Total genres       :",
        source_statistics["total_genres"],
    )

    print(
        "Total publishers   :",
        source_statistics["total_publishers"],
    )

    print(
        "Missing years      :",
        source_statistics["missing_years"],
    )

    print(
        "Unknown publishers :",
        source_statistics["unknown_publishers"],
    )

    print(
        "Global sales (M)   :",
        f"{source_statistics['total_global_sales']:,.2f}",
    )

    print("\n3. SQL ANALYSES")

    print(
        "Expected analyses  :",
        EXPECTED_ANALYSIS_COUNT,
    )

    print(
        "Completed analyses :",
        len(analysis_results),
    )

    print("\n4. ANALYSIS DETAILS")

    for number, result in analysis_results.items():

        print(
            f"{number:02d}. "
            f"{result['name']:<32} "
            f"{result['rows']:>5} rows"
        )

    print("\n5. OUTPUT DIRECTORY")

    print(ANALYSIS_OUTPUT_DIR)

    print("\n6. EXECUTION INFORMATION")

    print(
        "Execution date :",
        datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
    )

    print(
        f"Execution time : {execution_time:.2f} seconds"
    )

    print("\n" + "=" * 70)
    print("ALL SQL ANALYSES COMPLETED SUCCESSFULLY")
    print("=" * 70 + "\n")


# ============================================================
# 14. MAIN ANALYSIS PIPELINE
# ============================================================

def run_analysis_pipeline() -> dict:
    """
    Execute the complete Python analysis workflow.

    Steps:
        1. Connect to PostgreSQL
        2. Verify database table
        3. Validate source data
        4. Load SQL analyses
        5. Execute each SQL query
        6. Validate query results
        7. Export results to CSV
        8. Generate execution report

    Returns
    -------
    dict
        Analysis execution summary.
    """

    start_time = time.perf_counter()

    logger.info("=" * 60)
    logger.info("VIDEO GAMES ANALYTICS - ANALYSIS STARTED")
    logger.info("=" * 60)

    # --------------------------------------------------------
    # Load SQL queries before opening the database connection.
    # --------------------------------------------------------

    queries = load_sql_queries()

    analysis_results = {}

    # --------------------------------------------------------
    # Connect to PostgreSQL.
    # --------------------------------------------------------

    with get_database_connection() as connection:

        # Set the transaction to read-only.
        with connection.cursor() as cursor:

            cursor.execute(
                "SET TRANSACTION READ ONLY"
            )

        # Verify source table.
        verify_database_table(
            connection
        )

        # Validate source data.
        source_statistics = validate_source_data(
            connection
        )

        # ----------------------------------------------------
        # Execute the 12 SQL analyses.
        # ----------------------------------------------------

        for analysis_number, query in queries.items():

            analysis_name = ANALYSIS_NAMES[
                analysis_number
            ]

            logger.info("-" * 60)

            logger.info(
                "Analysis %02d/%02d: %s",
                analysis_number,
                EXPECTED_ANALYSIS_COUNT,
                analysis_name,
            )

            # Execute SQL query.
            df = execute_sql_analysis(
                connection,
                query,
                analysis_name,
            )

            # Validate results.
            validate_analysis_results(
                df,
                analysis_name,
            )

            # Export CSV.
            output_path = export_analysis_results(
                df,
                analysis_number,
                analysis_name,
            )

            # Store execution information.
            analysis_results[analysis_number] = {
                "name": analysis_name,
                "rows": len(df),
                "columns": len(df.columns),
                "output_file": str(output_path),
            }

        logger.info("-" * 60)

    # --------------------------------------------------------
    # Verify completion.
    # --------------------------------------------------------

    if len(analysis_results) != EXPECTED_ANALYSIS_COUNT:

        raise ValueError(
            "Not all SQL analyses were completed."
        )

    execution_time = (
        time.perf_counter() - start_time
    )

    # --------------------------------------------------------
    # Generate final report.
    # --------------------------------------------------------

    generate_analysis_report(
        source_statistics,
        analysis_results,
        execution_time,
    )

    logger.info(
        "Python analysis pipeline completed successfully."
    )

    logger.info("=" * 60)

    return analysis_results


# ============================================================
# 15. SCRIPT ENTRY POINT
# ============================================================

def main() -> None:
    """
    Run the complete Python analysis pipeline.
    """

    try:

        run_analysis_pipeline()

    except (
        FileNotFoundError,
        ValueError,
        TypeError,
        KeyError,
        OSError,
        psycopg.Error,
    ) as exc:

        logger.error(
            "Python analysis pipeline failed: %s",
            exc,
        )

        sys.exit(1)


if __name__ == "__main__":
    main()