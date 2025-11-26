from flask import Flask, request, jsonify, send_from_directory, Response, stream_with_context
from flask_cors import CORS
import yt_dlp
import traceback
import os
import requests
import io
import tempfile

app = Flask(__name__, static_folder='public')
CORS(app)

COBALT_API = "https://api.cobalt.tools"

def is_youtube_url(url):
    youtube_patterns = ['youtube.com', 'youtu.be', 'youtube.co']
    return any(pattern in url.lower() for pattern in youtube_patterns)

def is_instagram_url(url):
    instagram_patterns = ['instagram.com', 'instagr.am']
    return any(pattern in url.lower() for pattern in instagram_patterns)

def is_tiktok_url(url):
    tiktok_patterns = ['tiktok.com', 'vm.tiktok.com', 'vt.tiktok.com']
    return any(pattern in url.lower() for pattern in tiktok_patterns)

def get_video_via_cobalt(url):
    try:
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        payload = {
            "url": url,
            "vQuality": "720"
        }
        response = requests.post(COBALT_API, json=payload, headers=headers, timeout=30)
        data = response.json()
        
        if data.get('status') == 'picker' and 'picker' in data:
            video_item = next((item for item in data['picker'] if item.get('type') == 'video'), None)
            if video_item:
                return {'url': video_item.get('url')}
        elif data.get('status') == 'redirect' or data.get('status') == 'stream':
            return {'url': data.get('url')}
        elif data.get('url'):
            return {'url': data.get('url')}
        
        return None
    except Exception as e:
        print(f"Cobalt API error: {e}")
        return None

def get_ydl_opts():
    return {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': False,
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        },
        'extractor_args': {
            'youtube': {
                'player_client': ['web', 'android'],
                'skip': ['dash', 'hls'],
            }
        },
    }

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
        
        ydl_opts = get_ydl_opts()
        
        try:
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
                
                if not formats:
                    formats = [{'format_id': 'best', 'quality': 'Best Available', 'ext': 'mp4', 'height': 720}]
                
                result = {
                    'title': info.get('title', 'Unknown'),
                    'thumbnail': info.get('thumbnail', ''),
                    'duration': info.get('duration', 0),
                    'uploader': info.get('uploader', 'Unknown'),
                    'formats': formats[:10],
                    'platform': info.get('extractor', 'Unknown')
                }
                
                return jsonify(result)
                
        except Exception as ydl_error:
            error_str = str(ydl_error).lower()
            
            if 'login' in error_str or 'rate-limit' in error_str or 'cookies' in error_str:
                if is_instagram_url(url):
                    return jsonify({
                        'error': 'Instagram requires login to access this content. Unfortunately, Instagram blocks most automated downloads from servers. Try public Instagram Reels or posts that don\'t require authentication.'
                    }), 503
            
            if 'sign in' in error_str or 'bot' in error_str or 'confirm' in error_str:
                if is_youtube_url(url):
                    cobalt_result = get_video_via_cobalt(url)
                    if cobalt_result:
                        return jsonify({
                            'title': 'YouTube Video',
                            'thumbnail': '',
                            'duration': 0,
                            'uploader': 'YouTube',
                            'formats': [{'format_id': 'cobalt', 'quality': '720p', 'ext': 'mp4', 'height': 720}],
                            'platform': 'youtube',
                            'use_cobalt': True,
                            'cobalt_url': cobalt_result['url']
                        })
                
                return jsonify({
                    'error': 'YouTube is currently blocking requests from this server. This is a known limitation with YouTube. Try other platforms like TikTok, Facebook, Twitter, etc. which work perfectly!'
                }), 503
            
            raise ydl_error
    
    except Exception as e:
        error_msg = str(e)
        traceback.print_exc()
        
        clean_error = error_msg
        if '\x1b[' in clean_error:
            import re
            clean_error = re.sub(r'\x1b\[[0-9;]*m', '', clean_error)
        
        if is_instagram_url(url) and ('login' in clean_error.lower() or 'rate-limit' in clean_error.lower() or 'cookies' in clean_error.lower()):
            return jsonify({
                'error': 'Instagram requires login to access this content. This is a platform limitation - try public content or use other platforms like TikTok, Facebook, or Twitter.'
            }), 503
        
        return jsonify({'error': f'Failed to extract video info: {clean_error}'}), 500

@app.route('/api/download', methods=['POST', 'GET'])
def download_video():
    try:
        if request.method == 'POST':
            data = request.get_json()
            url = data.get('url')
            format_id = data.get('format_id', 'best')
            cobalt_url = data.get('cobalt_url')
        else:
            url = request.args.get('url')
            format_id = request.args.get('format_id', 'best')
            cobalt_url = request.args.get('cobalt_url')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        if cobalt_url:
            return jsonify({
                'success': True,
                'download_url': cobalt_url,
                'title': 'video',
                'ext': 'mp4'
            })
        
        if format_id == 'cobalt' and is_youtube_url(url):
            cobalt_result = get_video_via_cobalt(url)
            if cobalt_result:
                return jsonify({
                    'success': True,
                    'download_url': cobalt_result['url'],
                    'title': 'video',
                    'ext': 'mp4'
                })
            return jsonify({'error': 'Could not get download link. YouTube may be blocking this request.'}), 503
        
        ydl_opts = get_ydl_opts()
        ydl_opts['format'] = 'best[ext=mp4]/bestvideo[ext=mp4]+bestaudio[ext=m4a]/best'
        ydl_opts['prefer_free_formats'] = True
        
        if format_id not in ['best', 'cobalt']:
            selected_format = f'{format_id}+bestaudio/best[format_id={format_id}]/{format_id}'
            ydl_opts['format'] = selected_format
        
        try:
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
                
        except Exception as ydl_error:
            error_str = str(ydl_error).lower()
            
            if 'sign in' in error_str or 'bot' in error_str:
                if is_youtube_url(url):
                    cobalt_result = get_video_via_cobalt(url)
                    if cobalt_result:
                        return jsonify({
                            'success': True,
                            'download_url': cobalt_result['url'],
                            'title': 'video',
                            'ext': 'mp4'
                        })
                
                return jsonify({
                    'error': 'YouTube is currently blocking requests from this server. Try other platforms like TikTok, Instagram, Twitter which work perfectly!'
                }), 503
            
            raise ydl_error
    
    except Exception as e:
        error_msg = str(e)
        traceback.print_exc()
        
        clean_error = error_msg
        if '\x1b[' in clean_error:
            import re
            clean_error = re.sub(r'\x1b\[[0-9;]*m', '', clean_error)
        
        return jsonify({'error': f'Failed to get download link: {clean_error}'}), 500

@app.route('/api/proxy', methods=['GET'])
def proxy_download():
    url = request.args.get('url')
    filename = request.args.get('filename', 'video.mp4')
    
    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': '*/*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Range': 'bytes=0-'
        }
        
        # Extract domain for referer
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            referer = f"{parsed.scheme}://{parsed.netloc}"
            headers['Referer'] = referer
        except:
            pass
        
        resp = requests.get(url, headers=headers, stream=True, timeout=30, allow_redirects=True)
        
        # Check for common errors
        if resp.status_code == 403 or resp.status_code == 401:
            return jsonify({'error': 'Access denied by video server. URL may have expired. Try fetching the video again.'}), 403
        if resp.status_code == 404:
            return jsonify({'error': 'Video URL not found. It may have been deleted or expired.'}), 404
        
        resp.raise_for_status()
        
        content_type = resp.headers.get('Content-Type', 'video/mp4')
        content_length = resp.headers.get('Content-Length')
        
        # Validate we're getting a video file
        if content_length and int(content_length) < 1000:
            return jsonify({'error': 'Downloaded file is too small - likely not a valid video'}), 400
        
        def generate():
            for chunk in resp.iter_content(chunk_size=16384):
                if chunk:
                    yield chunk
        
        response = Response(
            stream_with_context(generate()),
            content_type=content_type
        )
        response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
        response.headers['Access-Control-Allow-Origin'] = '*'
        
        if content_length:
            response.headers['Content-Length'] = content_length
        
        return response
        
    except requests.exceptions.ConnectTimeout:
        return jsonify({'error': 'Connection timeout - server not responding'}), 504
    except requests.exceptions.ReadTimeout:
        return jsonify({'error': 'Download timeout - took too long'}), 504
    except requests.exceptions.HTTPError as e:
        return jsonify({'error': f'Server error: {e.response.status_code}'}), e.response.status_code
    except requests.exceptions.RequestException as e:
        error_msg = str(e).lower()
        if 'connection' in error_msg or 'timeout' in error_msg:
            return jsonify({'error': 'Server connection failed. Try again in a moment.'}), 503
        return jsonify({'error': f'Download failed: {str(e)}'}), 500
    except Exception as e:
        print(f"Proxy error: {e}")
        return jsonify({'error': f'Unexpected error: {str(e)}'}), 500

@app.route('/api/stream', methods=['POST'])
def stream_video():
    temp_dir = None
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        # Create temp directory
        temp_dir = tempfile.mkdtemp()
        output_path = os.path.join(temp_dir, 'video.%(ext)s')
        
        ydl_opts = get_ydl_opts()
        ydl_opts['format'] = 'best[ext=mp4]/bestvideo[ext=mp4]+bestaudio[ext=m4a]/best'
        ydl_opts['quiet'] = True
        ydl_opts['no_warnings'] = True
        ydl_opts['outtmpl'] = output_path
        ydl_opts['socket_timeout'] = 30
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                title = info.get('title', 'video')
                ext = info.get('ext', 'mp4')
                
            # Find the downloaded file
            video_file = None
            for fname in os.listdir(temp_dir):
                if fname.startswith('video.'):
                    video_file = os.path.join(temp_dir, fname)
                    break
            
            if not video_file or not os.path.exists(video_file):
                raise Exception('Video file not created')
            
            # Read the file
            with open(video_file, 'rb') as f:
                video_data = f.read()
            
            if len(video_data) == 0:
                raise Exception('Downloaded video is empty')
            
            # Prepare response
            def generate():
                yield video_data
            
            response = Response(
                stream_with_context(generate()),
                content_type='video/mp4'
            )
            response.headers['Content-Disposition'] = f'attachment; filename="{title}.mp4"'
            response.headers['Content-Length'] = len(video_data)
            
            return response
            
        except Exception as ydl_error:
            raise ydl_error
            
    except Exception as e:
        error_msg = str(e)
        traceback.print_exc()
        
        clean_error = error_msg
        if '\x1b[' in clean_error:
            import re
            clean_error = re.sub(r'\x1b\[[0-9;]*m', '', clean_error)
        
        return jsonify({'error': f'Download failed: {clean_error}'}), 500
        
    finally:
        # Clean up temp directory
        if temp_dir and os.path.exists(temp_dir):
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
