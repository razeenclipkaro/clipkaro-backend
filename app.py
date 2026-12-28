from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import yt_dlp, os, uuid, subprocess, zipfile
import imageio_ffmpeg

app = Flask(__name__)
CORS(app)
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

@app.route('/')
def home():
    return 'ClipKaro AI backend is running'

def make_clips(video, folder):
    os.makedirs(folder, exist_ok=True)
    clips = []
    for i, start in enumerate([0, 30, 60]):
        out = os.path.join(folder, f'clip{i+1}.mp4')
        cmd = [FFMPEG, '-y', '-ss', str(start), '-i', video,
               '-t', '30', '-vf', 'crop=ih*9/16:ih,scale=720:1280',
               '-c:a', 'aac', out]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(out) and os.path.getsize(out) > 10000:
            clips.append(out)
    return clips

@app.route('/clip', methods=['POST'])
def clip():
    job = str(uuid.uuid4())
    video = job + '.mp4'
    try:
        if 'video' in request.files:
            request.files['video'].save(video)
        else:
            url = (request.get_json() or {}).get('url')
            if not url:
                return jsonify({'error': 'Video upload karo ya link paste karo'}), 400
            opts = {'format': 'best[height<=720][ext=mp4]/best[height<=720]',
                    'outtmpl': video, 'quiet': True}
                        opts['extractor_args'] = {'youtube': {'player_client': ['android', 'ios', 'tv']}}
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
        clips = make_clips(video, job)
        if not clips:
            return jsonify({'error': 'Clip nahi ban paya, dusri video try karo'}), 500
        zipname = job + '.zip'
        with zipfile.ZipFile(zipname, 'w') as z:
            for c in clips:
                z.write(c, os.path.basename(c))
        return send_file(zipname, as_attachment=True)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
