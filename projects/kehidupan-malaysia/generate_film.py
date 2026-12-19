#!/usr/bin/env python3
"""Generate a Malay narrated Malaysian short film using Wan2.2 TI2V-5B."""

from __future__ import annotations

import argparse
import asyncio
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "output"
SCENES = [
    {
        "name": "01_sunrise",
        "prompt": "Wide cinematic establishing shot of a peaceful Malaysian neighbourhood at sunrise, tropical trees moving gently in the morning breeze, modest modern terrace houses mixed with traditional kampung details, warm golden light, birds crossing a pastel sky, polished stylized 3D family animation, expressive handcrafted environments, rich natural colors, smooth camera dolly, wholesome atmosphere, no text, no logos."
    },
    {
        "name": "02_family_breakfast",
        "prompt": "Inside a welcoming Malaysian family home, a mother serves nasi lemak, toast and tea at the breakfast table while a father smiles and two children get ready for the day, modest contemporary Malaysian home, warm morning sunlight through the window, tasteful colorful clothing, polished stylized 3D family animation, cinematic medium shot, natural gestures, no text, no logos."
    },
    {
        "name": "03_school_prep",
        "prompt": "A Malaysian schoolchild in a neat school uniform packs books into a backpack near the front door, parent gently checks the child's collar, cheerful family moment, contemporary Malaysian home, soft morning light, polished stylized 3D family animation, expressive faces, cinematic close-up, no text, no logos."
    },
    {
        "name": "04_commute",
        "prompt": "Busy but friendly Malaysian morning street with cars, motorcycles and a local bus moving along a leafy road, shop lots opening, tropical roadside plants, safe everyday traffic, warm sun, polished stylized 3D family animation, smooth tracking shot, cinematic composition, no readable signs, no text, no logos."
    },
    {
        "name": "05_school",
        "prompt": "Malaysian primary school courtyard, diverse schoolchildren in neat uniforms walking together toward their classroom, trees and covered walkway, friendly teacher greeting them, bright daylight, polished stylized 3D family animation, lively but natural movement, wide shot, no text, no logos."
    },
    {
        "name": "06_small_business",
        "prompt": "A Malaysian neighbourhood kedai runcit owner arranging fresh fruit and vegetables outside a small local shop, a customer arrives with a friendly wave, colourful produce, authentic everyday Malaysian street details, warm daylight, polished stylized 3D family animation, cinematic medium shot, no readable signs, no text, no logos."
    },
    {
        "name": "07_office",
        "prompt": "A young Malaysian office worker collaborating kindly with colleagues at a bright modern workplace, laptop screens turned away with no readable content, sunlight and indoor plants, focused optimistic expressions, polished stylized 3D family animation, gentle camera movement, no text, no logos."
    },
    {
        "name": "08_lunch",
        "prompt": "Close cinematic view of friends enjoying a Malaysian lunch at a bustling open-air food court, plates of rice, vegetables and local dishes on the table, joyful conversation, fans turning overhead, warm natural colors, polished stylized 3D family animation, no text, no logos."
    },
    {
        "name": "09_afternoon_rain",
        "prompt": "Tropical Malaysian afternoon rain falling over a quiet residential lane, raindrops on green leaves, neighbours sharing shelter under a shop awning, soft reflections on the pavement, atmospheric cinematic lighting, polished stylized 3D family animation, slow gentle camera pan, no text, no logos."
    },
    {
        "name": "10_helping_neighbour",
        "prompt": "A Malaysian teenager helps an elderly neighbour carry grocery bags up a short front path, both exchange a grateful smile, friendly terrace-house neighbourhood, late afternoon golden light, polished stylized 3D family animation, warm emotional storytelling, no text, no logos."
    },
    {
        "name": "11_playtime",
        "prompt": "Children playing badminton and cycling slowly at a Malaysian neighbourhood community park in the late afternoon, parents chatting nearby, tropical trees and apartment blocks in the distance, joyful safe community atmosphere, polished stylized 3D family animation, wide cinematic shot, no text, no logos."
    },
    {
        "name": "12_market",
        "prompt": "Colourful Malaysian pasar malam at dusk, food stalls glowing with warm lights, vendors preparing local snacks, families strolling together, gentle steam rising from food, lively welcoming atmosphere, polished stylized 3D family animation, cinematic moving shot, no readable signs, no text, no logos."
    },
    {
        "name": "13_family_dinner",
        "prompt": "Malaysian family gathered around the dinner table at home, sharing food and stories, children laughing while parents listen, warm pendant light, intimate heartfelt moment, polished stylized 3D family animation, cinematic slow push-in, no text, no logos."
    },
    {
        "name": "14_night_neighbourhood",
        "prompt": "Peaceful Malaysian neighbourhood at night, warm lights glowing from house windows, silhouettes of families at home, tropical trees under a deep blue evening sky, calm cinematic aerial pullback, polished stylized 3D family animation, no text, no logos."
    },
    {
        "name": "15_closing",
        "prompt": "Hopeful cinematic final shot of a Malaysian neighbourhood at twilight transitioning into a starry night, several neighbours from different backgrounds smiling and waving together outside their homes, warm community spirit, beautiful soft volumetric light, polished stylized 3D family animation, slow camera pullback, no text, no logos."
    },
]

NARRATION = (
    "Setiap hari, kehidupan bermula dengan cerita yang sederhana. "
    "Di sebuah rumah, keluarga bersiap untuk memulakan hari. "
    "Ada yang ke sekolah, ada yang ke tempat kerja, dan ada juga yang membuka pintu rezeki di kedai kecil mereka. "
    "Di jalan raya, kita berkongsi perjalanan. Di sekolah, anak-anak menimba ilmu dan membina impian. "
    "Di tempat kerja, setiap usaha membawa harapan untuk hari esok. "
    "Apabila hujan turun, kita berteduh. Apabila jiran memerlukan bantuan, kita hulurkan tangan. "
    "Di taman, gelak tawa anak-anak menghidupkan suasana petang. "
    "Menjelang senja, pasar malam mula meriah dengan warna, aroma dan senyuman. "
    "Akhirnya, kita pulang ke rumah, berkumpul bersama keluarga dan mensyukuri apa yang ada. "
    "Inilah kehidupan kita. Berbeza cerita, berbeza impian, tetapi berkongsi satu tempat yang kita panggil rumah. "
    "Inilah Malaysia."
)


def run(cmd: list[str]) -> None:
    print("\n+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(cmd, check=True)


async def make_narration(path: Path, voice: str) -> None:
    import edge_tts
    communicate = edge_tts.Communicate(NARRATION, voice)
    await communicate.save(str(path))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ckpt-dir", default="./Wan2.2-TI2V-5B")
    parser.add_argument("--size", default="1280*704")
    parser.add_argument("--voice", default="ms-MY-OsmanNeural")
    parser.add_argument("--steps", type=int, default=20)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    ckpt = Path(args.ckpt_dir).resolve()
    if not (ckpt / "models_t5_umt5-xxl-enc-bf16.pth").exists():
        raise SystemExit(f"Checkpoint not found or incomplete: {ckpt}")
    if shutil.which("ffmpeg") is None:
        raise SystemExit("ffmpeg is required. Run setup_runpod.sh first.")
    if not (ROOT / "generate.py").exists():
        raise SystemExit(f"Wan2.2 generate.py not found at {ROOT}")

    OUT.mkdir(parents=True, exist_ok=True)
    clips_dir = OUT / "clips"
    clips_dir.mkdir(exist_ok=True)
    clips: list[Path] = []

    for index, scene in enumerate(SCENES, start=1):
        clip = clips_dir / f"{scene['name']}.mp4"
        clips.append(clip)
        if clip.exists() and not args.overwrite:
            print(f"Reusing {clip}")
            continue

        command = [
            sys.executable, str(ROOT / "generate.py"),
            "--task", "ti2v-5B",
            "--size", args.size,
            "--ckpt_dir", str(ckpt),
            "--offload_model", "True",
            "--convert_model_dtype",
            "--t5_cpu",
            "--sample_steps", str(args.steps),
            "--frame_num", "121",
            "--base_seed", str(20261219 + index),
            "--prompt", scene["prompt"],
            "--save_file", str(clip),
        ]
        run(command)

    concat_file = OUT / "clips.txt"
    concat_file.write_text(
        "".join(f"file '{p.resolve().as_posix()}'\n" for p in clips),
        encoding="utf-8",
    )
    silent_video = OUT / "kehidupan_kita_silent.mp4"
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_file), "-c:v", "libx264", "-preset", "fast",
        "-crf", "18", "-pix_fmt", "yuv420p", str(silent_video),
    ])

    narration = OUT / "narasi_ms.mp3"
    asyncio.run(make_narration(narration, args.voice))
    final_video = OUT / "kehidupan_kita_final.mp4"
    run([
        "ffmpeg", "-y", "-i", str(silent_video), "-i", str(narration),
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart", str(final_video),
    ])
    print(json.dumps({
        "status": "completed",
        "video": str(final_video),
        "scene_count": len(SCENES),
        "voice": args.voice,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
