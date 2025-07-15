# Quick Start Guide

Get the Universal Theme Extraction System running in 5 minutes!

## 🚀 Installation (2 minutes)

```bash
# 1. Navigate to the project directory
cd AARP

# 2. Install dependencies
pip install -r requirements.txt

# 3. You're ready to go!
```

## 🎯 First Analysis (3 minutes)

### Option 1: Interactive Mode (Easiest)

```bash
python run_theme_analysis.py
```

Follow the prompts:

1. Enter a website URL (e.g., `https://www.bbc.com/news`)
2. Press Enter to use defaults
3. Watch the analysis run!

### Option 2: Command Line (Fastest)

```bash
# Analyze BBC News (50 articles)
python run_theme_analysis.py --url https://www.bbc.com/news

# Analyze TechCrunch (25 articles)
python run_theme_analysis.py --url https://techcrunch.com --articles 25
```

## 📊 View Results

After analysis completes, check these files:

- `theme_analysis_report.json` - Detailed analysis results
- `theme_analysis_report.csv` - Spreadsheet format
- `executive_summary.md` - AI-generated insights
- Various `.png` files - Visualizations

## 🔧 Optional: Add API Keys for Better Results

```bash
# Interactive setup
python setup_api_keys.py

# Or manually create .env file:
echo "OPENAI_API_KEY=your_key_here" > .env
echo "GEMINI_API_KEY=your_key_here" >> .env
```

## 🎨 Advanced Features

```bash
# Run advanced clustering analysis
python advanced_clustering.py

# Generate comprehensive visualizations
python advanced_analytics.py

# Test with multiple websites
python test_universal_themes.py
```

## 🛠️ Common Issues & Solutions

**Problem**: No articles found
**Solution**: Try a different website or check the URL

**Problem**: Slow performance
**Solution**: Reduce articles: `--articles 10`

**Problem**: Theme extraction fails
**Solution**: System automatically falls back to keyword extraction

## 📋 Example Websites That Work Well

- News: `https://www.bbc.com/news`, `https://www.cnn.com`
- Tech: `https://techcrunch.com`, `https://www.wired.com`
- Business: `https://www.reuters.com`, `https://www.bloomberg.com`
- Health: `https://www.healthline.com`, `https://www.webmd.com`

## 🎉 What's Next?

1. **Explore Results**: Check the generated reports and visualizations
2. **Try Different Websites**: Test with various domains
3. **Customize Settings**: Edit `config.yaml` for specific needs
4. **Add API Keys**: Get better theme extraction with LLM providers

## 📞 Need Help?

- Check the main `README.md` for detailed documentation
- Review `TECHNICAL_DOCUMENTATION.md` for implementation details
- Test the system with a small analysis: `python run_theme_analysis.py --url https://www.bbc.com/news --articles 5`

**Happy analyzing! 🎯**
