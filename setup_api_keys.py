#!/usr/bin/env python3
"""
API Key Setup Script for Universal Theme Extraction System

This script helps users configure their OpenAI and Google Gemini API keys
in the config.yaml file for easy access to advanced LLM features.
"""

import yaml
import os
import getpass
from pathlib import Path

def load_config():
    """Load the current configuration"""
    config_path = "config.yaml"
    try:
        with open(config_path, 'r') as file:
            return yaml.safe_load(file)
    except FileNotFoundError:
        print("❌ config.yaml not found. Please run the system first to generate it.")
        return None

def save_config(config):
    """Save the updated configuration"""
    config_path = "config.yaml"
    try:
        with open(config_path, 'w') as file:
            yaml.dump(config, file, default_flow_style=False, indent=2)
        print("✅ Configuration saved successfully!")
        return True
    except Exception as e:
        print(f"❌ Error saving configuration: {e}")
        return False

def setup_api_keys():
    """Interactive API key setup"""
    print("🔑 API Key Setup for Universal Theme Extraction System")
    print("=" * 60)
    print()
    print("This script will help you configure your API keys for:")
    print("• OpenAI GPT (preferred provider)")
    print("• Google Gemini (fallback provider)")
    print("• OpenRouter (open-source models backup)")
    print()
    print("💡 Note: API keys are optional. The system works without them")
    print("   using universal keyword extraction as a fallback.")
    print()
    
    # Load current config
    config = load_config()
    if not config:
        return False
    
    # Ensure api_keys section exists
    if 'llm' not in config:
        config['llm'] = {}
    if 'api_keys' not in config['llm']:
        config['llm']['api_keys'] = {}
    
    # Get current values
    current_openai = config['llm']['api_keys'].get('openai', '')
    current_gemini = config['llm']['api_keys'].get('gemini', '')
    current_openrouter = config['llm']['api_keys'].get('openrouter', '')
    
    print("📋 Current Configuration:")
    print(f"   OpenAI API Key: {'✅ Set' if current_openai else '❌ Not set'}")
    print(f"   Gemini API Key: {'✅ Set' if current_gemini else '❌ Not set'}")
    print(f"   OpenRouter API Key: {'✅ Set' if current_openrouter else '❌ Not set'}")
    print()
    
    # OpenAI setup
    print("🤖 OpenAI GPT Setup (Optional)")
    print("-" * 40)
    print("Get your API key from: https://platform.openai.com/api-keys")
    print()
    
    if current_openai:
        update_openai = input("OpenAI API key already set. Update it? (y/N): ").lower().strip()
        if update_openai != 'y':
            print("⏭️  Skipping OpenAI setup")
        else:
            openai_key = getpass.getpass("Enter your OpenAI API key: ").strip()
            if openai_key:
                config['llm']['api_keys']['openai'] = openai_key
                print("✅ OpenAI API key updated!")
            else:
                print("⏭️  OpenAI API key not changed")
    else:
        openai_key = getpass.getpass("Enter your OpenAI API key (or press Enter to skip): ").strip()
        if openai_key:
            config['llm']['api_keys']['openai'] = openai_key
            print("✅ OpenAI API key set!")
        else:
            print("⏭️  OpenAI API key skipped")
    
    print()
    
    # Gemini setup
    print("🧠 Google Gemini Setup (Optional)")
    print("-" * 40)
    print("Get your API key from: https://makersuite.google.com/app/apikey")
    print()
    
    if current_gemini:
        update_gemini = input("Gemini API key already set. Update it? (y/N): ").lower().strip()
        if update_gemini != 'y':
            print("⏭️  Skipping Gemini setup")
        else:
            gemini_key = getpass.getpass("Enter your Google Gemini API key: ").strip()
            if gemini_key:
                config['llm']['api_keys']['gemini'] = gemini_key
                print("✅ Gemini API key updated!")
            else:
                print("⏭️  Gemini API key not changed")
    else:
        gemini_key = getpass.getpass("Enter your Google Gemini API key (or press Enter to skip): ").strip()
        if gemini_key:
            config['llm']['api_keys']['gemini'] = gemini_key
            print("✅ Gemini API key set!")
        else:
            print("⏭️  Gemini API key skipped")
    
    print()
    
    # OpenRouter setup
    print("🌐 OpenRouter Setup (Optional)")
    print("-" * 40)
    print("Get your API key from: https://openrouter.ai/keys")
    print("Access to open-source models: LLaMA, Mistral, Claude, etc.")
    print()
    
    if current_openrouter:
        update_openrouter = input("OpenRouter API key already set. Update it? (y/N): ").lower().strip()
        if update_openrouter != 'y':
            print("⏭️  Skipping OpenRouter setup")
        else:
            openrouter_key = getpass.getpass("Enter your OpenRouter API key: ").strip()
            if openrouter_key:
                config['llm']['api_keys']['openrouter'] = openrouter_key
                print("✅ OpenRouter API key updated!")
            else:
                print("⏭️  OpenRouter API key not changed")
    else:
        openrouter_key = getpass.getpass("Enter your OpenRouter API key (or press Enter to skip): ").strip()
        if openrouter_key:
            config['llm']['api_keys']['openrouter'] = openrouter_key
            print("✅ OpenRouter API key set!")
        else:
            print("⏭️  OpenRouter API key skipped")
    
    print()
    
    # Save configuration
    print("💾 Saving configuration...")
    if save_config(config):
        print()
        print("🎉 Setup Complete!")
        print("=" * 60)
        
        # Show final status
        final_config = load_config()
        openai_set = bool(final_config['llm']['api_keys'].get('openai', ''))
        gemini_set = bool(final_config['llm']['api_keys'].get('gemini', ''))
        openrouter_set = bool(final_config['llm']['api_keys'].get('openrouter', ''))
        
        print("📊 Final Configuration:")
        print(f"   OpenAI GPT: {'✅ Available' if openai_set else '❌ Not available'}")
        print(f"   Google Gemini: {'✅ Available' if gemini_set else '❌ Not available'}")
        print(f"   OpenRouter: {'✅ Available' if openrouter_set else '❌ Not available'}")
        
        if openai_set or gemini_set:
            print()
            print("🚀 You can now use advanced LLM features!")
            print("   Run: python theme_extractor.py --url https://example.com")
        else:
            print()
            print("🌍 System will use universal keyword extraction")
            print("   Run: python theme_extractor.py --url https://example.com")
        
        print()
        print("💡 Tips:")
        print("   • API keys are stored securely in config.yaml")
        print("   • You can also set keys via environment variables")
        print("   • The system works without API keys using fallback")
        
        return True
    else:
        return False

def main():
    """Main function"""
    try:
        setup_api_keys()
    except KeyboardInterrupt:
        print("\n\n⏹️  Setup cancelled by user")
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")

if __name__ == "__main__":
    main() 