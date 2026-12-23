"""Scene settings and rendering (Cycles on the processor)."""
import bpy, os, sys, time, math


def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True); import gs_mats; gs_mats.MATS.clear()


def setup(w, h, spp, threads=2, look="AgX - Medium High Contrast", exposure=0.0, denoise=True, noise=0.02, blur=False, bounces=(6, 3, 4, 8, 8), transparent=False, clamp=4.0, fps=24, persistent=False, white=None):
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = noise > 0; c.adaptive_threshold = noise; c.adaptive_min_samples = min(spp, 16)
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = bounces; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = clamp; c.sample_clamp_direct = 0.0; c.blur_glossy = 0.6; c.use_light_tree = True
    c.use_denoising = denoise
    if denoise: c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"; c.denoising_quality = "HIGH"
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.threads_mode = "FIXED"; r.threads = threads; r.film_transparent = transparent; r.use_motion_blur = blur; r.motion_blur_shutter = 0.5; r.fps = fps; r.use_persistent_data = persistent; r.filter_size = 1.5; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA" if transparent else "RGB"; r.image_settings.color_depth = "8"
    v = s.view_settings; v.view_transform = "AgX"
    try: v.look = look
    except Exception as e: print("look", e)
    v.exposure = exposure; v.gamma = 1.0
    if white:
        v.use_white_balance = True; v.white_balance_temperature = white
    return s


def render(path, frame=None):
    s = bpy.context.scene
    if frame is not None: s.frame_set(frame)
    s.render.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); print(f"{path}  {time.time() - t:.0f} s", flush=True)
