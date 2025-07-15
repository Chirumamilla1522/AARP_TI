#!/usr/bin/env python3
"""
Launch script for the Universal Theme Extraction System Web Interface

This script starts the Streamlit web application for easy browser-based access
to the theme extraction system.
"""

import subprocess
import sys
import os
import webbrowser
import time
from pathlib import Path

def check_requirements():
    """Check if required packages are installed"""
    required_packages = [
        'streamlit',
        'plotly',
        'wordcloud',
        'matplotlib',
        'pandas'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n🔧 Please install missing packages:")
        print("   pip install -r requirements.txt")
        return False
    
    return True

def launch_streamlit():
    """Launch the Streamlit application"""
    # Check if streamlit_app.py exists
    if not Path("streamlit_app.py").exists():
        print("❌ streamlit_app.py not found in current directory")
        print("   Please run this script from the project root directory")
        return False
    
    print("🚀 Starting Universal Theme Extraction System Web Interface...")
    print("📱 The web interface will open in your default browser")
    print("🔗 If it doesn't open automatically, go to: http://localhost:8501")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 60)
    
    try:
        # Start Streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.headless", "false",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\n👋 Shutting down web interface...")
        return True
    except Exception as e:
        print(f"❌ Error starting Streamlit: {e}")
        return False

def main():
    """Main function"""
    print("🧠 Universal Theme Extraction System - Web Interface Launcher")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not Path("theme_extractor.py").exists():
        print("❌ theme_extractor.py not found")
        print("   Please run this script from the project root directory")
        return
    
    # Check requirements
    if not check_requirements():
        return
    
    print("✅ All requirements satisfied")
    print("🌐 Launching web interface...")
    
    # Launch Streamlit
    launch_streamlit()

if __name__ == "__main__":
    main() 