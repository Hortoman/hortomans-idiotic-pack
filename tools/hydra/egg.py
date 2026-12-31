#!/usr/bin/env python3
"""The spawn egg of the pale hydra, 16 x 16: a pale shell sewn shut down the middle, with rust, a stake in its crown and one blind eye."""
import os
from PIL import Image
P = {"o": (58, 38, 38), "p": (214, 196, 184), "l": (238, 226, 214), "d": (170, 142, 134), "r": (150, 30, 30), "k": (92, 18, 22), "s": (44, 34, 34), "u": (132, 74, 44), "e": (250, 250, 246), "x": (0, 0, 0, 0)}
A = """
xxxxxxuuxxxxxxxx
xxxxxxsuxxxxxxxx
xxxxxoursoxxxxxx
xxxxolprkpoxxxxx
xxxolpsrspdoxxxx
xxxolppkrpdoxxxx
xxollpsrspddoxxx
xxolpeprkppdoxxx
xollpespsppddoxx
xolppppkrppddoxx
xolpppsrsppddoxx
xolppdprkpddroxx
xxolpppsrspkdoxx
xxoddpsrkddroxxx
xxxoodddrdooxxxx
xxxxxoooooxxxxxx""".split()
im = Image.new("RGBA", (16, 16)); [im.putpixel((x, y), (*P[c], 255)[:4] if len(P[c]) == 3 else P[c]) for y, r in enumerate(A) for x, c in enumerate(r)]
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../QoL_RP/textures/items/qol_hydra_egg.png"))
