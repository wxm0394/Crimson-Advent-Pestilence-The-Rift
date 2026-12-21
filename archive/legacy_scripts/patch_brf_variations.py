#!/usr/bin/env python3
"""
Simplified BRF variation patcher for Warband 1.174.

Warband 1.174 enforces max 4 material variations per mesh.
This script patches BRF files to keep only the first 4 mesh variations
per base name, removing extra .N suffix entries.

BRF section format (from blender_warband_sco.py):
  rfver: u32 version
  texture: u32 count + entries
  shader: u32 count + entries
  material: u32 count + entries
  mesh: u32 count + entries (name, flags, mat, body_data)
  body: u32 count + entries
  skeleton: u32 count + entries
  skeleton_anim: u32 count + entries
  physics_material: u32 count + entries
  end: zero-length tag (padding)

We only filter the "mesh" section. All other sections are copied byte-for-byte.
"""
import sys
import os
import struct
import re
import shutil

sys.path.insert(0, '/home/wxm/Downloads')
from blender_warband_sco import _R, _skip_body_type

# Constants from blender_warband_sco.py line 32-33
BRF_WB_MODEL_FORMAT = 0x20000   # reserved_warband_model_format
BRF_WB_TANGENT_SPACE = 0x10000  # reserved_warband_tangent_space


def read_tag(r):
    """Read a tag string (u32 length + bytes). Returns string."""
    n = r.u32()
    if n == 0:
        return ""
    s = r.b[r.o:r.o + n].decode('utf-8', 'replace')
    r.o += n
    return s


def skip_mesh_body(r, flags):
    """Skip over mesh body data. Matches _parse_mesh_body exactly."""
    wb_fmt = bool(flags & BRF_WB_MODEL_FORMAT)
    tangent = bool(flags & BRF_WB_TANGENT_SPACE)

    pos_cnt = r.u32()
    r.skip(12 * pos_cnt)

    bone_count = r.u32()
    for _ in range(bone_count):
        r.skip(4)  # bone_id
        bc = r.u32()
        r.skip(8 * bc)

    extra_frames = r.u32()
    for _ in range(extra_frames):
        r.skip(4)  # time
        pc = r.u32()
        r.skip(12 * pc)
        nc = r.u32()
        r.skip(12 * nc)

    vtx_cnt = r.u32()
    if wb_fmt:
        stride = 4 + 4 + 12 + (13 if tangent else 0) + 8
    else:
        stride = 4 + 4 + 12 + 16
    r.skip(stride * vtx_cnt)

    tri_cnt = r.i32()
    r.skip(12 * tri_cnt)


def parse_brf_sections(data):
    """
    Parse BRF sections from binary data.
    Returns list of (tag_name, section_start_offset, section_end_offset, extra_data).
    For mesh sections, extra_data = (count_offset, mesh_entries) where
    mesh_entries = [(name, flags, mat, entry_start, entry_end)].
    """
    r = _R(data)
    size = len(data)
    sections = []

    while r.o < size:
        section_tag_start = r.o
        tag = read_tag(r)
        tag = tag.strip().lower()
        if tag == "":
            # Zero-length tag = end of file (padding)
            sections.append(("end", section_tag_start, r.o, None))
            break

        if tag == "rfver":
            r.skip(4)
            sections.append(("rfver", section_tag_start, r.o, None))

        elif tag == "texture":
            count = r.u32()
            for _ in range(count):
                read_tag(r)
                r.skip(4)
            sections.append(("texture", section_tag_start, r.o, None))

        elif tag == "shader":
            count = r.u32()
            for _ in range(count):
                read_tag(r)
                r.skip(8)
                read_tag(r)
                alt_count = r.u32()
                for _ in range(alt_count):
                    read_tag(r)
                entry_count = r.u32()
                r.skip(16 * entry_count)
            sections.append(("shader", section_tag_start, r.o, None))

        elif tag == "material":
            count = r.u32()
            for _ in range(count):
                read_tag(r)
                r.skip(4)
                read_tag(r)
                read_tag(r)
                read_tag(r)
                read_tag(r)
                read_tag(r)
                read_tag(r)
                r.skip(16)
            sections.append(("material", section_tag_start, r.o, None))

        elif tag == "mesh":
            count_offset = r.o
            count = r.u32()
            mesh_entries = []

            for _ in range(count):
                entry_start = r.o
                name = read_tag(r)
                flags = r.u32()
                mat = read_tag(r)
                skip_mesh_body(r, flags)
                entry_end = r.o
                mesh_entries.append((name, flags, mat, entry_start, entry_end))

            sections.append(("mesh", section_tag_start, r.o, (count_offset, mesh_entries)))

        elif tag == "body":
            count = r.u32()
            for _ in range(count):
                read_tag(r)
                _skip_body_type(r)
            sections.append(("body", section_tag_start, r.o, None))

        elif tag == "skeleton":
            count = r.u32()
            for _ in range(count):
                read_tag(r)  # mesh_name
                bone_count = r.u32()
                for _ in range(bone_count):
                    r.skip(4)   # parent_idx
                    read_tag(r) # bone_name
                    r.skip(4 + 36 + 12)  # flag_zero, matrix[9], x/z/y
            sections.append(("skeleton", section_tag_start, r.o, None))

        elif tag == "skeleton_anim":
            count = r.u32()
            for _ in range(count):
                read_tag(r)  # mesh_name
                frame_count = r.u32()
                for _ in range(frame_count):
                    r.skip(r.u32() * 20)  # frames * (idx + quaternion[4])
                r.skip(r.u32() * 16)      # root translation frames
            sections.append(("skeleton_anim", section_tag_start, r.o, None))

        elif tag == "physics_material":
            count = r.u32()
            for _ in range(count):
                read_tag(r)
                r.skip(8)
            sections.append(("physics_material", section_tag_start, r.o, None))

        elif tag == "end":
            sections.append(("end", section_tag_start, r.o, None))

        else:
            # Unknown section - skip remaining bytes
            remaining = size - r.o
            r.o = size
            sections.append(("unknown", section_tag_start, size, None))

    return sections


def get_base_name(mesh_name):
    """Extract base name from mesh name. 'fake_house_a.5' -> 'fake_house_a'"""
    m = re.match(r'^(.+)\.(\d+)$', mesh_name)
    if m:
        return m.group(1)
    return mesh_name


def patch_brf_file(input_path, output_path, keep_count=4):
    """
    Patch a BRF file to keep only the first K mesh variations per base name.
    Returns (total_meshes, kept_meshes, removed_meshes) or None on error.
    """
    try:
        with open(input_path, 'rb') as f:
            data = f.read()
    except Exception as e:
        print(f"  ERROR reading {input_path}: {e}")
        return None

    try:
        sections = parse_brf_sections(data)
    except Exception as e:
        print(f"  ERROR parsing {input_path}: {e}")
        return None

    # Find mesh section
    mesh_section = None
    for stag, sstart, send, sdata in sections:
        if stag == "mesh":
            mesh_section = (sstart, send, sdata)
            break

    if mesh_section is None:
        print(f"  WARNING: No mesh section in {input_path}, copying unchanged")
        shutil.copy2(input_path, output_path)
        return (0, 0, 0)

    count_offset, mesh_entries = mesh_section[2]
    total_meshes = len(mesh_entries)

    # Group by base name
    base_groups = {}
    for idx, (name, flags, mat, entry_start, entry_end) in enumerate(mesh_entries):
        base = get_base_name(name)
        if base not in base_groups:
            base_groups[base] = []
        base_groups[base].append(idx)

    # Determine which indices to keep
    keep_indices = set()
    for base, indices in base_groups.items():
        if len(indices) <= keep_count:
            keep_indices.update(indices)
        else:
            keep_indices.update(indices[:keep_count])

    kept_meshes = len(keep_indices)
    removed_meshes = total_meshes - kept_meshes

    if removed_meshes == 0:
        # No changes needed, copy original
        shutil.copy2(input_path, output_path)
        return (total_meshes, kept_meshes, 0)

    # Rebuild BRF
    output = bytearray()

    for stag, sstart, send, sdata in sections:
        if stag == "mesh":
            count_off, entries = sdata
            # Copy the "mesh" tag bytes + original count offset
            output.extend(data[sstart:count_off])
            # Write new count
            output.extend(struct.pack('<I', kept_meshes))
            # Write kept entries (copy their bytes from original)
            for idx, (name, flags, mat, entry_start, entry_end) in enumerate(entries):
                if idx in keep_indices:
                    output.extend(data[entry_start:entry_end])
        elif stag == "end":
            output.extend(data[sstart:send])
        else:
            output.extend(data[sstart:send])

    # Write output
    with open(output_path, 'wb') as f:
        f.write(output)

    return (total_meshes, kept_meshes, removed_meshes)


def main():
    MODULE_DIR = "Merged_Mod"
    MODULE_INI = os.path.join(MODULE_DIR, "module.ini")
    MODULE_RESOURCE = os.path.join(MODULE_DIR, "Resource")

    os.makedirs(MODULE_RESOURCE, exist_ok=True)

    # Read module.ini
    with open(MODULE_INI, 'r', encoding='utf-8', errors='replace') as f:
        lines = f.readlines()

    modified_brfs = []
    new_lines = []

    for line in lines:
        stripped = line.strip()
        # Match both "load_resource = name" and bare "name" lines
        m = re.match(r'^(load_resource)\s*=\s*(\S+)', stripped)
        bare = None
        if not m:
            # Bare name on its own line (also a load_resource entry)
            if re.match(r'^[a-zA-Z0-9_]+$', stripped) and '=' not in stripped:
                bare = stripped
        if m or bare:
            res_name = m.group(2) if m else bare
            # Check if Merged_Mod/Resource BRF exists
            brf_path = os.path.join(MODULE_RESOURCE, res_name + ".brf")

            if not os.path.exists(brf_path):
                new_lines.append(line)
                continue

            # Patch the BRF to cap variations at 4
            temp_output = os.path.join(MODULE_RESOURCE, f"_temp_{res_name}.brf")

            try:
                result = patch_brf_file(brf_path, temp_output, keep_count=4)
                if result is None:
                    new_lines.append(line)
                    if os.path.exists(temp_output):
                        os.remove(temp_output)
                    continue
                total, kept, removed = result
                if removed > 0:
                    print(f"[FOUND PROBLEM] {res_name}.brf: {total} meshes -> {kept} kept (removed {removed})")

                    # Change load_resource to load_mod_resource
                    if m:
                        indent = line[:line.find('load_resource')]
                        new_line = indent + f"load_mod_resource = {res_name}\n"
                    else:
                        new_line = f"load_mod_resource = {res_name}\n"
                    new_lines.append(new_line)
                    modified_brfs.append(res_name)

                    # Replace original with patched version
                    shutil.move(temp_output, brf_path)
                    continue
                else:
                    # No changes needed, remove temp file
                    if os.path.exists(temp_output):
                        os.remove(temp_output)
                    new_lines.append(line)
                    continue
            except Exception as e:
                print(f"[ERROR] {res_name}: {e}")
                new_lines.append(line)
                continue

        new_lines.append(line)

    # Write updated module.ini
    with open(MODULE_INI, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)

    print(f"\n=== Summary ===")
    print(f"Patched {len(modified_brfs)} BRF entries in {MODULE_INI}:")
    for name in modified_brfs:
        print(f"  - {name}.brf -> load_mod_resource")
    print(f"All patched BRFs in: {MODULE_RESOURCE}/")
    print(f"Note: No changes made to CommonRes/ or other mods!")


if __name__ == '__main__':
    main()
