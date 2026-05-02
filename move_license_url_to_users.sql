-- Move license_url field from cars table to users table
-- This migration moves the license_url field from cars to users table since it's user-related

-- First, let's check if license_url column exists in cars table
SELECT column_name 
FROM information_schema.columns 
WHERE table_name = 'cars' AND column_name = 'license_url';

-- Add license_url column to users table if it doesn't exist
ALTER TABLE users ADD COLUMN license_url TEXT;

-- Create index for better performance
CREATE INDEX IF NOT EXISTS idx_users_license_url ON users(license_url);

-- Migrate existing license_url data from cars to users
-- This assumes a one-to-one relationship between user and their primary car
-- We'll move the license_url from the user's first car to the user record
UPDATE users 
SET license_url = (
    SELECT c.license_url 
    FROM cars c 
    WHERE c.user_id = users.id 
    AND c.license_url IS NOT NULL 
    ORDER BY c.created_at ASC 
    LIMIT 1
)
WHERE EXISTS (
    SELECT 1 FROM cars c 
    WHERE c.user_id = users.id 
    AND c.license_url IS NOT NULL
    LIMIT 1
);

-- Now drop the license_url column from cars table
ALTER TABLE cars DROP COLUMN IF EXISTS license_url;

-- Verify the migration
-- Check users table structure
SELECT column_name, data_type, is_nullable 
FROM information_schema.columns 
WHERE table_name = 'users' 
ORDER BY ordinal_position;

-- Check cars table structure (should not have license_url anymore)
SELECT column_name, data_type, is_nullable 
FROM information_schema.columns 
WHERE table_name = 'cars' 
ORDER BY ordinal_position;

-- Count users with license URLs
SELECT COUNT(*) as users_with_license FROM users WHERE license_url IS NOT NULL;

-- Count cars that had license URLs (should be 0 after migration)
SELECT COUNT(*) as cars_with_license FROM cars WHERE license_url IS NOT NULL;

-- Show sample of migrated data
SELECT 
    u.id as user_id,
    u.email,
    u.license_url,
    COUNT(c.id) as car_count
FROM users u
LEFT JOIN cars c ON u.id = c.user_id
WHERE u.license_url IS NOT NULL
GROUP BY u.id, u.email, u.license_url
LIMIT 5;
