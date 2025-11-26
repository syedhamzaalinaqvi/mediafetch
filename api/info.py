from flask import Flask, request, jsonify
from flask_cors import CORS
import yt_dlp
import traceback

app = Flask(__name__)
CORS(app)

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

if __name__ == '__main__':
    app.run(debug=True)
