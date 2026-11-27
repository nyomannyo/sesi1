"""Buat subtitle ASS per kata (gaya Clara) dari words.json ElevenLabs.
Pakai: python3 buat_subtitle.py words.json out.ass [faktor_tempo] [lebar] [tinggi]"""
import json, re, sys

src, out = sys.argv[1], sys.argv[2]
tempo = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
W = int(sys.argv[4]) if len(sys.argv) > 4 else 1080
H = int(sys.argv[5]) if len(sys.argv) > 5 else 1920
KATA_KUNCI = {"sibuk", "prioritas", "pilihan", "cadangan", "bestie"}

words = json.load(open(src))
words = words.get("words", words) if isinstance(words, dict) else words
clean = []
for w in words:
    t = w["text"].strip()
    if not t or t.startswith("[") or t.endswith("]") or set(t) <= set(".…"):
        continue  # buang tag arahan suara dan jeda
    t = t.replace('"', "").strip()
    t = re.sub(r"[.,]+$", "", t)
    clean.append({"t": t, "s": w["start"] / tempo, "e": w["end"] / tempo})

def ts(x):
    h, r = divmod(max(x, 0), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"

fs = round(H * 0.058)
head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Kata,Inter Black,{fs},&H00FFFFFF,&H00FFFFFF,&H00141814,&H80000000,-1,0,0,0,100,100,0,0,1,{round(fs*0.09)},{round(fs*0.05)},5,40,40,0,1
Style: Kunci,Playfair Display,{round(fs*1.2)},&H009BD3A8,&H009BD3A8,&H00141814,&H80000000,-1,-1,0,0,100,100,0,0,1,{round(fs*0.09)},{round(fs*0.05)},5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
y = round(H * 0.66)
lines = []
for i, w in enumerate(clean):
    nxt = clean[i + 1]["s"] if i + 1 < len(clean) else w["e"] + 0.6
    end = min(nxt, w["e"] + 0.6)
    style = "Kunci" if re.sub(r"\W", "", w["t"].lower()) in KATA_KUNCI else "Kata"
    pop = r"{\pos(%d,%d)\fscx75\fscy75\t(0,90,\fscx105\fscy105)\t(90,160,\fscx100\fscy100)}" % (W // 2, y)
    lines.append(f"Dialogue: 0,{ts(w['s'])},{ts(end)},{style},,0,0,0,,{pop}{w['t']}")
open(out, "w").write(head + "\n".join(lines) + "\n")
print(f"{len(clean)} kata -> {out}")
