# MediaFetch - Social Media Video Downloader

## Overview
MediaFetch is a modern web application that allows users to download videos from various social media platforms including YouTube, Facebook, Instagram, TikTok, Twitter, and more. Built with Python (Flask) and yt-dlp, optimized for Vercel deployment.

## Recent Changes
- November 26, 2025: Completed MediaFetch implementation with working video download functionality
  - Created Flask API endpoints for video info extraction and downloads
  - Built modern responsive UI with gradient theme and glassmorphism effects
  - Implemented progressive format handling for direct downloads
  - Optimized for Vercel serverless deployment
  - Added comprehensive error handling and user feedback

## Project Architecture
### Backend (Serverless Functions)
- `/api/info.py` - Extract video metadata (title, thumbnail, formats)
- `/api/download.py` - Handle video downloads with quality selection
- Uses yt-dlp library for video extraction
- Flask with CORS support for API endpoints

### Frontend
- `/public/index.html` - Single-page application
- Modern gradient theme with responsive design
- Real-time video info preview
- Multiple quality/format options

### Deployment
- Optimized for Vercel serverless deployment
- Static frontend served from `/public`
- Python serverless functions in `/api`
- Configuration in `vercel.json`

## Dependencies
- Flask 3.0.0 - Web framework
- yt-dlp 2024.11.18 - Video downloader library
- flask-cors 4.0.0 - CORS support

## Supported Platforms
YouTube, Facebook, Instagram, TikTok, Twitter, Reddit, Vimeo, Dailymotion, and 1000+ more sites supported by yt-dlp.
