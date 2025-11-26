from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import yt_dlp
import traceback
import os

app = Flask(__name__, static_folder='public')
CORS(app)

@app.route('/')
def index():
    return send_from_directory('public', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('public', path)

@app.route('/api/info', methods=['POST', 'GET'])
def get_video_info():
    try:
        if request.method == 'POST':
            data = request.get_json()
            url = data.get('url')
        else:
            url = request.args.get('url')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            formats = []
            if 'formats' in info:
                seen_qualities = set()
                for f in info['formats']:
                    if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                        quality_label = f.get('format_note', f.get('height', 'unknown'))
                        if quality_label not in seen_qualities:
                            formats.append({
                                'format_id': f.get('format_id'),
                                'quality': quality_label,
                                'ext': f.get('ext', 'mp4'),
                                'filesize': f.get('filesize'),
                                'height': f.get('height'),
                                'width': f.get('width')
                            })
                            seen_qualities.add(quality_label)
            
            formats = sorted(formats, key=lambda x: x.get('height', 0) if x.get('height') else 0, reverse=True)
            
            result = {
                'title': info.get('title', 'Unknown'),
                'thumbnail': info.get('thumbnail', ''),
                'duration': info.get('duration', 0),
                'uploader': info.get('uploader', 'Unknown'),
                'formats': formats[:10],
                'platform': info.get('extractor', 'Unknown')
            }
            
            return jsonify(result)
    
    except Exception as e:
        error_msg = str(e)
        traceback.print_exc()
        return jsonify({'error': f'Failed to extract video info: {error_msg}'}), 500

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
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
