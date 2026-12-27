#!/usr/bin/env python3
"""
Generate Warband 1.174 native dynamic world-map Martian red-earth decal assets:
  - Merged_Mod_1174/Textures/rp_rift_ground_patch.dds (256x256 BGRA8888 + mipmaps, organic feathered alpha)
  - Merged_Mod_1174/Resource/rp_rift_ground.brf (rfver 1: texture + alpha-blended no-zwrite material + 3 organic patch meshes)
  - Registers `load_mod_resource = rp_rift_ground` in Merged_Mod_1174/module.ini
"""

import math
import os
import struct
from PIL import Image

import assemble_merged_1174_assets as ama


def _pack_tag(s: str) -> bytes:
    b = s.encode("ascii")
    return struct.pack("<I", len(b)) + b


def build_feathered_dds(src_dds_path: str, dst_dds_path: str, size: int = 256):
    im = Image.open(src_dds_path).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
    px = im.load()
    cx = (size - 1) * 0.5
    cy = (size - 1) * 0.5
    max_r = size * 0.48

    for y in range(size):
        for x in range(size):
            r, g, b, _ = px[x, y]
            dx = (x - cx) / max_r
            dy = (y - cy) / max_r
            dist = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)

            # Organic irregular lobe modulation (avoids circular stamp look)
            lobe = (
                1.0
                + 0.14 * math.sin(3.0 * ang + 0.4)
                + 0.09 * math.cos(5.0 * ang - 1.1)
                + 0.05 * math.sin(7.0 * ang + 2.2)
            )
            eff = dist / lobe

            # Rich scorched Martian crimson-ochre tint (high contrast vs green/snow/sand)
            nr = min(255, int(r * 1.18 + 26))
            ng = min(255, int(g * 0.58 + 6))
            nb = min(255, int(b * 0.48 + 4))

            # Darken inner crater/blight core slightly for dramatic focal depth
            if eff < 0.45:
                core_k = 0.80 + 0.20 * (eff / 0.45)
                nr = int(nr * core_k)
                ng = int(ng * core_k * 0.90)
                nb = int(nb * core_k * 0.90)

            # Smooth cubic feather from eff=0.45 (opaque) to eff=1.0 (transparent)
            if eff <= 0.45:
                a = 242
            elif eff >= 1.0:
                a = 0
            else:
                t = (eff - 0.45) / 0.55
                smooth = 1.0 - (3.0 * t * t - 2.0 * t * t * t)
                a = int(242 * smooth)

            px[x, y] = (nr, ng, nb, a)

    # Build full mipmap chain down to 1x1
    mips = []
    cur = im
    while True:
        mips.append(cur)
        if cur.width == 1 and cur.height == 1:
            break
        cur = cur.resize((max(1, cur.width // 2), max(1, cur.height // 2)), Image.Resampling.LANCZOS)

    # Standard 128-byte uncompressed BGRA8888 DDS header with mipmaps
    DDSD_CAPS = 0x1
    DDSD_HEIGHT = 0x2
    DDSD_WIDTH = 0x4
    DDSD_PITCH = 0x8
    DDSD_PIXELFORMAT = 0x1000
    DDSD_MIPMAPCOUNT = 0x20000
    DDPF_ALPHAPIXELS = 0x1
    DDPF_RGB = 0x40
    DDSCAPS_COMPLEX = 0x8
    DDSCAPS_TEXTURE = 0x1000
    DDSCAPS_MIPMAP = 0x400000

    flags = DDSD_CAPS | DDSD_HEIGHT | DDSD_WIDTH | DDSD_PITCH | DDSD_PIXELFORMAT | DDSD_MIPMAPCOUNT
    pitch = size * 4
    header = bytearray(128)
    header[0:4] = b"DDS "
    struct.pack_into(
        "<7I", header, 4,
        124, flags, size, size, pitch, 0, len(mips)
    )
    # DDS_PIXELFORMAT at offset 76 (32 bytes): BGRA8888
    struct.pack_into(
        "<8I", header, 76,
        32, DDPF_RGB | DDPF_ALPHAPIXELS, 0, 32,
        0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000
    )
    struct.pack_into("<4I", header, 108, DDSCAPS_COMPLEX | DDSCAPS_TEXTURE | DDSCAPS_MIPMAP, 0, 0, 0)

    os.makedirs(os.path.dirname(dst_dds_path), exist_ok=True)
    with open(dst_dds_path, "wb") as f:
        f.write(header)
        for m in mips:
            # Convert RGBA -> BGRA bytes
            raw = m.tobytes("raw", "BGRA")
            f.write(raw)
    print(f"[DDS] Wrote {dst_dds_path} ({size}x{size}, {len(mips)} mips, {os.path.getsize(dst_dds_path)} bytes)")


def _build_organic_patch_mesh(name: str, mat_name: str, radius: float, phase: float, uv_rot: float) -> bytes:
    """Build a single Warband rfver=1 mesh (flags=BRF_WB_MODEL_FORMAT=0x10000, no tangent space)."""
    segs = 24
    rings = [
        (0.32, 0.16, 245),
        (0.65, 0.12, 225),
        (0.88, 0.08, 120),
        (1.00, 0.04, 0),
    ]

    # Positions: center (0) + rings * segs
    positions = [(0.0, 0.0, 0.18)]
    uvs = [(0.5, 0.5)]
    colors = [0xF5FFFFFF]  # ARGB/BGRA alpha=245, white RGB

    cos_r = math.cos(uv_rot)
    sin_r = math.sin(uv_rot)

    for r_frac, z_h, alpha in rings:
        for s in range(segs):
            ang = (2.0 * math.pi * s) / segs
            # Organic perimeter waviness
            wobble = (
                1.0
                + 0.12 * math.sin(3.0 * ang + phase)
                + 0.07 * math.cos(5.0 * ang - phase * 1.3)
            )
            rr = radius * r_frac * wobble
            px = rr * math.cos(ang)
            py = rr * math.sin(ang)
            positions.append((px, py, z_h))

            # Rotated UV in [0.02..0.98]
            ux = 0.48 * r_frac * math.cos(ang)
            uy = 0.48 * r_frac * math.sin(ang)
            ru = 0.5 + (ux * cos_r - uy * sin_r)
            rv = 0.5 + (ux * sin_r + uy * cos_r)
            uvs.append((ru, rv))

            col = (alpha << 24) | 0x00FFFFFF
            colors.append(col)

    # Triangles (CCW winding facing +Z)
    tris = []
    # Center fan -> ring 0 (indices 1..segs)
    for s in range(segs):
        n = (s + 1) % segs
        tris.append((0, 1 + s, 1 + n))
    # Ring quads
    for ri in range(len(rings) - 1):
        b0 = 1 + ri * segs
        b1 = 1 + (ri + 1) * segs
        for s in range(segs):
            n = (s + 1) % segs
            i00, i01 = b0 + s, b0 + n
            i10, i11 = b1 + s, b1 + n
            tris.append((i00, i10, i11))
            tris.append((i00, i11, i01))

    out = bytearray()
    out += _pack_tag(name)
    out += struct.pack("<I", 0x00020000)  # BRF_WB_MODEL_FORMAT (no tangent space)
    out += _pack_tag(mat_name)

    # Positions
    out += struct.pack("<I", len(positions))
    for px, py, pz in positions:
        out += struct.pack("<3f", px, py, pz)

    # Bone count = 0, extra_frames = 0
    out += struct.pack("<2I", 0, 0)

    # Vertices (wb_fmt without tangent: u32 pos_idx, u32 color, 3f normal, 2f uv -> 28 bytes)
    out += struct.pack("<I", len(positions))
    for idx in range(len(positions)):
        u, v = uvs[idx]
        out += struct.pack("<2I3f2f", idx, colors[idx], 0.0, 0.0, 1.0, u, v)

    # Triangles
    out += struct.pack("<i", len(tris))
    for a, b, c in tris:
        out += struct.pack("<3I", a, b, c)

    return bytes(out)


def build_brf(dst_brf_path: str):
    out = bytearray()

    # 1. rfver = 1 (Warband 1.174 format: exact 6-byte 'rfver ' tag with trailing space)
    out += _pack_tag("rfver ")
    out += struct.pack("<I", 1)

    # 2. texture section
    out += _pack_tag("texture")
    out += struct.pack("<I", 1)
    out += _pack_tag("rp_rift_ground_patch.dds")
    out += struct.pack("<I", 0)

    # 3. material section (6-tag Warband format)
    # flags = 0x00000101 -> BLEND (0x100) | NO_ZWRITE (0x001)
    out += _pack_tag("material")
    out += struct.pack("<I", 1)
    out += _pack_tag("rp_rift_ground_mat")
    out += struct.pack("<I", 0x00000101)
    out += _pack_tag("simple_shader")
    out += _pack_tag("rp_rift_ground_patch")  # diffuseA
    out += _pack_tag("none")                  # diffuseB
    out += _pack_tag("none")                  # bump
    out += _pack_tag("none")                  # enviro
    out += _pack_tag("none")                  # specular
    out += struct.pack("<4f", 0.0, 0.0, 0.0, 1.0)  # spec RGB + coeff

    # 4. mesh section (3 distinct organic ground decal patches)
    meshes = [
        _build_organic_patch_mesh("rp_rift_patch_a", "rp_rift_ground_mat", radius=3.4, phase=0.3, uv_rot=0.0),
        _build_organic_patch_mesh("rp_rift_patch_b", "rp_rift_ground_mat", radius=2.7, phase=1.9, uv_rot=1.2),
        _build_organic_patch_mesh("rp_rift_patch_c", "rp_rift_ground_mat", radius=2.2, phase=3.7, uv_rot=2.5),
    ]
    out += _pack_tag("mesh")
    out += struct.pack("<I", len(meshes))
    for m in meshes:
        out += m

    # 5. end tag
    out += _pack_tag("end")

    os.makedirs(os.path.dirname(dst_brf_path), exist_ok=True)
    with open(dst_brf_path, "wb") as f:
        f.write(out)

    # Self-verify exact Warband 1.174 6-byte 'rfver ' header and parse_brf integrity
    assert bytes(out).startswith(b"\x06\x00\x00\x00rfver "), (
        f"Invalid Warband rfver header in {dst_brf_path}: {bytes(out[:16])!r}"
    )
    assert bytes(out[:14]) == b"\x06\x00\x00\x00rfver \x01\x00\x00\x00", (
        f"Unexpected 14-byte rfver header in {dst_brf_path}: {bytes(out[:14])!r}"
    )
    assert b"\x05\x00\x00\x00rfver" not in out, f"Forbidden 5-byte rfver tag in {dst_brf_path}"
    parsed = ama.parse_brf(bytes(out), dst_brf_path)
    assert parsed["reached_end"], f"{dst_brf_path} did not reach 'end' cleanly"
    sec_summary = [(s["tag"], len(s.get("entries") or [])) for s in parsed["sections"]]
    print(f"[BRF] Wrote & verified {dst_brf_path} ({len(out)} bytes), rfver={parsed['rfver']}, sections={sec_summary}")


def register_in_module_ini(ini_path: str):
    with open(ini_path, "r", encoding="utf-8", errors="replace") as f:
        txt = f.read()
    if "load_mod_resource = rp_rift_ground" in txt:
        print(f"[INI] Already registered in {ini_path}")
        return
    anchor = "load_mod_resource = rp_sarranid_mars"
    assert anchor in txt, f"Anchor {anchor!r} not found in {ini_path}"
    txt = txt.replace(anchor, anchor + "\nload_mod_resource = rp_rift_ground", 1)
    with open(ini_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    print(f"[INI] Registered load_mod_resource = rp_rift_ground in {ini_path}")


if __name__ == "__main__":
    build_feathered_dds(
        "Merged_Mod_1174/Textures/rp_mars_ground.dds",
        "Merged_Mod_1174/Textures/rp_rift_ground_patch.dds",
        size=256,
    )
    build_brf("Merged_Mod_1174/Resource/rp_rift_ground.brf")
    register_in_module_ini("Merged_Mod_1174/module.ini")
