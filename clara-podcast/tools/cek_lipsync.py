"""Deteksi bagian lip-sync jelek: mulut tertutup padahal ada suara (atau sebaliknya).
Pakai: python3 cek_lipsync.py video.mp4 face_landmarker.task [ambang_detik=0.5]
Output: daftar rentang waktu (detik) yang perlu ditutup B-roll / kartu teks."""
import sys, subprocess, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

vid, model = sys.argv[1], sys.argv[2]
min_len = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5

# 1) Bukaan mulut per frame (jarak bibir atas-bawah / lebar mulut)
opts = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=model),
                                    running_mode=vision.RunningMode.VIDEO, num_faces=1)
lm = vision.FaceLandmarker.create_from_options(opts)
cap = cv2.VideoCapture(vid); fps = cap.get(cv2.CAP_PROP_FPS); t = []; op = []
i = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
    r = lm.detect_for_video(img, int(i * 1000 / fps))
    if r.face_landmarks:
        p = r.face_landmarks[0]
        gap = abs(p[14].y - p[13].y); width = abs(p[291].x - p[61].x) + 1e-6
        op.append(gap / width)
    else:
        op.append(np.nan)
    t.append(i / fps); i += 1
t = np.array(t); op = np.array(op)

# 2) Energi suara per frame
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", vid, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                     capture_output=True).stdout
a = np.frombuffer(raw, np.int16).astype(np.float32)
hop = int(16000 / fps)
rms = np.array([np.sqrt(np.mean(a[k*hop:(k+1)*hop]**2)) if (k+1)*hop <= len(a) else 0 for k in range(len(t))])
speech = rms > np.percentile(rms, 30) * 1.5

# 3) Bagian buruk: ada suara tapi mulut hampir tertutup (dihaluskan 0.2 dtk)
k = max(1, int(fps * 0.2)); sm = np.convolve(np.nan_to_num(op), np.ones(k) / k, "same")
sp = np.convolve(speech.astype(float), np.ones(k) / k, "same") > 0.6
bad = sp & (sm < 0.06)
segs = []; start = None
for j, b in enumerate(bad):
    if b and start is None: start = t[j]
    if (not b or j == len(bad) - 1) and start is not None:
        end = t[j]
        if end - start >= min_len: segs.append((round(start, 2), round(end, 2)))
        start = None
print("rata2 bukaan mulut saat bicara:", round(float(np.nanmean(op[speech])), 3))
for s, e in segs: print(f"BURUK {s:5.2f} - {e:5.2f}  ({e-s:.1f} dtk)")
