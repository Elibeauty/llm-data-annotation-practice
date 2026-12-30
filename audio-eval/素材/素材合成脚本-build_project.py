import os, json, csv, shutil, random, subprocess, re
import pandas as pd

LAB = "/workspace/audio-lab"
SRC = os.path.join(LAB, "audio2")
PROJ = os.path.join(LAB, "project")
A_DIR = os.path.join(PROJ, "audio-A")
B_DIR = os.path.join(PROJ, "audio-B")
for d in (A_DIR, B_DIR):
    os.makedirs(d, exist_ok=True)

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("CMD FAIL:", " ".join(cmd)[:180], "|", r.stderr[-200:])
    return r.returncode == 0

# ---------- 1. 下载新音乐 ----------
music_new = {
    "jazz_lively": ("479419672474669", "music_jazz_lively.mp3"),
    "ambient_calm": ("479419722101958", "music_ambient_calm.mp3"),
    "pop_bright": ("479419574998053", "music_pop_bright.mp3"),
}
for key, (nid, fn) in music_new.items():
    dst = os.path.join(SRC, fn)
    if os.path.exists(dst) and os.path.getsize(dst) > 10000:
        continue
    r = subprocess.run(["mcode-tools", "get_asset_url", nid], capture_output=True, text=True)
    try:
        url = json.loads(r.stdout).get("download_url")
    except Exception:
        url = None
    if url:
        run(["curl", "-sS", "-L", "--max-time", "120", "-o", dst, url])
        print("music", fn, os.path.getsize(dst) if os.path.exists(dst) else "FAIL")

# ---------- 2. 下载环境声 ----------
env_new = {
    "keyboard": "1-137-A-32.wav",
    "water_drops": "1-12653-A-15.wav",
    "birds": "1-100038-A-14.wav",
    "dog": "1-100032-A-0.wav",
    "rain": "1-17367-A-10.wav",
}
env_files = {}
for key, fn in env_new.items():
    dst = os.path.join(SRC, "env_%s.wav" % key)
    if not (os.path.exists(dst) and os.path.getsize(dst) > 10000):
        run(["curl", "-sS", "-L", "--max-time", "60", "-o", dst,
             "https://cdn.jsdelivr.net/gh/karolpiczak/ESC-50@master/audio/" + fn])
    env_files[key] = dst
# 复用之前下载的
for key, old in (("siren", "env_1-31482-A-42.wav"), ("thunder", "env_1-101296-A-19.wav"), ("clapping", "env_1-104089-A-22.wav")):
    p = os.path.join(SRC, old)
    if os.path.exists(p):
        env_files[key] = p
print("env:", {k: os.path.basename(v) for k, v in env_files.items()})

# ---------- 3. 提取更多语音 ----------
meta = {m["file"]: m for m in json.load(open(os.path.join(SRC, "speech_meta.json")))}
df = pd.read_parquet(os.path.join(LAB, "raw2/test-1.parquet"))
df = df[~df["is_anchor"]].sort_values("human_mos").reset_index(drop=True)
for i, q in ((4, 0.30), (5, 0.70)):
    name = "sp%02d.wav" % i
    p = os.path.join(SRC, name)
    if os.path.exists(p):
        continue
    r = df.iloc[int(len(df) * q)]
    open(p, "wb").write(r["audio"]["bytes"])
    meta[name] = dict(file=name, clip=r["clip"], human_mos=round(float(r["human_mos"]), 3), condition=r["condition"])
    print("speech", name, r["clip"], round(float(r["human_mos"]), 2))
json.dump(list(meta.values()), open(os.path.join(SRC, "speech_meta.json"), "w"), ensure_ascii=False, indent=1)

# ---------- 4. 音乐裁剪 20 秒 ----------
music = {
    "piano_sad": ("music_piano_sad.mp3", "古典/钢琴独奏", "悲伤"),
    "electro_happy": ("music_electro_happy.mp3", "电子", "欢快"),
    "strings_solemn": ("music_strings_solemn.mp3", "古典弦乐", "庄重"),
    "folk_warm": ("music_folk_warm.mp3", "民谣", "温暖"),
    "rock_intense": ("music_rock_intense.mp3", "摇滚", "激烈"),
    "jazz_lively": ("music_jazz_lively.mp3", "爵士", "欢快"),
    "ambient_calm": ("music_ambient_calm.mp3", "氛围/环境音乐", "平静"),
    "pop_bright": ("music_pop_bright.mp3", "流行", "欢快"),
}
music_wav = {}
for key, (fn, style, mood) in music.items():
    out = os.path.join(SRC, "m_%s.wav" % key)
    if not os.path.exists(out):
        run(["ffmpeg", "-y", "-ss", "15", "-t", "20", "-i", os.path.join(SRC, fn), out])
    music_wav[key] = out

# ---------- 5. 任务 A：主观评测素材 ----------
deg_speech = os.path.join(SRC, "deg_sp04_noise.wav")
sp04 = os.path.join(SRC, "sp04.wav")
if not os.path.exists(deg_speech):
    run(["ffmpeg", "-y", "-i", sp04, "-f", "lavfi", "-i", "anoisesrc=d=20:c=white:a=0.09",
         "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=first:normalize=0", deg_speech])
deg_music = os.path.join(SRC, "deg_folk_bandlimit.wav")
if not os.path.exists(deg_music):
    run(["ffmpeg", "-y", "-ss", "15", "-t", "20", "-i", os.path.join(SRC, "music_folk_warm.mp3"),
         "-af", "aresample=8000,highpass=f=300,lowpass=f=3400", "-ac", "1", deg_music])

items = []
for f in ["sp01.wav", "sp02.wav", "sp03.wav", "sp04.wav"]:
    m = meta[f]
    items.append(dict(src=os.path.join(SRC, f), 类型="语音", 风格="不适用", 情绪="不适用",
                      来源="NISQA-LiveTalk " + m["clip"], 关系="原始",
                      备注="真人 MOS %.2f；条件：%s" % (m["human_mos"], m["condition"])))
for key, (fn, style, mood) in music.items():
    items.append(dict(src=music_wav[key], 类型="音乐", 风格=style, 情绪=mood,
                      来源="AI 生成（%s）" % fn, 关系="原始", 备注="生成时指定风格与情绪"))
for key, label in (("siren", "警笛"), ("thunder", "雷雨"), ("clapping", "鼓掌"), ("keyboard", "键盘打字")):
    if key in env_files:
        items.append(dict(src=env_files[key], 类型="环境声", 风格="不适用", 情绪="不适用",
                          来源="ESC-50 " + os.path.basename(env_files[key]), 关系="原始", 备注="事件：" + label))
items.append(dict(src=os.path.join(SRC, "sp03.wav"), 类型="语音", 风格="不适用", 情绪="不适用",
                  来源=meta["sp03.wav"]["clip"], 关系="重复", 备注="与另一条语音完全相同"))
items.append(dict(src=music_wav["piano_sad"], 类型="音乐", 风格="古典/钢琴独奏", 情绪="悲伤",
                  来源="AI 生成（music_piano_sad.mp3）", 关系="重复", 备注="与另一条音乐完全相同"))
items.append(dict(src=deg_speech, 类型="语音", 风格="不适用", 情绪="不适用",
                  来源=meta["sp04.wav"]["clip"], 关系="劣化", 备注="加白噪声"))
items.append(dict(src=deg_music, 类型="音乐", 风格="民谣", 情绪="温暖",
                  来源="AI 生成（music_folk_warm.mp3）", 关系="劣化", 备注="8 kHz 限带 300–3400 Hz 单声道"))

random.seed(20261231)
random.shuffle(items)
keyA = []
for i, it in enumerate(items, 1):
    aid = "a%02d" % i
    shutil.copy(it["src"], os.path.join(A_DIR, aid + ".wav"))
    keyA.append(dict(id=aid, 类型=it["类型"], 风格=it["风格"], 情绪设定=it["情绪"],
                     来源=it["来源"], 关系=it["关系"], 备注=it["备注"], 原文件=os.path.basename(it["src"])))
with open(os.path.join(LAB, "answer_key_A.csv"), "w", newline="", encoding="utf-8-sig") as f:
    wr = csv.DictWriter(f, fieldnames=list(keyA[0].keys())); wr.writeheader(); wr.writerows(keyA)
print("任务A 素材数:", len(keyA))

# ---------- 6. 任务 B：合成场景 ----------
TYPE = {"speech": "Speech", "music": "Music", "noise": "Noise", "animal": "Animal", "other": "Other"}
def build_scene(out, duration, comps):
    inputs = ["-f", "lavfi", "-t", str(duration), "-i", "anullsrc=r=44100:cl=mono"]
    filt, labels = [], []
    for i, (f, st, du, vol) in enumerate(comps, start=1):
        inputs += ["-i", f]
        filt.append("[%d:a]aresample=44100,aformat=channel_layouts=mono,atrim=0:%s,asetpts=PTS-STARTPTS,volume=%s,adelay=%d[c%d]"
                    % (i, du, vol, int(st * 1000), i))
        labels.append("[c%d]" % i)
    filt.append("[0:a]%samix=inputs=%d:normalize=0:duration=first[out]" % ("".join(labels), len(comps) + 1))
    return run(["ffmpeg", "-y"] + inputs + ["-filter_complex", ";".join(filt), "-map", "[out]",
                                            "-t", str(duration), "-ar", "44100", "-ac", "1", out])

sp = {k: os.path.join(SRC, "%s.wav" % k) for k in ("sp01", "sp02", "sp03", "sp04")}
scenes = [
    (12.0, [("speech", sp["sp01"], 1.0, 10.0, 1.0, "Speech"), ("noise", env_files["keyboard"], 0.0, 12.0, 0.30, "Noise")]),
    (12.0, [("speech", sp["sp02"], 0.5, 8.0, 1.0, "Speech"), ("music", music_wav["jazz_lively"], 2.0, 8.0, 0.35, "Music")]),
    (12.0, [("music", music_wav["strings_solemn"], 0.0, 10.0, 0.80, "Music"), ("animal", env_files["birds"], 3.0, 6.0, 0.40, "Animal")]),
    (12.0, [("speech", sp["sp03"], 2.0, 9.0, 1.0, "Speech"), ("noise", env_files["rain"], 0.0, 12.0, 0.30, "Noise")]),
    (12.0, [("music", music_wav["electro_happy"], 0.0, 10.0, 0.70, "Music"), ("animal", env_files["dog"], 5.0, 4.0, 0.50, "Animal")]),
    (12.0, [("speech", sp["sp04"], 0.0, 8.0, 1.0, "Speech"), ("noise", env_files["water_drops"], 6.0, 5.0, 0.40, "Noise")]),
    (12.0, [("noise", env_files["keyboard"], 0.0, 6.0, 0.60, "Noise"), ("speech", sp["sp02"], 5.0, 7.0, 1.0, "Speech")]),
    (12.0, [("music", music_wav["ambient_calm"], 0.0, 12.0, 0.70, "Music"), ("other", env_files["clapping"], 8.0, 4.0, 0.50, "Other")]),
]
keyB = []
for i, (dur, comps) in enumerate(scenes, 1):
    bid = "b%02d" % i
    out = os.path.join(B_DIR, bid + ".wav")
    real = []
    for kind, f, st, du, vol, ev in comps:
        if not os.path.exists(f):
            continue
        real.append((f, st, du, vol))
    ok = build_scene(out, dur, real)
    evs = [dict(类型=ev, 起=round(st, 2), 止=round(min(st + du, dur), 2), 音量=vol, 来源=os.path.basename(f))
           for kind, f, st, du, vol, ev in comps if os.path.exists(f)]
    keyB.append(dict(id=bid, 时长=dur, 事件数=len(evs), 事件=json.dumps(evs, ensure_ascii=False), 生成成功=ok))
    print("场景", bid, "事件数", len(evs), "ok" if ok else "FAIL")
with open(os.path.join(LAB, "answer_key_B.csv"), "w", newline="", encoding="utf-8-sig") as f:
    wr = csv.DictWriter(f, fieldnames=list(keyB[0].keys())); wr.writeheader(); wr.writerows(keyB)
print("任务B 场景数:", len(keyB))

# ---------- 7. 备用表格（不用软件也能做） ----------
colsA = ["id", "类型", "音质", "清晰度", "自然度", "音色", "情绪类别", "情绪强度", "风格类别", "风格匹配", "节奏", "整体偏好", "一句话依据"]
with open(os.path.join(PROJ, "任务A-评分表.csv"), "w", newline="", encoding="utf-8-sig") as f:
    wr = csv.writer(f); wr.writerow(colsA)
    for r in keyA:
        wr.writerow([r["id"]] + [""] * (len(colsA) - 1))
colsB = ["id", "事件序号", "类别", "起(秒)", "止(秒)", "强度", "依据"]
with open(os.path.join(PROJ, "任务B-事件表.csv"), "w", newline="", encoding="utf-8-sig") as f:
    wr = csv.writer(f); wr.writerow(colsB)
    for r in keyB:
        for k in range(1, 5):
            wr.writerow([r["id"], k, "", "", "", "", ""])
print("备用表格已生成")
