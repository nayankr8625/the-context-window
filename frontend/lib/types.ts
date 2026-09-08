export type ArchiveSummary = {
  id: string;
  edition_number: number;
  publish_date: string;
  title: string;
  week_focus?: string;
  signal_score?: number;
  pdf_url?: string;
  podcast_url?: string;
  excerpt?: string;
  reading_minutes?: number;
  word_count?: number;
};

export type EditionSection = {
  name: string;
  slug: string;
  html: string;
  markdown: string;
  word_count: number;
};

export type ArchiveDetail = ArchiveSummary & {
  content_markdown: string;
  html_email_content?: string;
  podcast_script?: string;
  sections: EditionSection[];
};

export type PipelineEvent = {
  ts: string;
  node: string;
  message: string;
  level: string;
};

export type PipelineStatus = {
  run_id: string;
  status: string;
  week_focus?: string;
  dry_run?: boolean;
  events: PipelineEvent[];
  result?: Record<string, unknown> | null;
  error?: string | null;
};

export type MetaResponse = {
  name: string;
  tagline: string;
  capabilities: Record<string, boolean>;
  storage: string;
  subscribers: number;
  editions: number;
  latest_edition: ArchiveSummary | null;
  focus_suggestions: string[];
};
