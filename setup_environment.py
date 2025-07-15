#!/usr/bin/env python3
"""
Environment Setup Script for AARP Health Channel Analysis
"""

import os
import sys

def create_env_file():
    """Create a .env file template"""
    env_content = """# AARP Health Channel Analysis - Environment Variables
# Copy this file to .env and fill in your API keys

# OpenAI API Key (optional - for GPT-based theme extraction)
OPENAI_API_KEY=your_openai_api_key_here

# Google Gemini API Key (optional - for Gemini-based theme extraction)
GEMINI_API_KEY=your_gemini_api_key_here

# Note: Hugging Face models run locally and don't require API keys
"""
    
    with open('.env.template', 'w') as f:
        f.write(env_content)
    
    print("✅ Created .env.template file")
    print("💡 Copy .env.template to .env and add your API keys")

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'requests',
        'beautifulsoup4',
        'pandas',
        'numpy',
        'streamlit',
        'plotly'
    ]
    
    optional_packages = [
        'openai',
        'google-generativeai',
        'transformers',
        'torch',
        'scikit-learn',
        'nltk'
    ]
    
    missing_required = []
    missing_optional = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing_required.append(package)
    
    print("\n🔧 Optional packages:")
    for package in optional_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"⚠️  {package} (optional)")
            missing_optional.append(package)
    
    if missing_required:
        print(f"\n❌ Missing required packages: {', '.join(missing_required)}")
        print("💡 Install with: pip install -r requirements.txt")
        return False
    
    if missing_optional:
        print(f"\n💡 Optional packages not installed: {', '.join(missing_optional)}")
        print("💡 Install for enhanced functionality: pip install -r requirements.txt")
    
    return True

def create_directories():
    """Create necessary directories"""
    directories = ['reports', 'logs']
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created {directory}/ directory")

def main():
    """Main setup function"""
    print("🚀 AARP Health Channel Analysis - Environment Setup")
    print("=" * 60)
    
    # Create directories
    create_directories()
    
    # Create .env template
    create_env_file()
    
    # Check dependencies
    deps_ok = check_dependencies()
    
    print("\n" + "=" * 60)
    print("📋 Setup Summary:")
    print("✅ Created necessary directories")
    print("✅ Created .env.template file")
    
    if deps_ok:
        print("✅ All required dependencies are installed")
    else:
        print("❌ Some dependencies are missing")
    
    print("\n🎯 Next Steps:")
    print("1. Copy .env.template to .env")
    print("2. Add your API keys to .env (optional)")
    print("3. Run: python test_aarp_scraper.py")
    print("4. Run: python aarp_health_scraper.py")
    print("5. Run: streamlit run dashboard.py")
    
    print("\n💡 For API keys:")
    print("   - OpenAI: https://platform.openai.com/api-keys")
    print("   - Gemini: https://makersuite.google.com/app/apikey")

if __name__ == "__main__":
    main() 