-- Extra editorial fields for archives and subscriber unsubscribe tokens

ALTER TABLE media_archives
  ADD COLUMN IF NOT EXISTS week_focus TEXT,
  ADD COLUMN IF NOT EXISTS signal_score INTEGER DEFAULT 0,
  ADD COLUMN IF NOT EXISTS html_email_content TEXT,
  ADD COLUMN IF NOT EXISTS podcast_script TEXT;

ALTER TABLE subscribers
  ADD COLUMN IF NOT EXISTS unsubscribe_token TEXT UNIQUE;

CREATE UNIQUE INDEX IF NOT EXISTS idx_subscribers_unsub_token
  ON subscribers (unsubscribe_token)
  WHERE unsubscribe_token IS NOT NULL;
