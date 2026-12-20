#!/usr/bin/env python3
"""render mobspecs in the REAL Mob Forge (the live index.html from the repo) with headless Chromium.
usage: preview.py out_prefix spec.json [dragpx ...]   -> out_prefix_<dragpx>.png (canvas only); dragpx = horizontal orbit drag (0 = default view)"""
import sys
from playwright.sync_api import sync_playwright
out, spec, drags = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]] or [0]
MF = "file:///home/claude/mob-forge-1.x/index.html"
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    for d in drags:
        pg = b.new_page(viewport={"width": 1400, "height": 900}); logs = []
        pg.on("pageerror", lambda e: logs.append("ERR " + str(e)))
        pg.goto(MF); pg.wait_for_timeout(1200)
        pg.set_input_files("#mFile", spec); pg.wait_for_timeout(1200)
        box = pg.locator("#view").bounding_box(); cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        pg.mouse.click(box["x"] + 20, box["y"] + 20); pg.wait_for_timeout(200)       # tap empty space: deselect
        if d:
            pg.mouse.move(box["x"] + 60, box["y"] + 60); pg.mouse.down(); pg.mouse.move(box["x"] + 60 + d, box["y"] + 60, steps=12); pg.mouse.up(); pg.wait_for_timeout(300)
        for _ in range(int(__import__("os").environ.get("ZOOM", "3"))): pg.mouse.move(cx, cy); pg.mouse.wheel(0, -300); pg.wait_for_timeout(100)
        pg.wait_for_timeout(400)
        pg.locator("#view").screenshot(path=f"{out}_{d}.png"); print(f"{out}_{d}.png", logs[:2])
    b.close()
