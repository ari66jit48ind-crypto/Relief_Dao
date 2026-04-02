-- ============================================================
-- ReliefDAO MySQL Setup
-- Run this in MySQL Workbench or mysql command line
-- ============================================================

-- Step 1: Create the database
CREATE DATABASE IF NOT EXISTS reliefdao
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- Step 2: Create a dedicated user
CREATE USER IF NOT EXISTS 'reliefdao_user'@'localhost'
  IDENTIFIED BY 'Relief@2024';

-- Step 3: Grant full access
GRANT ALL PRIVILEGES ON reliefdao.* TO 'reliefdao_user'@'localhost';

FLUSH PRIVILEGES;

-- Step 4: Verify it worked
SHOW DATABASES LIKE 'reliefdao';

-- ============================================================
-- Done! Now go to settings.py and set USE_MYSQL = True
-- Then run: python manage.py migrate
-- ============================================================
