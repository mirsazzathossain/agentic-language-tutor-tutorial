CREATE TABLE IF NOT EXISTS profiles (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz DEFAULT now(),
  native_language text NOT NULL,
  purpose text,
  purpose_detail text DEFAULT '',
  interests text[] DEFAULT '{}',
  prior_experience text DEFAULT '',
  problems_faced text DEFAULT '',
  looking_for text DEFAULT '',
  lesson_types text[] DEFAULT '{}',
  time_budget integer,
  target_timeframe text,
  skill_emphasis text[] DEFAULT '{}',
  academic_background text DEFAULT '',
  self_reported_level text
);
