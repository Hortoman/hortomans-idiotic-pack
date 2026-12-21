# img2mob

Pictures of a mob -> a Mob Forge `mobspec1` model, with measured quality. **Read `QoL_BP/docs/REVERSE_ENGINEERING.md` first** (procedure, conventions, accuracy table, failure modes).

    python3 tools/img2mob/img2mob.py prep  front.png side.png --out /tmp/prep        # check the cut-outs
    python3 tools/img2mob/img2mob.py build --name X --front f.png --side s.png --top t.png --height 32 --boxes 30 --out /tmp/X
    python3 tools/img2mob/img2mob.py render model.mobspec.json out.png --labels       # 4 views of ANY mobspec (no browser)
    python3 tools/img2mob/img2mob.py selftest                                         # accuracy against known models
    python3 tools/img2mob/test_kit.py                                                 # conventions + end to end

Needs numpy, scipy, opencv (cv2) and Pillow. An example input set: `examples/alien_cat/`.
