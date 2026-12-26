# img2mob

Pictures of a mob -> a Mob Forge `mobspec1` model, with measured quality. **Read `.synaptic/knowledge/building/model-from-picture.md` first** (procedure; it links the original with conventions, accuracy table and failure modes).

    python3 tools/img2mob/img2mob.py prep  front.png side.png --out /tmp/prep        # check the cut-outs
    python3 tools/img2mob/img2mob.py build --name X --front f.png --side s.png --top t.png --height 32 --boxes 30 --out /tmp/X
    python3 tools/img2mob/img2mob.py render model.mobspec.json out.png --labels       # 4 views of ANY mobspec (no browser)
    python3 tools/img2mob/img2mob.py selftest                                         # accuracy against known models
    python3 tools/img2mob/test_kit.py                                                 # conventions + end to end

v2 (one perspective picture, sketch of boxes + fit + projective texture): `python3 tools/img2mob/fitmob.py job.json OUTDIR` (writes the mobspec, `overlay_*.png`, `report.txt`; job format in the header of `fitmob.py`; modules `persp.py` camera and ray caster, `ptex.py` texturing, `fit.py` optimiser, `bench.py` synthetic benchmark). Limits: see section 4b of the doc above (depth is not recoverable from one picture; no rotated boxes).

Needs numpy, scipy, opencv (cv2) and Pillow. An example input set: `examples/alien_cat/`.
