#!/usr/bin/env python
"""
ReliefDAO Smart Launcher
========================
Run this script to automatically:
1. Detect if MySQL is available
2. Switch to MySQL if found, else use SQLite
3. Run migrations
4. Load demo data
5. Start the server

Usage:
    python run.py          # Auto-detect DB and start
    python run.py --mysql  # Force MySQL
    python run.py --sqlite # Force SQLite
    python run.py --setup  # Only run setup (no server)
"""
import os
import sys
import subprocess


def run(cmd, check=True):
    print(f"  > {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=False)
    if check and result.returncode != 0:
        print(f"\n❌ Command failed: {cmd}")
        sys.exit(1)
    return result.returncode == 0


def check_mysql():
    """Try to connect to MySQL and see if our DB exists."""
    try:
        import pymysql
        conn = pymysql.connect(
            host='localhost', user='reliefdao_user',
            password='Relief@2024', database='reliefdao',
            connect_timeout=3
        )
        conn.close()
        return True
    except Exception:
        pass
    try:
        import MySQLdb
        conn = MySQLdb.connect(
            host='localhost', user='reliefdao_user',
            passwd='Relief@2024', db='reliefdao',
            connect_timeout=3
        )
        conn.close()
        return True
    except Exception:
        return False


def enable_mysql_in_settings(enable: bool):
    """Flip USE_MYSQL flag in settings.py."""
    settings_path = os.path.join('reliefdao', 'settings.py')
    with open(settings_path, 'r') as f:
        content = f.read()
    if enable:
        content = content.replace('USE_MYSQL = False', 'USE_MYSQL = True')
        print("  ✅ MySQL enabled in settings.py")
    else:
        content = content.replace('USE_MYSQL = True', 'USE_MYSQL = False')
        print("  ✅ SQLite enabled in settings.py")
    with open(settings_path, 'w') as f:
        f.write(content)


def main():
    args = sys.argv[1:]
    force_mysql = '--mysql' in args
    force_sqlite = '--sqlite' in args
    setup_only = '--setup' in args

    print("=" * 60)
    print("  🌊 ReliefDAO Smart Launcher")
    print("=" * 60)

    # ── Decide which DB to use ─────────────────────────────────
    if force_mysql:
        use_mysql = True
        print("\n🔵 Forced MySQL mode")
    elif force_sqlite:
        use_mysql = False
        print("\n🟡 Forced SQLite mode")
    else:
        print("\n🔍 Auto-detecting database...")
        use_mysql = check_mysql()
        if use_mysql:
            print("  ✅ MySQL found and reachable!")
        else:
            print("  ⚠️  MySQL not reachable — using SQLite (works fine for demo)")

    enable_mysql_in_settings(use_mysql)

    # ── Install dependencies ───────────────────────────────────
    print("\n📦 Installing Python packages...")
    run("pip install django pillow --quiet")
    if use_mysql:
        ok = run("pip install mysqlclient --quiet", check=False)
        if not ok:
            ok = run("pip install pymysql --quiet", check=False)
            if ok:
                # Patch Django to accept pymysql
                patch = """
import pymysql
pymysql.install_as_MySQLdb()
"""
                init_path = os.path.join('reliefdao', '__init__.py')
                with open(init_path, 'w') as f:
                    f.write(patch)
                print("  ✅ Using PyMySQL as MySQL driver")
            else:
                print("  ⚠️  MySQL driver install failed — switching to SQLite")
                use_mysql = False
                enable_mysql_in_settings(False)

    # ── Migrations ────────────────────────────────────────────
    print("\n🗄️  Running database migrations...")
    run("python manage.py makemigrations core")
    run("python manage.py migrate")

    # ── Demo data ─────────────────────────────────────────────
    print("\n🌱 Loading demo data...")
    run("python setup_demo.py")

    if setup_only:
        print("\n✅ Setup complete! Run:  python manage.py runserver")
        return

    # ── Start server ──────────────────────────────────────────
    print("\n" + "=" * 60)
    print("  🚀 Starting ReliefDAO server...")
    print("  🌐 Open: http://127.0.0.1:8000")
    print("  ⚙️  Admin: http://127.0.0.1:8000/admin/")
    print("\n  Demo logins:")
    print("    Donor     →  donor_raj      / Donor@123")
    print("    NGO       →  ngo_priya      / NGO@1234")
    print("    Validator →  validator_arjun/ Valid@123")
    print("    DAO       →  dao_member     / DAO@12345")
    print("    Admin     →  admin_relief   / Admin@123")
    print("=" * 60)
    print("  Press Ctrl+C to stop\n")

    os.system("python manage.py runserver")


if __name__ == '__main__':
    main()
