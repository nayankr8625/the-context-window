-- The Context Window: Initial Schema
-- Run against your Supabase project via the SQL editor or supabase CLI

-- Subscribers
CREATE TABLE IF NOT EXISTS subscribers (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email TEXT UNIQUE NOT NULL,
  status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'unsubscribed')),
  joined_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Media archives (one row per edition)
CREATE TABLE IF NOT EXISTS media_archives (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  edition_number INTEGER UNIQUE NOT NULL,
  publish_date TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  title TEXT NOT NULL,
  content_markdown TEXT,
  pdf_url TEXT,
  podcast_url TEXT
);

-- Campaign metrics (linked to an edition)
CREATE TABLE IF NOT EXISTS campaign_metrics (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  edition_id UUID REFERENCES media_archives(id) ON DELETE CASCADE,
  emails_sent INTEGER NOT NULL DEFAULT 0,
  open_rate FLOAT NOT NULL DEFAULT 0.0,
  click_rate FLOAT NOT NULL DEFAULT 0.0,
  recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_subscribers_status ON subscribers (status);
CREATE INDEX IF NOT EXISTS idx_media_archives_edition ON media_archives (edition_number DESC);
CREATE INDEX IF NOT EXISTS idx_campaign_metrics_edition ON campaign_metrics (edition_id);

-- Storage bucket for media assets (run this separately in Supabase dashboard or via CLI)
-- INSERT INTO storage.buckets (id, name, public) VALUES ('media-assets', 'media-assets', true)
-- ON CONFLICT DO NOTHING;
