from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import yt_dlp, os, uuid

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return 'ClipKaro backend is running'

@app.route('/download', methods=['POST'])
def download():
    data = request.get_json()
    url = data.get('url')
    if not url:
        return jsonify({'error': 'No link'}), 400
    name = str(uuid.uuid4()) + '.mp4'
    opts = {'format': 'best[height<=720]', 'outtmpl': name, 'quiet': True}
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
        return send_file(name, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
