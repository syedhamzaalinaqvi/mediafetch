# 🎬 MediaFetch - Social Media Video Downloader

A modern, beautiful web application for downloading videos from YouTube, Instagram, TikTok, Facebook, and 1000+ other platforms.

## ✨ Features

- 🎥 **Multi-Platform Support**: YouTube, Instagram, TikTok, Facebook, Twitter, Reddit, Vimeo, and more
- 🎨 **Modern UI**: Beautiful gradient design with glassmorphism effects
- ⚡ **Fast & Reliable**: Powered by yt-dlp for robust video extraction
- 📱 **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- 🔒 **Privacy First**: No data stored, completely secure
- 🎯 **Quality Selection**: Choose from multiple video quality options

## 🚀 Local Development

### Prerequisites
- Python 3.11 or higher
- pip (Python package manager)

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd mediafetch
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the development server:
```bash
python app.py
```

4. Open your browser and navigate to `http://localhost:5000`

## 🌐 Deploying to Vercel

### Quick Deploy

1. Install Vercel CLI:
```bash
npm install -g vercel
```

2. Deploy to Vercel:
```bash
vercel
```

3. Follow the prompts to complete deployment

### Configuration

The project includes a `vercel.json` configuration file that:
- Routes API requests to serverless functions in `/api`
- Serves static files from `/public`
- Handles proper routing for the single-page application

### Important Notes for Vercel Deployment

⚠️ **Serverless Limitations**: Vercel serverless functions have limitations:
- 10-second execution timeout (Hobby plan)
- 50MB response size limit
- No persistent file system

For production use with large video downloads, consider:
- Using direct download links (current implementation)
- Implementing a queue system with background workers
- Using a dedicated server or cloud storage solution

## 📁 Project Structure

```
mediafetch/
├── api/                    # Vercel serverless functions
│   ├── info.py            # Video metadata extraction
│   └── download.py        # Download handling
├── public/                 # Static files
│   └── index.html         # Main application
├── app.py                 # Local development server
├── requirements.txt       # Python dependencies
├── vercel.json           # Vercel configuration
└── README.md             # This file
```

## 🛠️ Tech Stack

- **Backend**: Flask + yt-dlp
- **Frontend**: HTML5, Tailwind CSS, Vanilla JavaScript
- **Deployment**: Vercel Serverless Functions

## 🔧 API Endpoints

### POST /api/info
Extract video metadata from a URL

**Request Body:**
```json
{
  "url": "https://www.youtube.com/watch?v=..."
}
```

**Response:**
```json
{
  "title": "Video Title",
  "thumbnail": "https://...",
  "duration": 180,
  "uploader": "Channel Name",
  "platform": "youtube",
  "formats": [...]
}
```

### POST /api/download
Initiate video download

**Request Body:**
```json
{
  "url": "https://www.youtube.com/watch?v=...",
  "format_id": "best"
}
```

## 📝 Usage

1. Paste a video URL from any supported platform
2. Click "Fetch" to retrieve video information
3. Select your preferred quality/format
4. Click "Download Video"

## 🌟 Supported Platforms

YouTube, Facebook, Instagram, TikTok, Twitter, Reddit, Vimeo, Dailymotion, Twitch, and 1000+ more sites supported by [yt-dlp](https://github.com/yt-dlp/yt-dlp).

## ⚖️ Legal Notice

This tool is for personal use only. Please respect copyright laws and platform terms of service. Only download videos you have the right to download.

## 📄 License

MIT License - feel free to use this project for personal or commercial purposes.

## 🤝 Contributing

Contributions are welcome! Feel free to submit issues or pull requests.

---

Made with ❤️ for the internet
