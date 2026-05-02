-- Add license_url column to users table
-- This migration adds the license_url column that was moved from cars to users

-- Add the license_url column to users table
ALTER TABLE users ADD COLUMN license_url TEXT;

-- Add index for better performance
CREATE INDEX IF NOT EXISTS idx_users_license_url ON users(license_url);

-- Verify the column was added
SELECT column_name, data_type, is_nullable 
FROM information_schema.columns 
WHERE table_name = 'users' AND column_name = 'license_url';

-- Show updated users table structure
SELECT column_name, data_type, is_nullable 
FROM information_schema.columns 
WHERE table_name = 'users' 
ORDER BY ordinal_position;
