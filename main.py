"""
YouTube AI Agent - MOBILE VERSION (sirf ek file)
Roz nayi AI khabar + Urdu awaz wali Short.
GitHub Actions par roz khud chalegi, PC ki zaroorat nahi.
"""
import os, json, datetime, argparse, asyncio, textwrap
import urllib.request
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

FEEDS = [
    ("TechCrunch AI", "https://techcrunch.com/category/artificial-intelligence/feed/"),
    ("VentureBeat AI", "https://venturebeat.com/category/ai/feed/"),
    ("MIT Technology Review AI", "https://www.technologyreview.com/topic/artificial-intelligence/feed"),
    ("OpenAI News", "https://openai.com/news/rss.xml"),
    ("Google AI Blog", "https://blog.google/technology/ai/rss/"),
    ("Hugging Face Blog", "https://huggingface.co/blog/feed.xml"),
]
VOICES = {"male": "ur-PK-AsadNeural", "female": "ur-PK-UzmaNeural"}
HISTORY = "used_news.json"

# ---------- khabar ----------
def load_used():
    try:
        return json.load(open(HISTORY, encoding="utf-8"))
    except Exception:
        return []

def mark_used(item):
    used = load_used()
    used.append({"title": item["topic"], "link": item.get("link", ""),
                 "date": datetime.date.today().isoformat()})
    json.dump(used, open(HISTORY, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

def parse_feed(data):
    root = ET.fromstring(data)
    items = []
    for node in root.iter():
        if node.tag.rsplit("}", 1)[-1].lower() not in ("item", "entry"):
            continue
        title, link = "", ""
        for child in node:
            name = child.tag.rsplit("}", 1)[-1].lower()
            if name == "title" and child.text:
                title = " ".join(child.text.split())
            elif name == "link":
                link = (child.text or child.get("href") or "").strip()
        if title:
            items.append({"topic": title, "link": link})
    return items

def pick_daily_topic():
    used = load_used()
    used_links = {u.get("link") for u in used if u.get("link")}
    used_titles = {u.get("title", "").lower() for u in used}
    start = datetime.date.today().timetuple().tm_yday % len(FEEDS)
    print("Nayi AI khabar dhoond raha hoon...")
    for source, url in FEEDS[start:] + FEEDS[:start]:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as r:
                items = parse_feed(r.read())
            print(f"  {source}: {len(items)} khabrein mili")
            for it in items[:10]:
                if it["link"] not in used_links and it["topic"].lower() not in used_titles:
                    it["source"] = source
                    print(f"Aaj ki khabar ({source}): {it['topic']}")
                    return it
        except Exception as e:
            print(f"  {source}: nahi mili ({type(e).__name__})")
    print("Online khabar nahi mili, tayyar topic le raha hoon.")
    return {"topic": "Kisi ne GitHub par Auto YouTube AI Agent free source daal diya",
            "link": "", "source": ""}

# ---------- script ----------
def make_script(topic, source=""):
    if source:
        s4 = "Poori tafseel description mein diye gaye source link par parh sakte ho."
        u4 = "پوری تفصیل ڈسکرپشن میں دیے گئے سورس لنک پر پڑھ سکتے ہو۔"
    else:
        s4 = "Is topic par tumhari kia raye hai, comment mein batao."
        u4 = "اس موضوع پر تمہاری کیا رائے ہے، کمنٹ میں بتاؤ۔"
    return {
        "title": f"AI Khabar: {topic}"[:90],
        "scenes": [
            "Ruko! AI ki duniya se aaj ki bari khabar aa gayi hai.",
            f"Aaj ki khabar hai: {topic}.",
            "Is khabar ko samajhna zaroori hai, kyun ke AI ab roz hamari zindagi badal raha hai.",
            s4,
            "Lekin har nayi AI khabar par foran yaqeen na karo, pehle source check karo.",
            "Roz nayi AI khabar ke liye follow karo, kal phir ek nayi update laoonga.",
        ],
        "scenes_urdu": [
            "رکو! اے آئی کی دنیا سے آج کی بڑی خبر آ گئی ہے۔",
            f"آج کی خبر ہے: {topic}۔",
            "اس خبر کو سمجھنا ضروری ہے، کیونکہ اے آئی اب روز ہماری زندگی بدل رہا ہے۔",
            u4,
            "لیکن ہر نئی اے آئی خبر پر فوراً یقین نہ کرو، پہلے سورس چیک کرو۔",
            "روز نئی اے آئی خبر کے لیے فالو کرو، کل پھر ایک نئی اپڈیٹ لاؤں گا۔",
        ],
        "description": f"{topic}\n\nIs video mein aaj ki AI khabar asan alfaaz mein samjhai hai.\nRoz AI ki nayi khabar ke liye subscribe karo.",
        "hashtags": ["#AI", "#ArtificialIntelligence", "#AINews", "#AIAgent", "#Shorts"],
    }

# ---------- Urdu awaz ----------
async def _tts(text, voice, path):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate="+5%").save(path)

def make_voice(texts, out_dir, voice_name):
    if voice_name == "none":
        return []
    try:
        import edge_tts  # noqa
    except ImportError:
        print("edge-tts nahi mila: pip install edge-tts")
        return []
    voice = VOICES.get(voice_name, VOICES["male"])
    print(f"Urdu awaz ban rahi hai ({voice})...")
    paths = []
    try:
        for i, text in enumerate(texts, 1):
            path = os.path.join(out_dir, f"voice_{i:02d}.mp3")
            asyncio.run(_tts(text, voice, path))
            if os.path.getsize(path) == 0:
                raise RuntimeError("awaz khali bani")
            paths.append(path)
    except Exception as e:
        print("Awaz nahi ban saki (internet check karo):", e)
        return []
    print(f"Awaz tayyar hai: {len(paths)} scenes")
    return paths

# ---------- video ----------
def font(size):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf",
              "C:/Windows/Fonts/arialbd.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()

def draw_text(img, text, size=54):
    d = ImageDraw.Draw(img)
    lines = textwrap.wrap(text, width=22)
    y = img.height // 2 - (len(lines) * 70) // 2
    for line in lines:
        w = d.textlength(line, font=font(size))
        d.text(((img.width - w) / 2, y), line, font=font(size), fill="white",
               stroke_width=2, stroke_fill="black")
        y += 70
    return img

def make_thumbnail(title, path):
    img = Image.new("RGB", (1280, 720), (15, 23, 42))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 620, 1280, 720], fill=(220, 38, 38))
    d.text((40, 640), "AI KHABAR", font=font(44), fill="white")
    draw_text(img, title, 58).save(path)

def make_video(scenes, out_dir, audio_files):
    frames = []
    for i, scene in enumerate(scenes, 1):
        img = Image.new("RGB", (1080, 1920), (17, 24, 39))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 1080, 140], fill=(220, 38, 38))
        d.text((40, 45), f"AI NEWS  {i}/{len(scenes)}", font=font(48), fill="white")
        draw_text(img, scene, 56)
        path = os.path.join(out_dir, f"scene_{i:02d}.png")
        img.save(path)
        frames.append(path)
    try:
        from moviepy import ImageClip, AudioFileClip, concatenate_videoclips
    except ImportError:
        from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
    clips = []
    for i, frame in enumerate(frames):
        clip = ImageClip(frame)
        if i < len(audio_files):
            audio = AudioFileClip(audio_files[i])
            dur = audio.duration + 0.3
            clip = clip.with_duration(dur) if hasattr(clip, "with_duration") else clip.set_duration(dur)
            clip = clip.with_audio(audio) if hasattr(clip, "with_audio") else clip.set_audio(audio)
        else:
            clip = clip.with_duration(5) if hasattr(clip, "with_duration") else clip.set_duration(5)
        clips.append(clip)
    video_path = os.path.join(out_dir, "video.mp4")
    final = concatenate_videoclips(clips, method="compose")
    kwargs = {"fps": 24, "codec": "libx264", "logger": None}
    if audio_files:
        kwargs["audio_codec"] = "aac"
    final.write_videofile(video_path, **kwargs)
    final.close()
    print("MP4 video ban gayi:", video_path, "(awaz ke sath)" if audio_files else "(bina awaz)")
    return video_path

# ---------- main ----------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("topic", nargs="*")
    parser.add_argument("--daily", action="store_true")
    parser.add_argument("--voice", choices=["male", "female", "none"], default="male")
    args = parser.parse_args()

    item = None
    if args.daily:
        print("\n[1/4] Roz wali AI khabar...")
        item = pick_daily_topic()
        topic, source, link = item["topic"], item.get("source", ""), item.get("link", "")
    elif args.topic:
        topic, source, link = " ".join(args.topic), "", ""
        print(f"\n[1/4] Tumhara topic: {topic}")
    else:
        topic = "Kisi ne GitHub par Auto YouTube AI Agent free source daal diya"
        source, link = "", ""
        print(f"\n[1/4] Topic: {topic}")

    data = make_script(topic, source)
    print("[2/4] Script tayyar hai:", data["title"])

    out = os.path.join("output", "video_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
    os.makedirs(out, exist_ok=True)
    description = data["description"]
    if link:
        description += f"\n\nSource: {source}\n{link}"
    description += "\n\n" + " ".join(data["hashtags"])
    json.dump(data, open(os.path.join(out, "script.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    open(os.path.join(out, "description.txt"), "w", encoding="utf-8").write(
        data["title"] + "\n\n" + description)
    make_thumbnail(data["title"], os.path.join(out, "thumbnail.png"))
    print("[3/4] Thumbnail ban gaya")

    audio = make_voice(data["scenes_urdu"], out, args.voice)
    make_video(data["scenes"], out, audio)
    print("[4/4] Ho gaya! Files yahan hain:", out)
    if item:
        mark_used(item)

if __name__ == "__main__":
    main()
