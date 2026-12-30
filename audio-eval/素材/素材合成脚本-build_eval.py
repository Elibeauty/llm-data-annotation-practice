import os, json, shutil, random, subprocess, csv

LAB = "/workspace/audio-lab"
SRC = os.path.join(LAB, "audio2")
PACK = os.path.join(LAB, "eval-pack")
os.makedirs(PACK, exist_ok=True)

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("CMD FAIL:", " ".join(cmd)[:160], r.stderr[-300:])
    return r.returncode == 0

# 1) 音乐裁剪成 20 秒（从 15 秒处开始，避开前奏），统一转 wav
music = {
    "piano_sad": ("music_piano_sad.mp3", "古典/钢琴独奏", "悲伤"),
    "electro_happy": ("music_electro_happy.mp3", "电子", "欢快"),
    "strings_solemn": ("music_strings_solemn.mp3", "古典弦乐", "庄重"),
    "folk_warm": ("music_folk_warm.mp3", "民谣", "温暖"),
    "rock_intense": ("music_rock_intense.mp3", "摇滚", "激烈"),
}
for key, (fn, style, mood) in music.items():
    out = os.path.join(SRC, f"m_{key}.wav")
    run(["ffmpeg", "-y", "-ss", "15", "-t", "20", "-i", os.path.join(SRC, fn), out])

# 2) 劣化版
deg_speech = os.path.join(SRC, "deg_sp02_noise.wav")
run(["ffmpeg", "-y", "-i", os.path.join(SRC, "sp02.wav"),
     "-f", "lavfi", "-i", "anoisesrc=d=20:c=white:a=0.09",
     "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=first:normalize=0",
     deg_speech])
deg_music = os.path.join(SRC, "deg_folk_bandlimit.wav")
run(["ffmpeg", "-y", "-ss", "15", "-t", "20", "-i", os.path.join(SRC, "music_folk_warm.mp3"),
     "-af", "aresample=8000,highpass=f=300,lowpass=f=3400", "-ac", "1", deg_music])

speech_meta = {m["file"]: m for m in json.load(open(os.path.join(SRC, "speech_meta.json")))}
env = {
    "siren": ("env_1-31482-A-42.wav", "警笛"),
    "thunderstorm": ("env_1-101296-A-19.wav", "雷雨"),
    "clapping": ("env_1-104089-A-22.wav", "鼓掌"),
}

items = []
for f in ["sp01.wav", "sp02.wav", "sp03.wav"]:
    m = speech_meta[f]
    items.append(dict(src=f, 类型="语音", 风格="不适用", 情绪="不适用",
                      来源="NISQA-LiveTalk " + m["clip"], 关系="原始",
                      备注="真实通话；真人 MOS %.2f；条件：%s" % (m["human_mos"], m["condition"])))
for key, (fn, style, mood) in music.items():
    items.append(dict(src=f"m_{key}.wav", 类型="音乐", 风格=style, 情绪=mood,
                      来源="AI 生成音乐（" + fn + "）", 关系="原始", 备注="生成提示词指定风格与情绪"))
for key, (fn, label) in env.items():
    items.append(dict(src=fn, 类型="环境声", 风格="不适用", 情绪="不适用",
                      来源="ESC-50 " + fn, 关系="原始", 备注="事件：" + label))
# 重复项
items.append(dict(src="sp03.wav", 类型="语音", 风格="不适用", 情绪="不适用",
                  来源=speech_meta["sp03.wav"]["clip"], 关系="重复（与另一条语音完全相同）", 备注="用于一致性检查"))
items.append(dict(src="m_piano_sad.wav", 类型="音乐", 风格="古典/钢琴独奏", 情绪="悲伤",
                  来源="AI 生成音乐（music_piano_sad.mp3）", 关系="重复（与另一条音乐完全相同）", 备注="用于一致性检查"))
# 劣化项
items.append(dict(src="deg_sp02_noise.wav", 类型="语音", 风格="不适用", 情绪="不适用",
                  来源=speech_meta["sp02.wav"]["clip"], 关系="劣化（另一条语音加白噪声）", 备注="加了约 9% 幅度的白噪声"))
items.append(dict(src="deg_folk_bandlimit.wav", 类型="音乐", 风格="民谣", 情绪="温暖",
                  来源="AI 生成音乐（music_folk_warm.mp3）", 关系="劣化（另一条音乐限带）", 备注="降采样到 8 kHz 并限带 300–3400 Hz，单声道"))

random.seed(20261230)
random.shuffle(items)

key_rows = []
for i, it in enumerate(items, 1):
    mid = "m%02d" % i
    out = os.path.join(PACK, mid + ".wav")
    shutil.copy(os.path.join(SRC, it["src"]), out)
    key_rows.append(dict(id=mid, 类型=it["类型"], 风格=it["风格"], 情绪设定=it["情绪"],
                         来源=it["来源"], 关系=it["关系"], 备注=it["备注"], 原文件=it["src"]))

with open(os.path.join(LAB, "eval_answer_key.csv"), "w", newline="", encoding="utf-8-sig") as f:
    wr = csv.DictWriter(f, fieldnames=list(key_rows[0].keys()))
    wr.writeheader()
    wr.writerows(key_rows)

# 评分表
cols = ["id", "类型", "音质", "清晰度", "自然度", "音色", "情绪类别", "情绪强度",
        "风格类别", "风格匹配", "节奏", "整体偏好", "一句话依据"]
with open(os.path.join(PACK, "评分表.csv"), "w", newline="", encoding="utf-8-sig") as f:
    wr = csv.writer(f)
    wr.writerow(cols)
    for r in key_rows:
        wr.writerow([r["id"]] + [""] * (len(cols) - 1))

print("素材数:", len(key_rows))
for r in key_rows:
    print(" ", r["id"], r["类型"], r["风格"], r["关系"])
