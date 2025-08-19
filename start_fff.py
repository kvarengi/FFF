#!/usr/bin/env python3
"""
Фонд Фертильности "Ферзь" (ФФФ) - Quick Start Script
Start the complete system with one command

Usage:
    python start_fff.py
"""

import asyncio
import subprocess
import sys
import os
from pathlib import Path

def print_banner():
    """Print the ФФФ banner"""
    banner = """
    ╔══════════════════════════════════════════════════════╗
    ║              🌸 Фонд Фертильности "Ферзь" 🌸          ║
    ║                                                      ║
    ║    За каждую победу фертильности:                    ║
    ║    💎 1:1 Mana + Money rewards                       ║
    ║    🤖 Exchange Bot: Mana ↔ Money                     ║
    ║    🎯 Automatic victory tracking                     ║
    ║                                                      ║
    ║    Fertility Fund "Queen" (FFF)                      ║
    ╚══════════════════════════════════════════════════════╝
    """
    print(banner)

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'fastapi',
        'uvicorn',
        'asyncpg',
        'sqlalchemy',
        'redis',
        'python-jose',
        'passlib'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} (missing)")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        print("Installing missing dependencies...")
        
        try:
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
            ])
            print("✅ Dependencies installed successfully!")
        except subprocess.CalledProcessError:
            print("❌ Failed to install dependencies")
            print("Please run: pip install -r requirements.txt")
            return False
    
    return True

def setup_environment():
    """Setup environment variables"""
    print("🔧 Setting up environment...")
    
    # Create necessary directories
    dirs_to_create = ['logs', 'uploads', 'data']
    for dir_name in dirs_to_create:
        Path(dir_name).mkdir(exist_ok=True)
        print(f"  📁 Created {dir_name}/ directory")
    
    # Set environment variables if not set
    env_vars = {
        'DATABASE_URL': 'postgresql://fff_user:fff_dev_password@localhost:5432/globalfertil_dev',
        'REDIS_URL': 'redis://localhost:6379/0',
        'SECRET_KEY': 'fff_dev_secret_key_2024',
        'DEBUG': 'true',
        'ENVIRONMENT': 'development'
    }
    
    for key, default_value in env_vars.items():
        if key not in os.environ:
            os.environ[key] = default_value
            print(f"  🔑 Set {key}")
    
    print("✅ Environment setup complete!")

def check_services():
    """Check if required services are running"""
    print("🔍 Checking required services...")
    
    # Check PostgreSQL
    try:
        import psycopg2
        conn = psycopg2.connect(
            host="localhost",
            port="5432",
            user="fff_user",
            password="fff_dev_password",
            database="postgres"
        )
        conn.close()
        print("  ✅ PostgreSQL connection successful")
        postgres_ok = True
    except Exception:
        print("  ⚠️  PostgreSQL not connected (will use simulation mode)")
        postgres_ok = False
    
    # Check Redis
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("  ✅ Redis connection successful")
        redis_ok = True
    except Exception:
        print("  ⚠️  Redis not connected (will use memory cache)")
        redis_ok = False
    
    if not postgres_ok or not redis_ok:
        print("\n🐳 To start services with Docker:")
        print("    docker-compose -f docker-compose.dev.yml up -d postgres redis")
        print("\n💡 System will run in simulation mode without external services")
    
    return postgres_ok, redis_ok

async def start_fff_system():
    """Start the ФФФ system"""
    print("🚀 Starting Фонд Фертильности 'Ферзь' system...")
    
    try:
        # Import and run the main system
        from main import main as run_main
        await run_main()
        
    except KeyboardInterrupt:
        print("\n🛑 Shutdown requested by user")
    except Exception as e:
        print(f"\n❌ Error starting system: {e}")
        print("Check logs/fff_system.log for details")

def start_api_server():
    """Start just the API server"""
    print("🌐 Starting API server on http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    
    try:
        subprocess.run([
            sys.executable, '-m', 'uvicorn',
            'backend.api.main:create_app',
            '--factory',
            '--host', '0.0.0.0',
            '--port', '8000',
            '--reload'
        ])
    except KeyboardInterrupt:
        print("\n🛑 API server stopped")

def main():
    """Main entry point"""
    print_banner()
    
    # Parse command line arguments
    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()
    else:
        mode = 'full'
    
    # Check dependencies
    if not check_dependencies():
        return 1
    
    # Setup environment
    setup_environment()
    
    # Check services
    postgres_ok, redis_ok = check_services()
    
    if mode == 'api':
        print("\n🌐 Starting API server only...")
        start_api_server()
    elif mode == 'check':
        print("\n✅ System check complete!")
        return 0
    else:
        print("\n🚀 Starting full ФФФ system...")
        print("Press Ctrl+C to stop")
        print("-" * 50)
        
        try:
            asyncio.run(start_fff_system())
        except KeyboardInterrupt:
            print("\n👋 ФФФ system shutdown complete")
            return 0

if __name__ == "__main__":
    sys.exit(main())
