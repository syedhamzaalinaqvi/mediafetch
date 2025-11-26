from flask import Flask, request, Response, stream_with_context
import requests

app = Flask(__name__)

@app.route('/api/proxy', methods=['GET'])
def proxy_download():
    url = request.args.get('url')
    filename = request.args.get('filename', 'video.mp4')
    
    if not url:
        return {'error': 'No URL provided'}, 400
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': '*/*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Referer': url
        }
        
        resp = requests.get(url, headers=headers, stream=True, timeout=30)
        resp.raise_for_status()
        
        content_type = resp.headers.get('Content-Type', 'video/mp4')
        
        def generate():
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    yield chunk
        
        response = Response(
            stream_with_context(generate()),
            content_type=content_type
        )
        response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
        response.headers['Access-Control-Allow-Origin'] = '*'
        
        content_length = resp.headers.get('Content-Length')
        if content_length:
            response.headers['Content-Length'] = content_length
        
        return response
        
    except requests.exceptions.Timeout:
        return {'error': 'Download timeout - video may be too large'}, 504
    except requests.exceptions.RequestException as e:
        return {'error': f'Failed to download: {str(e)}'}, 500
    except Exception as e:
        return {'error': str(e)}, 500

if __name__ == '__main__':
    app.run(debug=True)
