# Kehidupan Kita — Malaysian Animated Short Film

A 60–90 second Malay-language 3D animated short-film pipeline built on the Wan2.2 TI2V-5B model.

## Creative brief
- Style: polished stylized 3D family animation (original look; not copying any specific studio or characters)
- Setting: contemporary Malaysia
- Story: a day in the life of a Malaysian family and neighbourhood, from sunrise to night
- Narration: Bahasa Melayu, generated with Microsoft Edge TTS voice `ms-MY-OsmanNeural`
- Output: 1280x704 video clips assembled into `output/kehidupan_kita_final.mp4`

## GPU requirements
Wan2.2 TI2V-5B supports 720p generation and the upstream README documents a single-GPU path requiring at least 24 GB VRAM (for example, RTX 4090). Use a RunPod GPU pod with at least 24 GB VRAM; 48 GB or more gives more headroom. Generation of 15 separate clips can take a substantial amount of GPU time and incurs cloud charges.

GitHub Actions hosted runners are not suitable for running this model. This project therefore uses RunPod as the GPU machine and GitHub as the source repository.

## Run on RunPod
1. Create a GPU Pod with an Ubuntu/PyTorch CUDA image and at least 24 GB VRAM.
2. Open its terminal and clone this repository:
   `git clone https://github.com/drexian-08/Wan2.2.git && cd Wan2.2`
3. Run:
   `bash projects/kehidupan-malaysia/setup_runpod.sh`
4. Generate the film:
   `python projects/kehidupan-malaysia/generate_film.py --ckpt-dir ./Wan2.2-TI2V-5B`
5. Final video and intermediate clips will be in `projects/kehidupan-malaysia/output/`.

The setup script downloads the official Wan-AI model weights. Model downloads are large; make sure the Pod has sufficient disk space (allow at least 80 GB free).

## Notes
- The video model generates silent clips. The pipeline creates a separate Malay narration track and muxes it into the finished MP4.
- TTS requires internet access from the Pod.
- The narration is original and the prompts describe Malaysian settings, clothing and everyday details.
- If a clip fails, rerun the command; already completed scene clips are reused unless `--overwrite` is supplied.
- Do not commit model weights or generated videos to GitHub. Download the final MP4 from the Pod or upload it to your own storage.
