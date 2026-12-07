CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE IF NOT EXISTS listings (
    id BIGSERIAL PRIMARY KEY,
    source VARCHAR(30) NOT NULL,
    source_listing_id VARCHAR(120),
    price NUMERIC(14,2) NOT NULL CHECK (price > 0),
    area NUMERIC(8,2) NOT NULL CHECK (area > 0),
    rooms SMALLINT,
    floor SMALLINT,
    total_floors SMALLINT,
    kitchen_area NUMERIC(8,2),
    year_built SMALLINT,
    market_segment VARCHAR(20) NOT NULL CHECK (market_segment IN ('secondary','new_building')),
    location GEOGRAPHY(POINT, 4326),
    published_at TIMESTAMPTZ,
    collected_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    listing_url TEXT
);

CREATE INDEX IF NOT EXISTS idx_listings_location ON listings USING GIST(location);
CREATE INDEX IF NOT EXISTS idx_listings_segment ON listings(market_segment);
