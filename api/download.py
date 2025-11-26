from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import yt_dlp
import os
import tempfile
import traceback

app = Flask(__name__)
CORS(app)

@app.route('/api/download', methods=['POST', 'GET'])
def download_video():
    try:
        if request.method == 'POST':
            data = request.get_json()
            url = data.get('url')
            format_id = data.get('format_id', 'best')
        else:
            url = request.args.get('url')
            format_id = request.args.get('format_id', 'best')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        ydl_opts = {
            'format': 'best[ext=mp4]/bestvideo[ext=mp4]+bestaudio[ext=m4a]/best',
            'quiet': True,
            'no_warnings': True,
            'prefer_free_formats': True,
        }
        
        if format_id != 'best':
            selected_format = f'{format_id}+bestaudio/best[format_id={format_id}]/{format_id}'
            ydl_opts['format'] = selected_format
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            download_url = None
            
            if 'requested_formats' in info:
                for fmt in info['requested_formats']:
                    if fmt.get('vcodec') != 'none' and fmt.get('acodec') != 'none':
                        download_url = fmt.get('url')
                        break
                if not download_url:
                    return jsonify({
                        'error': 'This video requires merging audio and video streams. Please try a different quality option or use a desktop application for best results.'
                    }), 400
            else:
                download_url = info.get('url')
            
            if not download_url:
                return jsonify({
                    'error': 'Could not extract a direct download URL. This video may require special handling.'
                }), 400
            
            return jsonify({
                'success': True,
                'download_url': download_url,
                'title': info.get('title', 'video'),
                'ext': info.get('ext', 'mp4')
            })
    
    except Exception as e:
        error_msg = str(e)
        traceback.print_exc()
        return jsonify({'error': f'Failed to get download link: {error_msg}'}), 500

if __name__ == '__main__':
    app.run(debug=True)
