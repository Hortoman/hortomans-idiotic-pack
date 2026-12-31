"""What was on the sheet while he spoke: a screen recording of a sheet, read by its corner code. No picture is looked at.
    uv run --with zxing-cpp --with pillow python tools/sheet/read.py recording.mp4 [--words words.srt] [--every 1]
--words: what was said, with times: an .srt, or a .json with {"words": [{"text": "...", "t0": milliseconds}]} (also inside "transcript").
One line for each thing he looked at: minute, place, words. The place opens again: sheet.py MOB --shot "PLACE" --yaw --pitch --dist (the three numbers after @).
Needs ffmpeg. The code must be on the page (button "Code for recordings", on from the start)."""
import argparse, io, json, re, subprocess
from pathlib import Path
import zxingcpp
from PIL import Image
def frames(video, every):
    """(second, picture): the frames the film stores whole when it has enough of them, all of them otherwise"""
    whole = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-skip_frame", "nokey", "-show_entries", "frame=pts_time", "-of", "csv=p=0", video], capture_output=True, text=True).stdout.split(); t = [float(x.strip(",")) for x in whole if x.strip(",")]
    quick = len(t) > 2 and max(b - a for a, b in zip(t, t[1:])) <= every * 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", *(["-skip_frame", "nokey"] if quick else []), "-i", video, "-vf", f"fps=1/{every}:round=up", "-f", "image2pipe", "-c:v", "pgm", "-"], stdout=subprocess.PIPE); n = 0
    while (head := p.stdout.readline()):
        size = p.stdout.readline(); p.stdout.readline(); w, h = map(int, size.split()); yield n * every, Image.frombytes("L", (w, h), p.stdout.read(w * h)); n += 1
def said(f):
    if not f: return []
    s = Path(f).read_text(encoding="utf-8")
    if f.endswith(".srt"): return [(int(h) * 3600 + int(m) * 60 + int(x) + int(ms) / 1000, " ".join(t.split())) for h, m, x, ms, t in re.findall(r"(\d+):(\d+):(\d+)[,.](\d+) *-->[^\n]*\n(.*?)(?:\n\s*\n|\Z)", s, re.S)]
    d = json.loads(s); return [(w["t0"] / 1000, w["text"]) for w in d.get("transcript", d)["words"]]
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("video"); a.add_argument("--words"); a.add_argument("--every", type=float, default=1); a = a.parse_args()
    seen, total = [], 0
    for t, im in frames(a.video, a.every):
        total += 1; code = next((r.text for r in zxingcpp.read_barcodes(im) if r.text.startswith("SHEET ")), None)
        if code: seen.append((t, *code.split(" ", 2)[1:]))
    if not seen: raise SystemExit(f"{total} pictures and no code in any: is it a recording of a sheet, with the code on?")
    words = said(a.words); rows = []
    def at(t): return min(seen, key=lambda s: abs(s[0] - t))
    for t, mob, place in seen if not words else [(t, *at(t)[1:]) for t, _ in words]:
        key = (mob, re.sub(r",[\d.]+(?=,|$)", "", place.split(" @ ")[0], count=1))
        if not rows or rows[-1][0] != key: rows.append([key, t, place, []])
        if words: rows[-1][3].append(words[len([0 for r in rows for _ in r[3]])][1])
    print(f"{seen[0][1]}: code read in {len(seen)} of {total} pictures")
    for _, t, place, w in rows: print(f"{int(t // 60)}:{int(t % 60):02d}  {place}" + (f"\n      {' '.join(w)}" if w else ""))
if __name__ == "__main__": main()
