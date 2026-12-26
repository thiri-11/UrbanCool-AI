
-- ============================================
-- UrbanCool-AI
-- Migration: 001_initial_setup
-- Purpose: Initial database infrastructure
-- Version: 0.2.0
-- ============================================

BEGIN;

-- 1. Enable PostGIS
CREATE EXTENSION IF NOT EXISTS postgis;

-- 2. Create project schemas
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS analytics;

-- 3. Create migration tracking table
CREATE TABLE IF NOT EXISTS public.schema_migrations (
    version VARCHAR(20) PRIMARY KEY,
    description TEXT NOT NULL,
    applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. Record this migration
INSERT INTO public.schema_migrations (
    version,
    description
)
VALUES (
    '001',
    'Initial database infrastructure and PostGIS setup'
)
ON CONFLICT (version) DO NOTHING;

COMMIT;
