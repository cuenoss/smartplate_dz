-- Combined migration script to fix all database errors
-- This adds license_url to users table and vehicle fields to cars table

-- =====================================================
-- 1. Add license_url to users table
-- =====================================================
ALTER TABLE users ADD COLUMN license_url TEXT;

-- Add index for better performance
CREATE INDEX IF NOT EXISTS idx_users_license_url ON users(license_url);

-- =====================================================
-- 2. Add vehicle fields to cars table
-- =====================================================
-- Add vehicle detail fields
ALTER TABLE cars ADD COLUMN chassis_number VARCHAR(50) NOT NULL;
ALTER TABLE cars ADD COLUMN vehicle_type VARCHAR(100) NOT NULL;
ALTER TABLE cars ADD COLUMN vehicle_brand VARCHAR(100) NOT NULL;
ALTER TABLE cars ADD COLUMN registration_number VARCHAR(20) NOT NULL;
ALTER TABLE cars ADD COLUMN fuel_type VARCHAR(20) NOT NULL;
ALTER TABLE cars ADD COLUMN vehicle_registration_url TEXT;

-- Add purchase information fields
ALTER TABLE cars ADD COLUMN purchase_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL;
ALTER TABLE cars ADD COLUMN include_smartstick BOOLEAN DEFAULT FALSE NOT NULL;
ALTER TABLE cars ADD COLUMN purchase_price INTEGER DEFAULT 2500 NOT NULL;

-- =====================================================
-- 3. Add indexes and constraints
-- =====================================================
-- Add indexes for better performance
CREATE INDEX IF NOT EXISTS idx_cars_chassis_number ON cars(chassis_number);
CREATE INDEX IF NOT EXISTS idx_cars_registration_number ON cars(registration_number);
CREATE INDEX IF NOT EXISTS idx_cars_purchase_date ON cars(purchase_date);
CREATE INDEX IF NOT EXISTS idx_cars_fuel_type ON cars(fuel_type);

-- Add constraints for data integrity
ALTER TABLE cars ADD CONSTRAINT cars_chassis_number_unique UNIQUE (chassis_number);
ALTER TABLE cars ADD CONSTRAINT cars_registration_number_unique UNIQUE (registration_number);

-- Add check constraints for fuel type
ALTER TABLE cars ADD CONSTRAINT cars_fuel_type_check 
CHECK (fuel_type IN ('petrol', 'diesel', 'lpg', 'hybrid'));

-- Add check constraint for purchase price
ALTER TABLE cars ADD CONSTRAINT cars_purchase_price_check 
CHECK (purchase_price > 0);

-- =====================================================
-- 4. Update existing records (if any)
-- =====================================================
-- Update existing cars with default values (for backward compatibility)
UPDATE cars SET 
    chassis_number = COALESCE(chassis_number, 'DEFAULT-' || UPPER(SUBSTRING(REPLACE(id, '-', ''), 1, 16))),
    vehicle_type = COALESCE(vehicle_type, 'UNKNOWN'),
    vehicle_brand = COALESCE(vehicle_brand, 'UNKNOWN'),
    registration_number = COALESCE(registration_number, 'REG-' || UPPER(SUBSTRING(REPLACE(id, '-', ''), 1, 8))),
    fuel_type = COALESCE(fuel_type, 'petrol'),
    purchase_date = COALESCE(purchase_date, created_at),
    purchase_price = COALESCE(purchase_price, 2500)
WHERE chassis_number IS NULL OR vehicle_type IS NULL;

-- =====================================================
-- 5. Verification
-- =====================================================
-- Show updated users table structure
SELECT column_name, data_type, is_nullable 
FROM information_schema.columns 
WHERE table_name = 'users' 
ORDER BY ordinal_position;

-- Show updated cars table structure  
SELECT column_name, data_type, is_nullable 
FROM information_schema.columns 
WHERE table_name = 'cars' 
ORDER BY ordinal_position;

-- Count records
SELECT 
    (SELECT COUNT(*) FROM users) as total_users,
    (SELECT COUNT(*) FROM users WHERE license_url IS NOT NULL) as users_with_license,
    (SELECT COUNT(*) FROM cars) as total_cars,
    (SELECT COUNT(*) FROM cars WHERE chassis_number IS NOT NULL) as cars_with_chassis;

-- Success message
SELECT 'All migrations completed successfully!' as status;
