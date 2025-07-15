# Deployment Guide - Web Interface

This guide explains how to deploy the Universal Theme Extraction System web interface online for public access.

## 🚀 Deployment Options

### 1. Streamlit Cloud (Recommended - Free)

**Streamlit Cloud** is the easiest way to deploy your app for free.

#### Prerequisites

- GitHub account
- Public GitHub repository with your code

#### Steps

1. **Push code to GitHub**:

   ```bash
   git add .
   git commit -m "Add web interface"
   git push origin main
   ```

2. **Visit [Streamlit Cloud](https://streamlit.io/cloud)**

3. **Connect your GitHub account**

4. **Deploy your app**:

   - Click "New app"
   - Select your repository
   - Set main file: `streamlit_app.py`
   - Click "Deploy"

5. **Configure secrets** (for API keys):
   - Go to app settings
   - Add secrets in TOML format:
     ```toml
     OPENAI_API_KEY = "your_key_here"
     GEMINI_API_KEY = "your_key_here"
     OPENROUTER_API_KEY = "your_key_here"
     ```

#### Pros

- ✅ Free hosting
- ✅ Automatic deployments
- ✅ HTTPS included
- ✅ Easy to use

#### Cons

- ⚠️ Public repositories only (for free tier)
- ⚠️ Resource limitations

### 2. Heroku

**Heroku** provides reliable hosting with good free tier options.

#### Prerequisites

- Heroku account
- Heroku CLI installed

#### Steps

1. **Create Heroku app**:

   ```bash
   heroku create your-app-name
   ```

2. **Create Procfile**:

   ```bash
   echo "web: streamlit run streamlit_app.py --server.port=$PORT --server.address=0.0.0.0" > Procfile
   ```

3. **Set environment variables**:

   ```bash
   heroku config:set OPENAI_API_KEY="your_key_here"
   heroku config:set GEMINI_API_KEY="your_key_here"
   heroku config:set OPENROUTER_API_KEY="your_key_here"
   ```

4. **Deploy**:
   ```bash
   git add .
   git commit -m "Deploy to Heroku"
   git push heroku main
   ```

#### Pros

- ✅ Reliable hosting
- ✅ Good free tier
- ✅ Easy scaling
- ✅ Custom domains

#### Cons

- ⚠️ Requires credit card
- ⚠️ Sleep mode on free tier

### 3. Railway

**Railway** is a modern deployment platform with generous free tier.

#### Prerequisites

- Railway account
- GitHub repository

#### Steps

1. **Visit [Railway](https://railway.app)**

2. **Connect GitHub repository**

3. **Deploy**:

   - Select your repository
   - Railway auto-detects Python
   - Set start command: `streamlit run streamlit_app.py --server.port=$PORT --server.address=0.0.0.0`

4. **Add environment variables**:
   - Go to Variables tab
   - Add your API keys

#### Pros

- ✅ Modern platform
- ✅ Generous free tier
- ✅ Fast deployments
- ✅ Good documentation

### 4. Google Cloud Run

**Google Cloud Run** offers serverless deployment with pay-per-use pricing.

#### Prerequisites

- Google Cloud account
- Docker installed
- Google Cloud CLI

#### Steps

1. **Create Dockerfile**:

   ```dockerfile
   FROM python:3.9-slim

   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt

   COPY . .

   EXPOSE 8080
   CMD streamlit run streamlit_app.py --server.port=8080 --server.address=0.0.0.0
   ```

2. **Build and deploy**:

   ```bash
   gcloud run deploy theme-extractor \
     --source . \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated
   ```

3. **Set environment variables**:
   ```bash
   gcloud run services update theme-extractor \
     --set-env-vars OPENAI_API_KEY="your_key_here" \
     --region us-central1
   ```

#### Pros

- ✅ Serverless (pay per use)
- ✅ Scales to zero
- ✅ High performance
- ✅ Google infrastructure

#### Cons

- ⚠️ More complex setup
- ⚠️ Requires billing account

## 🔒 Security Considerations

### API Key Management

**Never expose API keys in your code!** Use environment variables or secrets management.

#### For Streamlit Cloud:

```python
import streamlit as st

# Use Streamlit secrets
openai_key = st.secrets.get("OPENAI_API_KEY", "")
```

#### For other platforms:

```python
import os

# Use environment variables
openai_key = os.getenv("OPENAI_API_KEY", "")
```

### Rate Limiting

Consider implementing rate limiting to prevent abuse:

```python
import time
from collections import defaultdict

# Simple rate limiting
user_requests = defaultdict(list)

def rate_limit_check(user_ip, max_requests=10, window=3600):
    current_time = time.time()
    user_requests[user_ip] = [
        req_time for req_time in user_requests[user_ip]
        if current_time - req_time < window
    ]

    if len(user_requests[user_ip]) >= max_requests:
        return False

    user_requests[user_ip].append(current_time)
    return True
```

### Input Validation

Always validate user inputs:

```python
import re
from urllib.parse import urlparse

def validate_url(url):
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False

def sanitize_input(text):
    # Remove potentially harmful characters
    return re.sub(r'[<>\"\'&]', '', text)
```

## 📊 Performance Optimization

### Caching

Use Streamlit's caching to improve performance:

```python
import streamlit as st

@st.cache_data
def analyze_website_cached(url, max_articles):
    # Your analysis logic here
    return results
```

### Resource Management

Monitor resource usage:

```python
import psutil
import streamlit as st

def show_resource_usage():
    cpu_percent = psutil.cpu_percent()
    memory_percent = psutil.virtual_memory().percent

    st.sidebar.metric("CPU Usage", f"{cpu_percent}%")
    st.sidebar.metric("Memory Usage", f"{memory_percent}%")
```

## 🔧 Configuration for Production

### Environment Variables

Set these environment variables for production:

```bash
# Required for some platforms
STREAMLIT_SERVER_HEADLESS=true
STREAMLIT_SERVER_PORT=8080
STREAMLIT_SERVER_ADDRESS=0.0.0.0

# Optional optimizations
STREAMLIT_SERVER_MAX_UPLOAD_SIZE=200
STREAMLIT_SERVER_ENABLE_CORS=false
```

### Logging

Configure proper logging for production:

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('app.log')
    ]
)
```

## 🚀 Quick Deploy Commands

### Streamlit Cloud

```bash
# Just push to GitHub and use the web interface
git add .
git commit -m "Deploy web interface"
git push origin main
```

### Heroku

```bash
heroku create your-app-name
echo "web: streamlit run streamlit_app.py --server.port=\$PORT --server.address=0.0.0.0" > Procfile
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

### Railway

```bash
# Use the web interface to connect GitHub repo
# Or use Railway CLI:
railway login
railway link
railway up
```

## 📞 Support

For deployment issues:

- **Streamlit Cloud**: [Documentation](https://docs.streamlit.io/streamlit-cloud)
- **Heroku**: [Dev Center](https://devcenter.heroku.com/)
- **Railway**: [Documentation](https://docs.railway.app/)
- **Google Cloud**: [Cloud Run Documentation](https://cloud.google.com/run/docs)

## 🎉 Success!

Once deployed, your web interface will be accessible at:

- **Streamlit Cloud**: `https://your-app-name.streamlit.app`
- **Heroku**: `https://your-app-name.herokuapp.com`
- **Railway**: `https://your-app-name.railway.app`
- **Google Cloud**: `https://theme-extractor-xyz.a.run.app`

Users can now access your theme extraction system from anywhere with just a web browser! 🌐
