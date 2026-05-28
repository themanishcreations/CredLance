CREATE TABLE users (
  id BIGSERIAL PRIMARY KEY,
  clerk_user_id VARCHAR(128) UNIQUE NOT NULL,
  email VARCHAR(320) NOT NULL,
  name VARCHAR(180),
  preferred_currency CHAR(3) NOT NULL DEFAULT 'USD',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE freelancers (
  id BIGSERIAL PRIMARY KEY,
  owner_id BIGINT REFERENCES users(id),
  name VARCHAR(180) NOT NULL,
  email VARCHAR(320),
  country VARCHAR(80),
  title VARCHAR(160),
  notes TEXT,
  bookmarked BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE resume_analysis (
  id BIGSERIAL PRIMARY KEY,
  freelancer_id BIGINT REFERENCES freelancers(id),
  file_name VARCHAR(255) NOT NULL,
  parsed_text TEXT NOT NULL,
  skills JSONB NOT NULL DEFAULT '[]',
  companies JSONB NOT NULL DEFAULT '[]',
  certifications JSONB NOT NULL DEFAULT '[]',
  education JSONB NOT NULL DEFAULT '[]',
  job_titles JSONB NOT NULL DEFAULT '[]',
  years_experience NUMERIC NOT NULL DEFAULT 0,
  seniority VARCHAR(80) NOT NULL,
  experience_score INTEGER NOT NULL,
  summary TEXT NOT NULL,
  confidence NUMERIC NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE github_analysis (
  id BIGSERIAL PRIMARY KEY,
  freelancer_id BIGINT REFERENCES freelancers(id),
  username VARCHAR(120) NOT NULL,
  github_score INTEGER NOT NULL,
  engineering_maturity_score INTEGER NOT NULL,
  real_contribution_score INTEGER NOT NULL,
  languages JSONB NOT NULL DEFAULT '{}',
  repositories JSONB NOT NULL DEFAULT '[]',
  insights JSONB NOT NULL DEFAULT '[]',
  reasoning TEXT NOT NULL,
  confidence NUMERIC NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE portfolio_analysis (
  id BIGSERIAL PRIMARY KEY,
  freelancer_id BIGINT REFERENCES freelancers(id),
  url VARCHAR(500) NOT NULL,
  creativity_score INTEGER NOT NULL,
  commercial_readiness_score INTEGER NOT NULL,
  ux_quality_score INTEGER NOT NULL,
  metadata JSONB NOT NULL DEFAULT '{}',
  screenshots JSONB NOT NULL DEFAULT '[]',
  reasoning TEXT NOT NULL,
  confidence NUMERIC NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE pricing_analysis (
  id BIGSERIAL PRIMARY KEY,
  freelancer_id BIGINT REFERENCES freelancers(id),
  expected_rate NUMERIC NOT NULL,
  currency CHAR(3) NOT NULL,
  country VARCHAR(80) NOT NULL,
  project_type VARCHAR(120) NOT NULL,
  experience_years NUMERIC NOT NULL,
  fair_min NUMERIC NOT NULL,
  fair_max NUMERIC NOT NULL,
  status VARCHAR(80) NOT NULL,
  recommendation TEXT NOT NULL,
  converted JSONB NOT NULL DEFAULT '{}',
  confidence NUMERIC NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE risk_scores (
  id BIGSERIAL PRIMARY KEY,
  freelancer_id BIGINT REFERENCES freelancers(id),
  trust_score INTEGER NOT NULL,
  risk_score INTEGER NOT NULL,
  authenticity_probability NUMERIC NOT NULL,
  flags JSONB NOT NULL DEFAULT '[]',
  reasoning TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE interviews (
  id BIGSERIAL PRIMARY KEY,
  freelancer_id BIGINT REFERENCES freelancers(id),
  questions JSONB NOT NULL DEFAULT '[]',
  confidence NUMERIC NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE reports (
  id BIGSERIAL PRIMARY KEY,
  freelancer_id BIGINT REFERENCES freelancers(id),
  title VARCHAR(220) NOT NULL,
  overall_credibility_score INTEGER NOT NULL,
  recommendation VARCHAR(120) NOT NULL,
  payload JSONB NOT NULL DEFAULT '{}',
  share_token VARCHAR(80) UNIQUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
