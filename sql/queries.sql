-- ============================================================
-- VIDEO GAMES ANALYTICS | 12 POSTGRESQL ANALYSES
-- Database: video_games_analytics
-- Table: public.video_game_sales
-- Sales units: millions of copies (as reported in VG Sales)
-- Read-only; safe to rerun. Execute: psql -d video_games_analytics -P pager=off -f sql/queries.sql
-- Caveats: dataset is historical, not the entire global market;
-- Madden NFL 13 / PS3 / 2012 has two conflicting rows retained.
-- ============================================================

\echo '01 | Top 10 best-selling game records worldwide'
SELECT rank, name, platform, release_year, genre, publisher,
       global_sales AS global_sales_millions
FROM public.video_game_sales
ORDER BY global_sales DESC, rank ASC
LIMIT 10;

\echo '02 | Top 10 platforms by worldwide sales'
SELECT platform, COUNT(*) AS game_records,
       ROUND(SUM(global_sales), 2) AS global_sales_millions
FROM public.video_game_sales
GROUP BY platform
ORDER BY global_sales_millions DESC, platform
LIMIT 10;

\echo '03 | Worldwide sales by genre'
SELECT genre, COUNT(*) AS game_records,
       ROUND(SUM(global_sales), 2) AS global_sales_millions,
       ROUND(AVG(global_sales), 3) AS avg_sales_per_record_millions
FROM public.video_game_sales
GROUP BY genre
ORDER BY global_sales_millions DESC, genre;

\echo '04 | Total sales by region'
SELECT region, ROUND(SUM(sales), 2) AS sales_millions
FROM public.video_game_sales AS v
CROSS JOIN LATERAL (VALUES
    ('North America', v.na_sales),
    ('Europe', v.eu_sales),
    ('Japan', v.jp_sales),
    ('Other', v.other_sales)
) AS r(region, sales)
GROUP BY region
ORDER BY sales_millions DESC;

\echo '05 | Top 15 publishers by worldwide sales (Unknown excluded)'
SELECT publisher, COUNT(*) AS game_records,
       ROUND(SUM(global_sales), 2) AS global_sales_millions
FROM public.video_game_sales
WHERE publisher <> 'Unknown'
GROUP BY publisher
ORDER BY global_sales_millions DESC, publisher
LIMIT 15;

\echo '06 | Annual worldwide sales (unknown years excluded)'
SELECT release_year, COUNT(*) AS game_records,
       ROUND(SUM(global_sales), 2) AS global_sales_millions
FROM public.video_game_sales
WHERE release_year IS NOT NULL
GROUP BY release_year
ORDER BY release_year;

\echo '07 | Top 3 genres in each region'
WITH region_genre AS (
    SELECT r.region, v.genre, SUM(r.sales) AS sales_millions
    FROM public.video_game_sales AS v
    CROSS JOIN LATERAL (VALUES
        ('North America', v.na_sales),
        ('Europe', v.eu_sales),
        ('Japan', v.jp_sales),
        ('Other', v.other_sales)
    ) AS r(region, sales)
    GROUP BY r.region, v.genre
), ranked AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY region ORDER BY sales_millions DESC, genre
    ) AS position
    FROM region_genre
)
SELECT region, position, genre, ROUND(sales_millions, 2) AS sales_millions
FROM ranked
WHERE position <= 3
ORDER BY region, position;

\echo '08 | Top 5 platforms in each region'
WITH region_platform AS (
    SELECT r.region, v.platform, SUM(r.sales) AS sales_millions
    FROM public.video_game_sales AS v
    CROSS JOIN LATERAL (VALUES
        ('North America', v.na_sales),
        ('Europe', v.eu_sales),
        ('Japan', v.jp_sales),
        ('Other', v.other_sales)
    ) AS r(region, sales)
    GROUP BY r.region, v.platform
), ranked AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY region ORDER BY sales_millions DESC, platform
    ) AS position
    FROM region_platform
)
SELECT region, position, platform, ROUND(sales_millions, 2) AS sales_millions
FROM ranked
WHERE position <= 5
ORDER BY region, position;

\echo '09 | Average and median worldwide sales per game record by genre'
SELECT genre, COUNT(*) AS game_records,
       ROUND(AVG(global_sales), 3) AS avg_sales_millions,
       ROUND((PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY global_sales))::numeric, 3)
           AS median_sales_millions
FROM public.video_game_sales
GROUP BY genre
ORDER BY avg_sales_millions DESC, genre;

\echo '10 | Best-selling game record in each release decade'
WITH decades AS (
    SELECT (release_year / 10) * 10 AS decade_start,
           rank, name, platform, release_year, global_sales,
           ROW_NUMBER() OVER (
               PARTITION BY (release_year / 10) * 10
               ORDER BY global_sales DESC, rank ASC
           ) AS position
    FROM public.video_game_sales
    WHERE release_year IS NOT NULL
)
SELECT decade_start, name, platform, release_year,
       global_sales AS global_sales_millions
FROM decades
WHERE position = 1
ORDER BY decade_start;

\echo '11 | Regional share of reported regional sales'
WITH region_totals AS (
    SELECT SUM(na_sales) AS north_america,
           SUM(eu_sales) AS europe,
           SUM(jp_sales) AS japan,
           SUM(other_sales) AS other
    FROM public.video_game_sales
), unpivoted AS (
    SELECT r.region, r.sales_millions
    FROM region_totals AS t
    CROSS JOIN LATERAL (VALUES
        ('North America', t.north_america),
        ('Europe', t.europe),
        ('Japan', t.japan),
        ('Other', t.other)
    ) AS r(region, sales_millions)
)
SELECT region, ROUND(sales_millions, 2) AS sales_millions,
       ROUND(100 * sales_millions / NULLIF(SUM(sales_millions) OVER (), 0), 2)
           AS share_percent
FROM unpivoted
ORDER BY sales_millions DESC;

\echo '12 | Dataset KPIs and data quality'
SELECT COUNT(*) AS game_records,
       COUNT(DISTINCT platform) AS platforms,
       COUNT(DISTINCT genre) AS genres,
       COUNT(DISTINCT publisher) AS publishers_including_unknown,
       COUNT(*) FILTER (WHERE release_year IS NULL) AS missing_years,
       COUNT(*) FILTER (WHERE publisher = 'Unknown') AS unknown_publishers,
       ROUND(SUM(global_sales), 2) AS global_sales_millions,
       ROUND(AVG(global_sales), 3) AS avg_global_sales_millions,
       MIN(release_year) AS earliest_release_year,
       MAX(release_year) AS latest_release_year
FROM public.video_game_sales;
