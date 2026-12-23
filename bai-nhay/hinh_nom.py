"""Hình nộm trong Blender: cùng khớp với nhân vật trong app, mỗi bài là một Action. Chạy trong Blender, xem lam-bai-nhay.ps1.
blender -b [hinh-nom.blend] -P hinh_nom.py -- <tệp blend> <tệp ra json> [<nguồn: json | fbx | bvh> <tên bài> <từ giây> <đến giây>]"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import khop as K  # noqa: E402

FPS = 30        # nhịp của tệp Blender
MOI = 2         # lấy một dáng sau mỗi 2 khung, tức 15 dáng một giây
sang_b = lambda v: Vector((v[0], -v[2], v[1]))              # trục của app sang trục của Blender
q_sang_b = lambda q: Quaternion((q[0], q[1], -q[3], q[2]))
q_ve_app = lambda q: np.array([q.w, q.x, q.z, -q.y])


def dung_hinh():
    """Dựng khung xương và thân hình nộm trong tệp trống."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    canh = bpy.context.scene
    canh.render.fps = FPS
    kx = bpy.data.objects.new("hinh_nom", bpy.data.armatures.new("hinh_nom"))
    canh.collection.objects.link(kx)
    bpy.context.view_layer.objects.active = kx
    bpy.ops.object.mode_set(mode="EDIT")
    dai = {"than": (0, 0.5, 0), "dau": (0, 0.45, 0), "tay_tren": (0, -0.14, 0), "tay_duoi": (0, -0.16, 0), "dui": (0, -0.18, 0), "cang": (0, -0.22, 0)}
    for ten, (cha, goc) in K.KHOP.items():
        x = kx.data.edit_bones.new(ten)
        x.head, x.tail = sang_b(goc), sang_b(np.array(goc) + dai[ten.split(".")[0]])
        if cha:
            x.parent = kx.data.edit_bones[cha]
    bpy.ops.object.mode_set(mode="OBJECT")
    kx.show_in_front = True
    mau = {}
    for ten, m in {"ao": (0.75, 0.3, 0.22, 1), "da": (0.95, 0.72, 0.55, 1), "quan": (0.12, 0.2, 0.4, 1), "toi": (0.05, 0.04, 0.04, 1)}.items():
        mau[ten] = bpy.data.materials.new(ten)
        mau[ten].diffuse_color = m

    def khoi(ten, xuong, cho, co, chat):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1, location=sang_b(cho))
        o = bpy.context.object
        o.name, o.scale = ten, (co[0], co[2], co[1])
        bpy.ops.object.shade_smooth()
        o.data.materials.append(mau[chat])
        o.parent, o.parent_type, o.parent_bone = kx, "BONE", xuong
        o.matrix_parent_inverse = (kx.matrix_world @ Matrix.Translation(kx.data.bones[xuong].tail_local - kx.data.bones[xuong].head_local) @ kx.data.bones[xuong].matrix_local).inverted()
    khoi("than", "than", (0, 0.64, 0), (0.19, 0.29, 0.16), "ao")
    khoi("dau", "dau", (0, 1.2, 0), (0.33, 0.3, 0.31), "da")
    khoi("toc", "dau", (0, 1.27, -0.05), (0.345, 0.27, 0.31), "toi")
    khoi("mui", "dau", (0, 1.15, 0.31), (0.03, 0.03, 0.03), "ao")
    for b, s in (("L", 1), ("R", -1)):
        khoi(f"mat.{b}", "dau", (0.11 * s, 1.2, 0.28), (0.035, 0.045, 0.03), "toi")
        khoi(f"canh_tay.{b}", f"tay_tren.{b}", (0.195 * s, 0.76, 0), (0.056, 0.105, 0.056), "ao")
        khoi(f"cang_tay.{b}", f"tay_duoi.{b}", (0.195 * s, 0.64, 0), (0.054, 0.1, 0.054), "ao")
        khoi(f"ban_tay.{b}", f"tay_duoi.{b}", (0.195 * s, 0.54, 0), (0.052, 0.058, 0.052), "da")
        khoi(f"dui.{b}", f"dui.{b}", (0.088 * s, 0.31, 0), (0.075, 0.13, 0.075), "quan")
        khoi(f"cang.{b}", f"cang.{b}", (0.088 * s, 0.16, 0), (0.072, 0.12, 0.072), "quan")
        khoi(f"giay.{b}", f"cang.{b}", (0.088 * s, 0.065, 0.035), (0.082, 0.062, 0.122), "toi")
    return kx


def chon_bai(kx, bai):
    ad = kx.animation_data or kx.animation_data_create()
    ad.action = bai
    if bai.slots:
        ad.action_slot = bai.slots[0]


def them_bai(kx, ten, khung):
    """khung: danh sách (giây, dáng); dáng thiếu khớp nào thì khớp đó đứng thẳng."""
    cu = bpy.data.actions.get(ten)
    if cu:
        bpy.data.actions.remove(cu)
    bai = bpy.data.actions.new(ten)
    bai.use_fake_user = True
    chon_bai(kx, bai)
    truoc = {}
    for giay, dang in khung:
        for k in K.KHOP:
            x = kx.pose.bones[k]
            x.rotation_mode = "QUATERNION"
            nghi = x.bone.matrix_local.to_quaternion()
            q = nghi.inverted() @ q_sang_b(dang.get(k, (1, 0, 0, 0))) @ nghi
            if k in truoc and truoc[k].dot(q) < 0:
                q.negate()
            x.rotation_quaternion = truoc[k] = q
            x.keyframe_insert("rotation_quaternion", frame=giay * FPS)
        x = kx.pose.bones["than"]
        x.location = x.bone.matrix_local.to_quaternion().inverted() @ sang_b(dang.get("doi", (0, 0, 0)))
        x.keyframe_insert("location", frame=giay * FPS)
    return bai


def xuat(kx, tep):
    """Ghi mọi bài ra JSON cho app. Mỗi dáng: dời thân (3 số) rồi quaternion x y z w của từng khớp, đơn vị phần nghìn."""
    ra = {"khop": list(K.KHOP), "nhip": FPS / MOI, "bai": {}}
    canh = bpy.context.scene
    for bai in sorted(bpy.data.actions, key=lambda b: b.name):
        chon_bai(kx, bai)
        dau, cuoi = bai.frame_range
        so, dang, truoc = round((cuoi - dau) / MOI), [], {}
        for i in range(so):  # dáng cuối trùng dáng đầu nên không ghi
            khung = dau + (cuoi - dau) * i / so
            canh.frame_set(int(khung), subframe=khung % 1)
            huong = {k: q_ve_app(kx.pose.bones[k].matrix.to_quaternion() @ kx.pose.bones[k].bone.matrix_local.to_quaternion().inverted()) for k in K.KHOP}
            t = kx.pose.bones["than"]
            d = t.matrix.translation - t.bone.matrix_local.translation
            hang = [d.x, d.z, -d.y]
            for k, (cha, _) in K.KHOP.items():
                q = huong[k] if cha is None else K.nhan(K.nguoc(huong[cha]), huong[k])
                if k in truoc and q @ truoc[k] < 0:
                    q = -q
                truoc[k] = q
                hang += [q[1], q[2], q[3], q[0]]
            dang.append([round(x * 1000) for x in hang])
        ra["bai"][bai.name] = {"dai": round((cuoi - dau) / FPS, 3), "dang": dang}
    dong = ",\n".join(f'  "{t}": {{"dai": {b["dai"]}, "dang": [\n' + ",\n".join("   " + json.dumps(d, separators=(",", ":")) for d in b["dang"]) + "\n  ]}" for t, b in ra["bai"].items())
    Path(tep).write_text(f'{{"khop": {json.dumps(ra["khop"])},\n "nhip": {ra["nhip"]:g},\n "bai": {{\n{dong}\n }}}}\n', encoding="utf-8", newline="\n")
    print("Đã ghi", ", ".join(f"{t} ({b['dai']} giây)" for t, b in ra["bai"].items()))


def luu(kx, tep):
    """Chỉ lưu hình nộm và các bài. Lưu kiểu thường thì Blender kèm cả ô duyệt tệp có tên tài khoản Windows, mà kho này công khai."""
    canh = bpy.context.scene
    canh.frame_start, canh.frame_end = 0, round(kx.animation_data.action.frame_range[1])
    canh.frame_set(0)
    bpy.data.libraries.write(tep, {canh, *bpy.data.actions}, compress=True)


# ---------------------------------------------------------------- khung xương lạ (Mixamo và các tệp BVH hay gặp)
TEN_XUONG = {
    "hong": ["upleg", "upperleg", "thigh", "hip"], "goi": ["leg", "lowerleg", "shin", "calf", "knee"], "co_chan": ["foot", "ankle"], "mui_chan": ["toebase", "toe", "ball"],
    "vai": ["arm", "upperarm", "uparm"], "khuyu": ["forearm", "lowerarm", "elbow", "lowarm"], "co_tay": ["hand", "wrist"],
}


def tim_xuong(kx):
    """Tìm xương theo tên, bỏ qua tiền tố kiểu mixamorig: và cách viết trái phải."""
    ra = {}
    for x in kx.pose.bones:
        t = x.name.split(":")[-1].lower().replace("_", "").replace("-", "").replace(" ", "").replace(".", "")
        ben = None
        for chu, b in (("left", "L"), ("right", "R")):
            if chu in t:
                ben, t = b, t.replace(chu, "")
        if ben is None and t[:1] in "lr" and any(t[1:] == n for ds in TEN_XUONG.values() for n in ds):
            ben, t = t[0].upper(), t[1:]
        if ben is None and t[-1:] in "lr" and any(t[:-1] == n for ds in TEN_XUONG.values() for n in ds):
            ben, t = t[-1].upper(), t[:-1]
        if ben:
            for k, ds in TEN_XUONG.items():
                if t in ds:
                    ra.setdefault(f"{k}.{ben}", x)
        elif t == "head":
            ra["dau"] = x
    thieu = [f"{k}.{b}" for k in TEN_XUONG if k != "mui_chan" for b in "LR" if f"{k}.{b}" not in ra] + ([] if "dau" in ra else ["dau"])
    if thieu:
        sys.exit("Không nhận ra các khớp: " + ", ".join(thieu) + "\nXương trong tệp: " + ", ".join(x.name for x in kx.pose.bones))
    return ra


def doc_khung_xuong(tep, tu, den):
    """Nhập FBX, BVH; trả về vị trí các điểm ở từng khung."""
    co = set(bpy.data.objects)
    bai_cu = set(bpy.data.actions)
    if tep.lower().endswith(".bvh"):
        bpy.ops.import_anim.bvh(filepath=tep, update_scene_fps=False, use_fps_scale=True)
        x = tim_xuong(bpy.context.object)
        cao = bpy.context.object.matrix_world.to_3x3() @ (x["dau"].bone.head_local - x["co_chan.L"].bone.head_local)
        if abs(cao.z) < abs(cao.y):  # tệp lấy trục Z làm chiều đứng (Blender xuất ra vậy) nên người đang nằm
            bpy.data.objects.remove(bpy.context.object, do_unlink=True)
            bpy.ops.import_anim.bvh(filepath=tep, update_scene_fps=False, use_fps_scale=True, axis_forward="Y", axis_up="Z")
    else:
        bpy.ops.import_scene.fbx(filepath=tep)
    moi = [o for o in bpy.data.objects if o not in co]
    kx = next((o for o in moi if o.type == "ARMATURE"), None)
    if not kx:
        sys.exit("Tệp này không có khung xương.")
    x, canh = tim_xuong(kx), bpy.context.scene
    dau, cuoi = kx.animation_data.action.frame_range
    dau, cuoi = dau + tu * FPS, min(cuoi, dau + den * FPS)
    diem = {}
    for f in range(int(dau), int(cuoi) + 1):
        canh.frame_set(f)
        bpy.context.view_layer.update()
        w = kx.matrix_world
        g = {k: w @ b.head for k, b in x.items() if k != "dau"}
        co_nguoi = max((g["hong.L"] - g["goi.L"]).length, 1e-6)
        xoay_dau = (w @ x["dau"].matrix).to_quaternion() @ (w @ x["dau"].bone.matrix_local).to_quaternion().inverted()
        goc_dau = w @ x["dau"].head
        for ten, lech in (("mui", (0, -0.3, -0.05)), ("tai.L", (0.2, 0, 0)), ("tai.R", (-0.2, 0, 0))):
            g[ten] = goc_dau + xoay_dau @ (Vector(lech) * co_nguoi)
        for b in "LR":
            g[f"got.{b}"] = g[f"co_chan.{b}"]
            if f"mui_chan.{b}" not in g:
                g[f"mui_chan.{b}"] = w @ x[f"co_chan.{b}"].tail
        g["bay"] = Vector((0, 0, min(g[f"{k}.{b}"].z for k in ("co_chan", "mui_chan") for b in "LR") / co_nguoi * 0.18))
        for k, v in g.items():
            diem.setdefault(k, []).append((v.x, v.z, -v.y))
    diem = {k: np.array(v) for k, v in diem.items()}
    diem["bay"][:, 1] = np.maximum(diem["bay"][:, 1] - np.percentile(diem["bay"][:, 1], 5) - 0.015, 0)
    # Người múa xoay đi đâu cũng quay lại nhìn thẳng: bỏ phần xoay chậm, giữ phần lắc người.
    ngang = diem["hong.L"] - diem["hong.R"]
    goc = np.unwrap(np.arctan2(-ngang[:, 2], ngang[:, 0]))
    goc = K.lam_muot(goc[:, None, None], FPS)[:, 0, 0]
    c, s = np.cos(goc), np.sin(goc)
    for k, v in diem.items():
        diem[k] = np.stack([v[:, 0] * c - v[:, 2] * s, v[:, 1], v[:, 0] * s + v[:, 2] * c], 1)
    for o in moi:
        bpy.data.objects.remove(o, do_unlink=True)
    for b in [b for b in bpy.data.actions if b not in bai_cu]:
        bpy.data.actions.remove(b)
    return diem


def main():
    tep_blend, tep_json, *nguon = sys.argv[sys.argv.index("--") + 1:]
    kx = bpy.data.objects.get("hinh_nom") or dung_hinh()
    if nguon:
        tep, ten, tu, den = nguon[0], nguon[1], float(nguon[2]), float(nguon[3])
        if tep.lower().endswith(".json"):
            d = json.loads(Path(tep).read_text(encoding="utf-8"))
            diem, fps, co_chan = {k: np.array(v) for k, v in d["diem"].items()}, d["fps"], d["co_chan"]
        else:
            diem, fps, co_chan = doc_khung_xuong(tep, tu, den), FPS, True
        khung = K.khep_vong(K.chuyen(diem, fps, co_chan), round(fps * 0.5))
        them_bai(kx, ten, [(i / fps, d) for i, d in enumerate(khung)][:: max(1, round(fps / 15))] + [((len(khung) - 1) / fps, khung[-1])])
    if not bpy.data.actions:
        sys.exit("Chưa có bài nào.")
    xuat(kx, tep_json)
    luu(kx, tep_blend)


if __name__ == "__main__":
    main()
