import sys, json, shutil, os, time
from gradio_client import Client, handle_file
from PIL import Image
D = "ai_brick/btc"
DUR = [5.0, 5.0, 5.0, 5.0, 3.5, 5.0, 5.0, 3.5]
BASE = "Real plastic toy brick stop-motion photo, macro lens, shallow depth of field, studio lighting. "
P = [
 "A toy minifigure businessman in a suit walks in front of a giant orange brick coin and looks up at it in shock, holding his head. The coin wobbles.",
 "A toy minifigure trader in a suit stands next to falling red brick bar chart columns, the bricks tumble down one by one, he puts his hands on his head.",
 "A toy minifigure scientist in a white coat walks beside a black brick computer with a glowing blue light, the yellow brick lock shakes and a brick pops off.",
 "Orange brick towers topple over like dominoes one after another, a toy minifigure in a suit runs away in panic.",
 "A red brick heart gently bounces and pulses, small sparkles.",
 "A toy minifigure businessman watches tall blue brick towers sink and a red brick falls from the top, he shrugs sadly.",
 "Small yellow brick coins slide toward a white brick bank building with columns, a toy minifigure banker in a suit walks in carrying a briefcase.",
 "A toy minifigure in a suit stands under a big orange brick question mark, scratches his head and looks at the camera.",
]
c = Client("https://cbensimon-wan2-2-fp8da-aoti-preview2.hf.space")
only = [int(x) for x in sys.argv[1:]] or range(8)
for i in only:
    out = f"{D}/clip{i}.mp4"
    if os.path.exists(out): continue
    seed = f"{D}/seed{i}.jpg"
    Image.open(f"brick3d/seeds_btc/f{i:05d}.png").convert("RGB").save(seed, quality=95)
    for attempt in range(3):
        try:
            t0 = time.time()
            res = c.predict(input_image=handle_file(seed), last_image=None, prompt=BASE + P[i], steps=6,
                negative_prompt="text, logo, letters, watermark, blurry, distorted, deformed hands, cartoon",
                duration_seconds=DUR[i], guidance_scale=1, guidance_scale_2=1, seed=42, randomize_seed=False,
                quality=6, scheduler="UniPCMultistep", flow_shift=3.0, frame_multiplier=16, safe_mode=False,
                video_component=True, api_name="/generate_video")
            v = res[0] if isinstance(res, (list, tuple)) else res
            if isinstance(v, dict): v = v.get("video") or v.get("path")
            shutil.copy(v, out); print("clip", i, round(time.time() - t0), "s", flush=True); break
        except Exception as e:
            print("clip", i, "err", repr(e)[:300], flush=True); time.sleep(20)
