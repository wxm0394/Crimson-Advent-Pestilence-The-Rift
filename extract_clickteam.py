#!/usr/bin/env python3
"""
Headless Clickteam Install Creator (.exe) extractor & Red Planet 1.65 auditor.
Standard library only (plus read-only BRF inspection via patch_brf_variations.py).
"""
import argparse
import bz2
from collections import Counter, defaultdict
import os
import re
import shutil
import struct
import sys
import zlib


def find_pe_overlay(data):
    if data[:2] != b"MZ":
        raise ValueError("Not a PE executable")
    pe_off = struct.unpack_from("<I", data, 0x3C)[0]
    if data[pe_off:pe_off + 4] != b"PE\x00\x00":
        raise ValueError("Invalid PE header")
    num_sections = struct.unpack_from("<H", data, pe_off + 6)[0]
    opt_hdr_size = struct.unpack_from("<H", data, pe_off + 20)[0]
    sec_off = pe_off + 24 + opt_hdr_size
    max_end = 0
    for i in range(num_sections):
        s = sec_off + i * 40
        raw_size = struct.unpack_from("<I", data, s + 16)[0]
        raw_ptr = struct.unpack_from("<I", data, s + 20)[0]
        if raw_ptr + raw_size > max_end:
            max_end = raw_ptr + raw_size
    return max_end


def read_block(data, pos):
    """Read a Clickteam compressed block: u32 block_size (= 5 + comp_len), u32 usize, u8 method, data..."""
    block_size, usize, method = struct.unpack_from("<IIB", data, pos)
    comp_len = block_size - 5
    payload = data[pos + 9:pos + 9 + comp_len]
    next_pos = pos + 4 + block_size
    if method == 0:
        out = payload
    elif method == 1:
        out = zlib.decompress(payload)
    elif method == 2:
        out = bz2.decompress(payload)
    else:
        raise ValueError(f"Unknown method {method} at 0x{pos:x} (bs=0x{block_size:x}, us=0x{usize:x})")
    return out, next_pos


def parse_clickteam_exe(exe_path):
    with open(exe_path, "rb") as f:
        data = f.read()
    ov = find_pe_overlay(data)
    magic1, magic2, ver = struct.unpack_from("<4sIH", data, ov)
    if magic1 != b"wwgT":
        raise ValueError(f"Unexpected Clickteam magic: {magic1!r}")

    pos = ov + 10
    _settings, pos = read_block(data, pos)

    file_table = None
    data_start = None
    while pos + 12 <= len(data):
        tag = struct.unpack_from("<I", data, pos)[0]
        if tag == 0x00007f7f:
            data_start = pos + 12
            break
        bx, pos = read_block(data, pos + 4)
        if tag == 0x0001143a:
            file_table = bx

    if file_table is None or data_start is None:
        raise ValueError("Missing file table (0x1143a) or data section (0x7f7f)")

    num_entries = struct.unpack_from("<I", file_table, 0)[0]
    entries = []
    ft_pos = 4
    for i in range(num_entries):
        entry_size = struct.unpack_from("<I", file_table, ft_pos)[0]
        entry = file_table[ft_pos:ft_pos + entry_size]
        ft_pos += entry_size

        flags1 = struct.unpack_from("<I", entry, 4)[0]
        uncomp_size = struct.unpack_from("<I", entry, 0x18)[0]
        data_offset = struct.unpack_from("<I", entry, 0x1C)[0]
        comp_size = struct.unpack_from("<I", entry, 0x20)[0]

        if flags1 == 2:
            # Uninstaller / shortcut metadata entry
            raw_name = entry[0x28:].split(b"\x00", 1)[0].decode("latin-1", "replace")
            entries.append({
                "index": i,
                "flags1": flags1,
                "path": raw_name,
                "uncomp_size": uncomp_size,
                "data_offset": data_offset,
                "comp_size": comp_size,
                "is_file": False,
            })
        else:
            raw_name = entry[0x40:].split(b"\x00", 1)[0].decode("latin-1", "replace")
            entries.append({
                "index": i,
                "flags1": flags1,
                "path": raw_name,
                "uncomp_size": uncomp_size,
                "data_offset": data_offset,
                "comp_size": comp_size,
                "is_file": True,
            })

    return data, data_start, entries


def extract_clickteam(exe_path, out_dir):
    data, data_start, entries = parse_clickteam_exe(exe_path)
    file_entries = [e for e in entries if e["is_file"]]
    skipped_entries = [e for e in entries if not e["is_file"]]

    # Normalize paths and check if all share a single top-level directory
    norm_paths = []
    for e in file_entries:
        p = e["path"].replace("\\", "/").lstrip("/")
        norm_paths.append(p)

    # Strip redundant single outer wrapper directory if present
    top_dirs = set(p.split("/", 1)[0] for p in norm_paths if "/" in p)
    has_root_files = any("/" not in p for p in norm_paths)
    strip_prefix = ""
    if not has_root_files and len(top_dirs) == 1:
        strip_prefix = next(iter(top_dirs)) + "/"

    os.makedirs(out_dir, exist_ok=True)
    extracted = 0
    total_bytes = 0
    size_mismatches = []

    for e, norm_p in zip(file_entries, norm_paths):
        rel_p = norm_p[len(strip_prefix):] if strip_prefix else norm_p
        # Prevent path traversal
        rel_p = os.path.normpath(rel_p)
        if rel_p.startswith("..") or os.path.isabs(rel_p):
            raise ValueError(f"Unsafe path in archive: {rel_p}")

        dst = os.path.join(out_dir, rel_p)
        os.makedirs(os.path.dirname(dst), exist_ok=True)

        off = data_start + e["data_offset"]
        csize = e["comp_size"]
        usize = e["uncomp_size"]

        if csize == 0 and usize == 0:
            content = b""
        else:
            method = data[off]
            payload = data[off + 1:off + csize]
            if method == 0:
                content = payload
            elif method == 1:
                content = zlib.decompress(payload)
            elif method == 2:
                content = bz2.decompress(payload)
            else:
                raise ValueError(
                    f"Unknown compression method {method} for {rel_p} at 0x{off:x}"
                )

        if len(content) != usize:
            size_mismatches.append((rel_p, usize, len(content)))

        with open(dst, "wb") as wf:
            wf.write(content)
        extracted += 1
        total_bytes += len(content)

    print(f"=== Extraction Summary: {exe_path} -> {out_dir} ===")
    print(f"Total archive entries: {len(entries)} (files: {len(file_entries)}, skipped meta/uninstaller: {len(skipped_entries)})")
    for s in skipped_entries:
        print(f"  [SKIPPED] flags1={s['flags1']} path={s['path']!r}")
    if strip_prefix:
        print(f"Stripped outer prefix: {strip_prefix!r}")
    print(f"Extracted files: {extracted}, Total bytes: {total_bytes:,} ({total_bytes / (1024*1024):.2f} MiB)")
    print(f"Size mismatches: {len(size_mismatches)}")
    for m in size_mismatches[:10]:
        print(f"  MISMATCH: {m}")


def fmt_size(n):
    if n >= 1024 * 1024:
        return f"{n / (1024 * 1024):.2f} MiB ({n:,} B)"
    if n >= 1024:
        return f"{n / 1024:.1f} KiB ({n:,} B)"
    return f"{n} B"


def audit_red_planet(mod_dir="Red_Planet_1.65_Mod", merged_dir="Merged_Mod"):
    print("\n" + "=" * 72)
    print(f"AUDIT REPORT FOR {mod_dir}/")
    print("=" * 72)

    # 1. Directory tree overview
    print("\n--- 1. Directory Tree Overview ---")
    top_files = []
    subdirs = []
    grand_files = 0
    grand_bytes = 0
    for entry in sorted(os.listdir(mod_dir)):
        full = os.path.join(mod_dir, entry)
        if os.path.isdir(full):
            cnt = 0
            sz = 0
            for root, _, files in os.walk(full):
                for fn in files:
                    cnt += 1
                    sz += os.path.getsize(os.path.join(root, fn))
            subdirs.append((entry, cnt, sz))
            grand_files += cnt
            grand_bytes += sz
        else:
            sz = os.path.getsize(full)
            top_files.append((entry, sz))
            grand_files += 1
            grand_bytes += sz

    print(f"Grand total: {grand_files} files, {fmt_size(grand_bytes)}")
    print("Subdirectories:")
    for name, cnt, sz in subdirs:
        print(f"  {name}/: {cnt} files, {fmt_size(sz)}")
    print(f"Top-level files ({len(top_files)}):")
    for name, sz in top_files:
        print(f"  {name}: {fmt_size(sz)}")

    # 2. 20 load_mod_resource BRF check
    print("\n--- 2. module.ini load_mod_resource BRF Check ---")
    ini_path = os.path.join(mod_dir, "module.ini")
    mod_resources = []
    with open(ini_path, "r", encoding="utf-8", errors="replace") as f:
        for lineno, line in enumerate(f, 1):
            s = line.strip()
            m = re.match(r"^load_mod_resource\s*=\s*(\S+)", s)
            if m:
                mod_resources.append((lineno, m.group(1)))

    res_dir = os.path.join(mod_dir, "Resource")
    actual_brfs = sorted(fn for fn in os.listdir(res_dir) if fn.lower().endswith(".brf"))
    actual_brf_lower = {fn.lower(): fn for fn in actual_brfs}

    native_replacements = {
        "tree_meshes", "xtree_meshes", "grass_meshes", "plant_meshes",
        "object_bodies", "hair", "xtree_meshes_b", "tree_e_meshes",
        "xtree_meshes_c", "grass_meshes_b",
    }

    declared_lower = set()
    unique_brfs = []
    print(f"Total load_mod_resource declarations in module.ini: {len(mod_resources)}")
    for lineno, name in mod_resources:
        cat = "替换原版" if name in native_replacements else "独有"
        if cat == "独有":
            unique_brfs.append(name)
        key = (name + ".brf").lower()
        declared_lower.add(key)
        if key in actual_brf_lower:
            real_fn = actual_brf_lower[key]
            sz = os.path.getsize(os.path.join(res_dir, real_fn))
            status = f"EXISTS ({real_fn}, {fmt_size(sz)})"
        else:
            status = "MISSING"
        print(f"  L{lineno:3d} | {name:20s} | {cat:4s} | {status}")

    extra_brfs = [fn for fn in actual_brfs if fn.lower() not in declared_lower]
    other_res_files = sorted(fn for fn in os.listdir(res_dir) if not fn.lower().endswith(".brf"))
    print(f"Total .brf files in Resource/: {len(actual_brfs)}")
    print(f"Extra .brf files NOT in module.ini ({len(extra_brfs)}): {extra_brfs}")
    print(f"Non-.brf files in Resource/ ({len(other_res_files)}): {other_res_files}")

    # 3. Textures inventory & collision check
    print("\n--- 3. Textures Inventory & Collision Check ---")
    tex_dir = os.path.join(mod_dir, "Textures")
    rp_tex_files = sorted(os.listdir(tex_dir))
    rp_tex_total_sz = sum(os.path.getsize(os.path.join(tex_dir, fn)) for fn in rp_tex_files if os.path.isfile(os.path.join(tex_dir, fn)))
    ext_counts = Counter(os.path.splitext(fn)[1].lower() for fn in rp_tex_files)
    prefix_counts = Counter(fn.split("_", 1)[0].lower() if "_" in fn else os.path.splitext(fn)[0].lower() for fn in rp_tex_files)

    print(f"Total files in {tex_dir}/: {len(rp_tex_files)}, Total size: {fmt_size(rp_tex_total_sz)}")
    print(f"Extension distribution: {dict(ext_counts)}")
    print("Top 25 filename prefixes:")
    for pref, cnt in prefix_counts.most_common(25):
        print(f"  {pref}: {cnt}")

    merged_tex_dir = os.path.join(merged_dir, "Textures")
    if os.path.isdir(merged_tex_dir):
        mm_tex_files = sorted(os.listdir(merged_tex_dir))
        rp_set = set(rp_tex_files)
        mm_set = set(mm_tex_files)
        exact_overlap = sorted(rp_set & mm_set)

        rp_lower_map = {fn.lower(): fn for fn in rp_tex_files}
        mm_lower_map = {fn.lower(): fn for fn in mm_tex_files}
        ci_overlap_keys = sorted(set(rp_lower_map.keys()) & set(mm_lower_map.keys()))
        case_diff_only = [
            (rp_lower_map[k], mm_lower_map[k])
            for k in ci_overlap_keys
            if rp_lower_map[k] != mm_lower_map[k]
        ]

        print(f"Merged_Mod/Textures/ count: {len(mm_tex_files)}")
        print(f"Exact filename collisions: {len(exact_overlap)}")
        print(f"Case-insensitive filename collisions: {len(ci_overlap_keys)} (case-diff-only: {len(case_diff_only)})")
        if case_diff_only:
            print(f"  Case-diff-only pairs: {case_diff_only[:20]}")
        print(f"  Sample collisions (first 30): {exact_overlap[:30]}")

    # 4. Read-only Warband 1.174 >4 mesh variations check on the 10 unique BRFs
    print("\n--- 4. Unique BRFs Warband 1.174 Mesh Variation Check (Read-Only, Limit <= 4) ---")
    sys.path.insert(0, os.getcwd())
    from patch_brf_variations import parse_brf_sections, get_base_name

    total_violations = 0
    for name in unique_brfs:
        key = (name + ".brf").lower()
        if key not in actual_brf_lower:
            print(f"  [MISSING] {name}.brf")
            continue
        brf_path = os.path.join(res_dir, actual_brf_lower[key])
        with open(brf_path, "rb") as bf:
            bdata = bf.read()
        try:
            sections = parse_brf_sections(bdata)
        except Exception as e:
            print(f"  [PARSE ERROR] {actual_brf_lower[key]}: {e}")
            continue
        mesh_count = 0
        groups = defaultdict(list)
        for stag, _sstart, _send, sdata in sections:
            if stag == "mesh":
                _, entries = sdata
                mesh_count += len(entries)
                for mname, _flags, _mat, _es, _ee in entries:
                    groups[get_base_name(mname)].append(mname)
        bad = {b: ms for b, ms in groups.items() if len(ms) > 4}
        total_violations += len(bad)
        if bad:
            print(f"  [VIOLATION] {actual_brf_lower[key]} ({mesh_count} meshes): {len(bad)} groups >4 variations")
            for b, ms in sorted(bad.items(), key=lambda x: -len(x[1])):
                print(f"      {b}: {len(ms)} variations -> {ms[:8]}")
        else:
            print(f"  [CLEAN] {actual_brf_lower[key]} ({mesh_count} meshes, {len(groups)} base groups, max={max((len(v) for v in groups.values()), default=0)})")
    print(f"Total violation groups across {len(unique_brfs)} unique BRFs: {total_violations}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("exe", nargs="?", default="red_planet_1.65.exe")
    parser.add_argument("-o", "--output", default="Red_Planet_1.65_Mod")
    parser.add_argument("--audit-only", action="store_true")
    args = parser.parse_args()

    if not args.audit_only:
        extract_clickteam(args.exe, args.output)
    audit_red_planet(args.output)


if __name__ == "__main__":
    main()

