# helper-1 trial run

| Check | Result |
| --- | --- |
| CPU cores | 4 (Intel Xeon, 2.30 GHz) |
| Memory | 15 GiB total, 14 GiB free, no swap |
| Free disk on / | 60 GB of 252 GB |
| Python | 3.13.18 |
| uv | yes, 0.11.32 |
| ffmpeg | yes, 6.1.1 (already installed) |
| Virtual environment | `~/gs_render/venv`, Python 3.13.18 |
| Packages | bpy 5.3.1, numpy 2.5.5, pillow 13.0.0, scipy 1.18.1, trimesh 5.2.6 |
| Benchmark | Cycles CPU, 1280 x 720, 64 samples (adaptive sampling off), OpenImageDenoise, 4 threads |
| Render 1 | 22.40 s |
| Render 2 | 25.45 s |
| H.264 encode (libx264, yuv420p) | works |

## Jobs

| Job | Real time | Render time | Seconds per sample |
| --- | --- | --- | --- |
| `farm.sh still hero` (2880 x 1620, 128 samples) | 23 min 53 s | 1405 s | about 11 (1405 s / 128; the log has no per-sample figure) |

Real time includes creating the environment again and building the scene.
