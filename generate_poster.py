import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

def generate_starfield(width, height, num_stars=1200, seed=42):
    random.seed(seed)
    np.random.seed(seed)
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    for _ in range(num_stars):
        x = random.randint(0, width - 1)
        y = random.randint(0, height - 1)

        # Star size and brightness distribution
        r = random.random()
        if r > 0.985:
            # Bright star with diffraction spikes
            size = random.uniform(2.5, 4.0)
            brightness = random.randint(220, 255)
            # Spectral tint
            color_choice = random.choice([
                (200, 225, 255, brightness),  # Blue-white
                (255, 240, 210, brightness),  # Warm yellow
                (255, 210, 200, brightness),  # Soft red/orange
                (255, 255, 255, brightness)   # Pure white
            ])
            # Draw glow
            glow_radius = int(size * 3)
            glow_img = Image.new("RGBA", (glow_radius * 2 + 1, glow_radius * 2 + 1), (0, 0, 0, 0))
            gdraw = ImageDraw.Draw(glow_img)
            gdraw.ellipse(
                [(0, 0), (glow_radius * 2, glow_radius * 2)],
                fill=(color_choice[0], color_choice[1], color_choice[2], 60)
            )
            img.paste(glow_img, (int(x - glow_radius), int(y - glow_radius)), glow_img)

            # Draw core
            draw.ellipse([(x - size, y - size), (x + size, y + size)], fill=color_choice)

            # Diffraction spikes
            spike_len = int(size * 6)
            spike_color = (color_choice[0], color_choice[1], color_choice[2], 140)
            draw.line([(x - spike_len, y), (x + spike_len, y)], fill=spike_color, width=1)
            draw.line([(x, y - spike_len), (x, y + spike_len)], fill=spike_color, width=1)

        elif r > 0.85:
            size = random.uniform(1.2, 2.2)
            alpha = random.randint(150, 230)
            color = random.choice([
                (180, 210, 255, alpha),
                (255, 255, 255, alpha),
                (255, 230, 190, alpha)
            ])
            draw.ellipse([(x - size, y - size), (x + size, y + size)], fill=color)
        else:
            size = random.uniform(0.5, 1.0)
            alpha = random.randint(80, 180)
            draw.point((x, y), fill=(255, 255, 255, alpha))

    return img

def create_nebula_layer(width, height, seed=100):
    np.random.seed(seed)

    def make_cloud(w, h, color, scale):
        grid_w, grid_h = max(4, int(w / scale)), max(4, int(h / scale))
        raw = np.random.rand(grid_h, grid_w)

        img_raw = Image.fromarray((raw * 255).astype(np.uint8))
        img_smooth = img_raw.resize((w, h), Image.Resampling.BICUBIC)
        img_smooth = img_smooth.filter(ImageFilter.GaussianBlur(radius=scale / 1.5))

        arr = np.array(img_smooth, dtype=np.float32) / 255.0
        arr = np.power(arr, 2.2)

        nebula_arr = np.zeros((h, w, 4), dtype=np.uint8)
        nebula_arr[..., 0] = np.clip(arr * color[0], 0, 255).astype(np.uint8)
        nebula_arr[..., 1] = np.clip(arr * color[1], 0, 255).astype(np.uint8)
        nebula_arr[..., 2] = np.clip(arr * color[2], 0, 255).astype(np.uint8)
        nebula_arr[..., 3] = np.clip(arr * color[3], 0, 255).astype(np.uint8)
        return Image.fromarray(nebula_arr, "RGBA")

    base = Image.new("RGBA", (width, height), (0, 0, 0, 0))

    c1 = make_cloud(width, height, (0, 180, 220, 110), scale=280)
    c2 = make_cloud(width, height, (140, 40, 200, 95), scale=220)
    c3 = make_cloud(width, height, (220, 110, 30, 70), scale=180)
    c4 = make_cloud(width, height, (60, 130, 240, 80), scale=120)

    base = Image.alpha_composite(base, c1)
    base = Image.alpha_composite(base, c2)
    base = Image.alpha_composite(base, c3)
    base = Image.alpha_composite(base, c4)

    return base

def draw_distant_galaxy(width, height, cx, cy, rx, ry, angle_deg):
    galaxy_img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(galaxy_img)

    for r in range(min(rx, ry), 0, -2):
        alpha = int(255 * (1.0 - (r / min(rx, ry)) ** 0.6) * 0.4)
        color = (255, 235, 200, alpha)
        draw.ellipse([(cx - r * 1.5, cy - r), (cx + r * 1.5, cy + r)], fill=color)

    draw.ellipse([(cx - 15, cy - 10), (cx + 15, cy + 10)], fill=(255, 250, 230, 220))

    np.random.seed(77)
    for i in range(600):
        t = np.random.uniform(0, 4 * np.pi)
        dist = 20 + t * (rx / (4 * np.pi))
        arm_offset = 0 if np.random.rand() > 0.5 else np.pi
        angle = t + arm_offset

        gx = cx + dist * np.cos(angle)
        gy = cy + dist * np.sin(angle) * 0.4

        rad = math.radians(angle_deg)
        rx_rot = cx + (gx - cx) * math.cos(rad) - (gy - cy) * math.sin(rad)
        ry_rot = cy + (gx - cx) * math.sin(rad) + (gy - cy) * math.cos(rad)

        dot_r = random.uniform(1.0, 3.5)
        p_alpha = int(max(0, min(220, (1.0 - dist / (rx * 1.2)) * 180)))
        p_color = random.choice([
            (100, 200, 255, p_alpha),
            (210, 160, 255, p_alpha),
            (255, 220, 180, p_alpha)
        ])
        draw.ellipse([(rx_rot - dot_r, ry_rot - dot_r), (rx_rot + dot_r, ry_rot + dot_r)], fill=p_color)

    galaxy_img = galaxy_img.filter(ImageFilter.GaussianBlur(radius=1.5))
    return galaxy_img

def render_earth(radius, sun_angle_deg=45):
    """
    Renders a 3D-shaded photorealistic Earth sphere with clouds, continents, daylight and night city lights.
    """
    size = radius * 2

    # Meshgrid coordinates centered at 0
    y_vals = np.linspace(-radius, radius, size)
    x_vals = np.linspace(-radius, radius, size)
    x_grid, y_grid = np.meshgrid(x_vals, y_vals)

    r_sq = x_grid**2 + y_grid**2
    mask = r_sq <= (radius**2)

    # Normal vector components
    nz = np.zeros((size, size), dtype=np.float32)
    nz[mask] = np.sqrt(np.maximum(0, radius**2 - r_sq[mask])) / radius
    nx = x_grid / radius
    ny = y_grid / radius

    # Sun direction vector
    sun_rad = math.radians(sun_angle_deg)
    sx, sy, sz = math.cos(sun_rad) * 0.8, -math.sin(sun_rad) * 0.8, 0.6
    sun_norm = math.sqrt(sx*sx + sy*sy + sz*sz)
    sx, sy, sz = sx/sun_norm, sy/sun_norm, sz/sun_norm

    # Diffuse light
    dot = nx * sx + ny * sy + nz * sz
    light = np.clip(dot, 0.0, 1.0)

    # Procedural continents and land detail
    np.random.seed(123)
    c_grid = np.random.rand(40, 40)
    c_img = Image.fromarray((c_grid * 255).astype(np.uint8)).resize((size, size), Image.Resampling.BICUBIC)
    c_img = c_img.filter(ImageFilter.GaussianBlur(radius=12))
    c_arr = np.array(c_img, dtype=np.float32) / 255.0

    d_grid = np.random.rand(80, 80)
    d_img = Image.fromarray((d_grid * 255).astype(np.uint8)).resize((size, size), Image.Resampling.BICUBIC)
    d_img = d_img.filter(ImageFilter.GaussianBlur(radius=5))
    d_arr = np.array(d_img, dtype=np.float32) / 255.0

    land_mask = (c_arr + d_arr * 0.3) > 0.51

    # Clouds
    cloud_grid = np.random.rand(60, 60)
    cloud_img = Image.fromarray((cloud_grid * 255).astype(np.uint8)).resize((size, size), Image.Resampling.BICUBIC)
    cloud_img = cloud_img.filter(ImageFilter.GaussianBlur(radius=8))
    cloud_arr = np.array(cloud_img, dtype=np.float32) / 255.0
    clouds = np.clip((cloud_arr - 0.44) * 3.2, 0.0, 1.0)

    # Base Earth colors
    ocean_r = 12 + nz * 15
    ocean_g = 45 + nz * 75
    ocean_b = 110 + nz * 115

    land_r = 25 + d_arr * 95
    land_g = 85 + c_arr * 105
    land_b = 35 + d_arr * 55

    surf_r = np.where(land_mask, land_r, ocean_r)
    surf_g = np.where(land_mask, land_g, ocean_g)
    surf_b = np.where(land_mask, land_b, ocean_b)

    day_r = surf_r * (0.04 + 0.96 * light)
    day_g = surf_g * (0.04 + 0.96 * light)
    day_b = surf_b * (0.04 + 0.96 * light)

    # Night city lights
    night_factor = np.clip(1.0 - (light * 3.5), 0.0, 1.0)
    city_lights = np.power(d_arr, 2.8) * land_mask * night_factor
    night_r = city_lights * 255
    night_g = city_lights * 175
    night_b = city_lights * 60

    final_r = day_r + night_r
    final_g = day_g + night_g
    final_b = day_b + night_b

    cloud_light = np.clip(light + 0.25, 0.2, 1.0)
    final_r = final_r * (1.0 - clouds * 0.82) + (240 * clouds * cloud_light)
    final_g = final_g * (1.0 - clouds * 0.82) + (248 * clouds * cloud_light)
    final_b = final_b * (1.0 - clouds * 0.82) + (255 * clouds * cloud_light)

    # Cyan Rayleigh atmosphere edge glow
    fresnel = np.power(1.0 - nz, 3.2)
    fresnel_light = np.clip(light + 0.5, 0.2, 1.0)
    final_r += fresnel * 45 * fresnel_light
    final_g += fresnel * 165 * fresnel_light
    final_b += fresnel * 255 * fresnel_light

    final_r = np.clip(final_r, 0, 255).astype(np.uint8)
    final_g = np.clip(final_g, 0, 255).astype(np.uint8)
    final_b = np.clip(final_b, 0, 255).astype(np.uint8)
    alpha = np.where(mask, 255, 0).astype(np.uint8)

    rgba = np.stack([final_r, final_g, final_b, alpha], axis=-1)
    earth_surface = Image.fromarray(rgba, "RGBA")

    # Atmosphere Outer Halo Glow
    glow_size = size + 160
    glow_img = Image.new("RGBA", (glow_size, glow_size), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow_img)
    center = glow_size // 2

    for r_out in range(radius + 75, radius - 10, -2):
        dist_factor = (r_out - radius) / 75.0
        a = int(max(0, min(180, (1.0 - dist_factor) ** 2 * 140)))
        gdraw.ellipse(
            [(center - r_out, center - r_out), (center + r_out, center + r_out)],
            fill=(20, 145, 255, a)
        )

    glow_img = glow_img.filter(ImageFilter.GaussianBlur(radius=18))
    glow_img.paste(earth_surface, ((glow_size - size) // 2, (glow_size - size) // 2), earth_surface)
    return glow_img

def render_spacecraft(width=160, height=220):
    ship = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ship)
    cx, cy = width // 2, 70

    trail = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(trail)

    plume_pts = [(cx - 12, 110), (cx + 12, 110), (cx + 25, 180), (cx, 215), (cx - 25, 180)]
    tdraw.polygon(plume_pts, fill=(0, 210, 255, 230))

    inner_plume = [(cx - 6, 110), (cx + 6, 110), (cx + 10, 160), (cx, 195), (cx - 10, 160)]
    tdraw.polygon(inner_plume, fill=(240, 250, 255, 255))

    tdraw.ellipse([(cx - 30, 95), (cx + 30, 155)], fill=(180, 50, 255, 120))
    trail = trail.filter(ImageFilter.GaussianBlur(radius=4))

    ship.paste(trail, (0, 0), trail)

    fuselage = [
        (cx, 10), (cx + 18, 55), (cx + 22, 105),
        (cx + 14, 112), (cx - 14, 112), (cx - 22, 105), (cx - 18, 55),
    ]
    draw.polygon(fuselage, fill=(235, 240, 248, 255))

    highlight = [(cx, 10), (cx + 18, 55), (cx + 22, 105), (cx, 112)]
    draw.polygon(highlight, fill=(255, 255, 255, 80))

    left_wing = [(cx - 18, 60), (cx - 58, 100), (cx - 52, 112), (cx - 16, 95)]
    right_wing = [(cx + 18, 60), (cx + 58, 100), (cx + 52, 112), (cx + 16, 95)]
    draw.polygon(left_wing, fill=(20, 30, 50, 255))
    draw.polygon(right_wing, fill=(35, 48, 70, 255))

    draw.line([(cx - 58, 100), (cx - 52, 112)], fill=(0, 240, 255, 255), width=2)
    draw.line([(cx + 58, 100), (cx + 52, 112)], fill=(0, 240, 255, 255), width=2)

    canopy = [(cx, 30), (cx + 8, 52), (cx, 68), (cx - 8, 52)]
    draw.polygon(canopy, fill=(0, 190, 240, 255))
    draw.polygon([(cx, 30), (cx + 8, 52), (cx, 68)], fill=(180, 240, 255, 255))

    draw.rectangle([(cx - 12, 108), (cx + 12, 115)], fill=(60, 65, 75, 255))

    return ship

def build_poster(width=1600, height=2000):
    print(f"Generating World Space Day poster ({width}x{height})...")

    poster = Image.new("RGBA", (width, height), (3, 5, 12, 255))

    grad = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(grad)
    for y in range(height):
        ratio = y / height
        r = int(5 + ratio * 10)
        g = int(8 + (1.0 - ratio) * 20)
        b = int(25 + (1.0 - ratio) * 35)
        gdraw.line([(0, y), (width, y)], fill=(r, g, b, 255))

    poster = Image.alpha_composite(poster, grad)

    print("- Rendering nebulae...")
    nebula = create_nebula_layer(width, height, seed=2025)
    poster = Image.alpha_composite(poster, nebula)

    print("- Rendering distant galaxy...")
    galaxy = draw_distant_galaxy(width, height, cx=int(width * 0.78), cy=int(height * 0.22), rx=180, ry=90, angle_deg=-28)
    poster = Image.alpha_composite(poster, galaxy)

    print("- Rendering star field...")
    stars = generate_starfield(width, height, num_stars=1600, seed=101)
    poster = Image.alpha_composite(poster, stars)

    print("- Rendering photorealistic Earth...")
    earth_radius = int(width * 0.42)
    earth_img = render_earth(earth_radius, sun_angle_deg=40)

    earth_x = (width - earth_img.width) // 2
    earth_y = int(height * 0.48)
    poster.paste(earth_img, (earth_x, earth_y), earth_img)

    print("- Adding spacecraft and glowing thruster trail...")
    draw = ImageDraw.Draw(poster)

    start_p = (width * 0.38, height * 0.70)
    end_p = (width * 0.72, height * 0.28)

    trail_img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(trail_img)

    steps = 100
    points = []
    for i in range(steps + 1):
        t = i / steps
        ctrl_x, ctrl_y = width * 0.50, height * 0.55
        px = (1 - t)**2 * start_p[0] + 2 * (1 - t) * t * ctrl_x + t**2 * end_p[0]
        py = (1 - t)**2 * start_p[1] + 2 * (1 - t) * t * ctrl_y + t**2 * end_p[1]
        points.append((px, py))

    for i in range(len(points) - 1):
        progress = i / len(points)
        w = int(1 + progress * 6)
        alpha = int(30 + progress * 200)
        tdraw.line([points[i], points[i+1]], fill=(0, 220, 255, alpha), width=w)

    trail_img = trail_img.filter(ImageFilter.GaussianBlur(radius=2))
    poster = Image.alpha_composite(poster, trail_img)

    ship = render_spacecraft(width=180, height=240)
    ship_rotated = ship.rotate(35, resample=Image.Resampling.BICUBIC, expand=True)
    ship_pos = (int(end_p[0] - ship_rotated.width / 2), int(end_p[1] - ship_rotated.height / 2))
    poster.paste(ship_rotated, ship_pos, ship_rotated)

    print("- Adding HUD telemetry graphic accents...")
    hud_img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    hdraw = ImageDraw.Draw(hud_img)

    margin = 40
    frame_col = (0, 210, 255, 120)
    corner_len = 40
    hdraw.line([(margin, margin), (margin + corner_len, margin)], fill=frame_col, width=2)
    hdraw.line([(margin, margin), (margin, margin + corner_len)], fill=frame_col, width=2)
    hdraw.line([(width - margin, margin), (width - margin - corner_len, margin)], fill=frame_col, width=2)
    hdraw.line([(width - margin, margin), (width - margin, margin + corner_len)], fill=frame_col, width=2)
    hdraw.line([(margin, height - margin), (margin + corner_len, height - margin)], fill=frame_col, width=2)
    hdraw.line([(margin, height - margin), (margin, height - margin - corner_len)], fill=frame_col, width=2)
    hdraw.line([(width - margin, height - margin), (width - margin - corner_len, height - margin)], fill=frame_col, width=2)
    hdraw.line([(width - margin, height - margin), (width - margin, height - margin - corner_len)], fill=frame_col, width=2)

    poster = Image.alpha_composite(poster, hud_img)

    print("- Adding typography...")
    def get_font(size, bold=False):
        font_names = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf" if bold else "/usr/share/fonts/truetype/freefont/FreeSans.ttf"
        ]
        for name in font_names:
            try:
                return ImageFont.truetype(name, size)
            except Exception:
                continue
        return ImageFont.load_default()

    font_top = get_font(int(22 * (width / 1600)), bold=True)
    font_main = get_font(int(102 * (width / 1600)), bold=True)
    font_sub = get_font(int(32 * (width / 1600)), bold=True)
    font_body = get_font(int(25 * (width / 1600)), bold=False)
    font_cta = get_font(int(28 * (width / 1600)), bold=True)
    font_hud = get_font(int(15 * (width / 1600)), bold=False)

    text_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(text_layer)

    top_label = "GLOBAL CELEBRATION OF SCIENCE & EXPLORATION"
    bbox = font_top.getbbox(top_label)
    tw = bbox[2] - bbox[0]
    tdraw.text(((width - tw) / 2, int(85 * (height / 2000))), top_label, fill=(0, 220, 255, 230), font=font_top)

    tdraw.line([(width / 2 - 180, int(125 * (height / 2000))), (width / 2 + 180, int(125 * (height / 2000)))], fill=(0, 220, 255, 120), width=1)

    title_text = "WORLD SPACE DAY"
    bbox_t = font_main.getbbox(title_text)
    tw_t = bbox_t[2] - bbox_t[0]
    title_x = (width - tw_t) / 2
    title_y = int(145 * (height / 2000))

    glow_text = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gtdraw = ImageDraw.Draw(glow_text)
    gtdraw.text((title_x, title_y), title_text, fill=(0, 200, 255, 200), font=font_main)
    glow_text = glow_text.filter(ImageFilter.GaussianBlur(radius=10))
    text_layer = Image.alpha_composite(text_layer, glow_text)

    tdraw.text((title_x, title_y), title_text, fill=(255, 255, 255, 255), font=font_main)

    sub_text = "“Explore Beyond. Dream Beyond. Discover Beyond.”"
    bbox_s = font_sub.getbbox(sub_text)
    tw_s = bbox_s[2] - bbox_s[0]
    tdraw.text(((width - tw_s) / 2, int(275 * (height / 2000))), sub_text, fill=(210, 235, 255, 240), font=font_sub)

    body_text = "“From Earth to the stars, every great discovery begins with curiosity.”"
    bbox_b = font_body.getbbox(body_text)
    tw_b = bbox_b[2] - bbox_b[0]
    body_y = int(height * 0.81)

    bg_pill = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(bg_pill)
    pill_w = tw_b + 80
    pill_h = int(56 * (height / 2000))
    pill_x = (width - pill_w) / 2
    pill_y = body_y - int(12 * (height / 2000))
    pdraw.rounded_rectangle([(pill_x, pill_y), (pill_x + pill_w, pill_y + pill_h)], radius=28, fill=(8, 16, 32, 185), outline=(0, 180, 240, 100), width=1)
    text_layer = Image.alpha_composite(text_layer, bg_pill)

    tdraw.text(((width - tw_b) / 2, body_y), body_text, fill=(240, 248, 255, 255), font=font_body)

    cta_text = "LOOK UP. DREAM BIG. EXPLORE THE UNIVERSE."
    bbox_c = font_cta.getbbox(cta_text)
    tw_c = bbox_c[2] - bbox_c[0]
    cta_y = int(height * 0.90)

    badge_w = tw_c + 90
    badge_h = int(62 * (height / 2000))
    badge_x = (width - badge_w) / 2
    badge_y = cta_y - int(14 * (height / 2000))

    cta_bg = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(cta_bg)
    cdraw.rounded_rectangle([(badge_x, badge_y), (badge_x + badge_w, badge_y + badge_h)], radius=12, fill=(0, 140, 240, 220), outline=(120, 230, 255, 255), width=2)

    cta_glow = cta_bg.filter(ImageFilter.GaussianBlur(radius=8))
    text_layer = Image.alpha_composite(text_layer, cta_glow)
    text_layer = Image.alpha_composite(text_layer, cta_bg)

    tdraw.text(((width - tw_c) / 2, cta_y), cta_text, fill=(255, 255, 255, 255), font=font_cta)

    telemetry = "SYS.LOC: 0.0000° N, 0.0000° E  |  MISSION: DEEP SPACE DISCOVERY  |  OFFICIAL CAMPAIGN"
    bbox_m = font_hud.getbbox(telemetry)
    tw_m = bbox_m[2] - bbox_m[0]
    tdraw.text(((width - tw_m) / 2, height - int(50 * (height / 2000))), telemetry, fill=(120, 170, 210, 180), font=font_hud)

    poster = Image.alpha_composite(poster, text_layer)
    return poster.convert("RGB")

if __name__ == "__main__":
    poster_1600 = build_poster(1600, 2000)
    poster_1600.save("world_space_day_poster.png", "PNG", quality=95)
    print("Saved world_space_day_poster.png successfully!")

    poster_2400 = build_poster(2400, 3000)
    poster_2400.save("world_space_day_poster_4k.png", "PNG", quality=95)
    print("Saved world_space_day_poster_4k.png successfully!")
