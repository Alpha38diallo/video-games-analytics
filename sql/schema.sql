-- Video Games Analytics | PostgreSQL schema
-- Source: data/processed/vgsales_clean.csv (16,597 rows expected)
-- Run inside database video_games_analytics using psql -f sql/schema.sql
-- Non-destructive: does not drop existing data.

BEGIN;

CREATE TABLE IF NOT EXISTS public.video_game_sales (
    rank INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    platform VARCHAR(30) NOT NULL,
    release_year INTEGER,
    genre VARCHAR(100) NOT NULL,
    publisher TEXT NOT NULL DEFAULT 'Unknown',
    na_sales NUMERIC(10,2) NOT NULL CHECK (na_sales >= 0),
    eu_sales NUMERIC(10,2) NOT NULL CHECK (eu_sales >= 0),
    jp_sales NUMERIC(10,2) NOT NULL CHECK (jp_sales >= 0),
    other_sales NUMERIC(10,2) NOT NULL CHECK (other_sales >= 0),
    global_sales NUMERIC(10,2) NOT NULL CHECK (global_sales >= 0),
    CONSTRAINT chk_release_year CHECK (
        release_year IS NULL OR release_year BETWEEN 1950 AND 2100
    ),
    CONSTRAINT chk_name_nonempty CHECK (length(btrim(name)) > 0),
    CONSTRAINT chk_platform_nonempty CHECK (length(btrim(platform)) > 0),
    CONSTRAINT chk_genre_nonempty CHECK (length(btrim(genre)) > 0)
);

-- Helpful indexes for common analytics filters and groupings.
CREATE INDEX IF NOT EXISTS idx_vgs_platform
    ON public.video_game_sales (platform);
CREATE INDEX IF NOT EXISTS idx_vgs_release_year
    ON public.video_game_sales (release_year);
CREATE INDEX IF NOT EXISTS idx_vgs_genre
    ON public.video_game_sales (genre);
CREATE INDEX IF NOT EXISTS idx_vgs_publisher
    ON public.video_game_sales (publisher);

COMMENT ON TABLE public.video_game_sales IS
    'Cleaned VG Sales dataset. Sales values are in millions of units.';
COMMENT ON COLUMN public.video_game_sales.rank IS
    'Original dataset Rank, used as unique row identifier; not game identity.';
COMMENT ON COLUMN public.video_game_sales.release_year IS
    'Original Year; NULL when unknown.';
COMMENT ON COLUMN public.video_game_sales.global_sales IS
    'Reported worldwide sales in millions; source rounding may differ from regional sum.';

COMMIT;
