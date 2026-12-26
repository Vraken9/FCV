import os
import sys
import glob
import time
import base64
import threading
import cv2
import numpy as np
from ultralytics import YOLO

try:
    from cv2_enumerate_cameras import enumerate_cameras
    HAS_CAMERA_ENUMERATOR = True
except ImportError:
    HAS_CAMERA_ENUMERATOR = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "model")
os.makedirs(MODEL_DIR, exist_ok=True)

RESOLUTION_PRESETS = {
    "480p": (640, 480),
    "720p": (1280, 720),
    "1080p": (1920, 1080),
}

# Palet warna terkurasi untuk jumlah kelas berapa pun (otomatis dipetakan per class_id)
DYNAMIC_PALETTE = [
    {"hex": "#f59e0b", "bgr": (11, 158, 245)},   # 0: Amber
    {"hex": "#10b981", "bgr": (129, 185, 16)},   # 1: Emerald
    {"hex": "#6366f1", "bgr": (241, 102, 99)},   # 2: Indigo
    {"hex": "#0ea5e9", "bgr": (233, 165, 14)},   # 3: Sky
    {"hex": "#f43f5e", "bgr": (94, 63, 244)},    # 4: Rose
    {"hex": "#8b5cf6", "bgr": (246, 92, 139)},   # 5: Violet
    {"hex": "#14b8a6", "bgr": (166, 184, 20)},   # 6: Teal
    {"hex": "#f97316", "bgr": (22, 115, 249)},   # 7: Orange
    {"hex": "#06b6d4", "bgr": (212, 182, 6)},    # 8: Cyan
    {"hex": "#84cc16", "bgr": (22, 204, 132)},   # 9: Lime
    {"hex": "#ec4899", "bgr": (153, 72, 236)},   # 10: Pink
    {"hex": "#3b82f6", "bgr": (246, 130, 59)},   # 11: Blue
]

NAMED_CLASS_OVERRIDES = {
    "pulpen": {"hex": "#6366f1", "bgr": (241, 102, 99)},
    "penggaris": {"hex": "#10b981", "bgr": (129, 185, 16)},
    "gunting": {"hex": "#f59e0b", "bgr": (11, 158, 245)},
}


def format_class_label(raw_name):
    text = str(raw_name).replace("_", " ").strip()
    if not text:
        return "Objek"
    return text[0].upper() + text[1:]


def get_style_for_class(cls_id, raw_name):
    key = str(raw_name).strip().lower()
    if key in NAMED_CLASS_OVERRIDES:
        c = NAMED_CLASS_OVERRIDES[key]
    else:
        c = DYNAMIC_PALETTE[int(cls_id) % len(DYNAMIC_PALETTE)]
    return {
        "id": int(cls_id),
        "name": str(raw_name),
        "label": format_class_label(raw_name),
        "hex": c["hex"],
        "bgr": c["bgr"],
    }


def list_available_models():
    """
    Memindai seluruh file model YOLO (*.pt) di dalam folder model/.
    Jika best.pt tersedia maka diletakkan paling atas, diikuti file .pt lainnya secara alfabetis.
    """
    os.makedirs(MODEL_DIR, exist_ok=True)
    pt_files = []
    for entry in os.listdir(MODEL_DIR):
        if entry.lower().endswith(".pt"):
            full_path = os.path.join(MODEL_DIR, entry)
            if os.path.isfile(full_path):
                size_mb = round(os.path.getsize(full_path) / (1024 * 1024), 2)
                pt_files.append({
                    "filename": entry,
                    "size_mb": size_mb,
                })

    pt_files.sort(key=lambda m: (0 if m["filename"].lower() == "best.pt" else 1, m["filename"].lower()))
    return pt_files


def _backend_name_to_cv2(backend_str):
    if backend_str == "msmf":
        return getattr(cv2, "CAP_MSMF", cv2.CAP_ANY)
    if backend_str == "dshow":
        return getattr(cv2, "CAP_DSHOW", cv2.CAP_ANY)
    if backend_str == "avfoundation":
        return getattr(cv2, "CAP_AVFOUNDATION", cv2.CAP_ANY)
    if backend_str == "v4l2":
        return getattr(cv2, "CAP_V4L2", cv2.CAP_ANY)
    return cv2.CAP_ANY


def list_available_cameras():
    """
    Memindai perangkat kamera lintas sistem operasi (Windows, macOS, Linux)
    dan otomatis memprioritaskan kamera eksternal Camo Studio bila terdeteksi.
    """
    cameras = []
    seen_names = set()
    platform = sys.platform

    if platform.startswith("win"):
        if HAS_CAMERA_ENUMERATOR:
            for backend_name, cv_backend, suffix in [
                ("msmf", getattr(cv2, "CAP_MSMF", cv2.CAP_ANY), "Windows Media"),
                ("dshow", getattr(cv2, "CAP_DSHOW", cv2.CAP_ANY), "DirectShow"),
            ]:
                try:
                    for cam in enumerate_cameras(cv_backend):
                        raw_name = (cam.name or f"Camera {cam.index}").strip()
                        if backend_name == "dshow" and raw_name.lower() in seen_names:
                            continue
                        is_camo = "camo" in raw_name.lower()
                        cameras.append({
                            "id": f"{backend_name}:{int(cam.index)}",
                            "index": int(cam.index),
                            "backend": backend_name,
                            "name": raw_name,
                            "label": (
                                f"{raw_name} — Kamera Eksternal"
                                if is_camo
                                else f"{raw_name} ({suffix})"
                            ),
                            "is_camo": is_camo,
                            "recommended": is_camo,
                        })
                        seen_names.add(raw_name.lower())
                except Exception as e:
                    print(f"[CameraManager] {backend_name} enumeration warning: {e}")

    elif platform == "darwin":
        # macOS (AVFoundation)
        av_backend = getattr(cv2, "CAP_AVFOUNDATION", cv2.CAP_ANY)
        if HAS_CAMERA_ENUMERATOR:
            try:
                for cam in enumerate_cameras(av_backend):
                    raw_name = (cam.name or f"Camera {cam.index}").strip()
                    is_camo = any(k in raw_name.lower() for k in ("camo", "iphone", "continuity"))
                    cameras.append({
                        "id": f"avfoundation:{int(cam.index)}",
                        "index": int(cam.index),
                        "backend": "avfoundation",
                        "name": raw_name,
                        "label": f"{raw_name} — Eksternal" if is_camo else raw_name,
                        "is_camo": is_camo,
                        "recommended": is_camo,
                    })
            except Exception:
                pass

    else:
        # Linux (Video4Linux2)
        v4l_backend = getattr(cv2, "CAP_V4L2", cv2.CAP_ANY)
        if HAS_CAMERA_ENUMERATOR:
            try:
                for cam in enumerate_cameras(v4l_backend):
                    raw_name = (cam.name or f"Video {cam.index}").strip()
                    is_camo = "camo" in raw_name.lower()
                    cameras.append({
                        "id": f"v4l2:{int(cam.index)}",
                        "index": int(cam.index),
                        "backend": "v4l2",
                        "name": raw_name,
                        "label": raw_name,
                        "is_camo": is_camo,
                        "recommended": is_camo,
                    })
            except Exception:
                pass
        else:
            # Fallback baca langsung dari sysfs Linux tanpa library tambahan
            for dev_name_file in sorted(glob.glob("/sys/class/video4linux/video*/name")):
                try:
                    dev_dir = os.path.dirname(dev_name_file)
                    idx = int(os.path.basename(dev_dir).replace("video", ""))
                    with open(dev_name_file, "r", encoding="utf-8") as fh:
                        raw_name = fh.read().strip() or f"Camera {idx}"
                    if raw_name.lower() in seen_names:
                        continue
                    is_camo = "camo" in raw_name.lower()
                    cameras.append({
                        "id": f"v4l2:{idx}",
                        "index": idx,
                        "backend": "v4l2",
                        "name": raw_name,
                        "label": raw_name,
                        "is_camo": is_camo,
                        "recommended": is_camo,
                    })
                    seen_names.add(raw_name.lower())
                except Exception:
                    continue

    # Fallback universal apabila enumerator tidak menemukan daftar nama kamera
    if not cameras:
        default_backend = (
            "msmf" if platform.startswith("win")
            else "avfoundation" if platform == "darwin"
            else "v4l2"
        )
        for idx in range(3):
            cameras.append({
                "id": f"{default_backend}:{idx}",
                "index": idx,
                "backend": default_backend,
                "name": f"Kamera #{idx}",
                "label": f"Kamera Perangkat #{idx}",
                "is_camo": False,
                "recommended": idx == 0,
            })

    cameras.sort(
        key=lambda c: (
            0 if c["is_camo"] else 1,
            0 if c["backend"] in ("msmf", "avfoundation", "v4l2") else 1,
            c["index"],
        )
    )
    return cameras


def draw_modern_detections(image, detections, style_lookup=None):
    """
    Menggambar bounding box proporsional dan kontras tinggi untuk resolusi 480p hingga 4K,
    mendukung kelas objek dinamis dari model .pt mana pun.
    """
    if not detections:
        return image

    annotated = image.copy()
    h, w = annotated.shape[:2]
    scale = max(w, h) / 1000.0
    box_thickness = max(2, int(round(2.2 * scale)))
    corner_thickness = max(3, int(round(3.6 * scale)))
    font_scale = max(0.52, min(1.15, 0.62 * scale))
    font_thickness = max(1, int(round(1.7 * scale)))

    overlay = annotated.copy()

    def resolve_style(det):
        cls_id = det.get("class_id", 0)
        cls_name = det.get("class", "Objek")
        if style_lookup and cls_name in style_lookup:
            return style_lookup[cls_name]
        return get_style_for_class(cls_id, cls_name)

    for det in detections:
        x1, y1, x2, y2 = [int(round(v)) for v in det["box"]]
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(w - 1, x2), min(h - 1, y2)
        style = resolve_style(det)
        cv2.rectangle(overlay, (x1, y1), (x2, y2), style["bgr"], -1)

    cv2.addWeighted(overlay, 0.08, annotated, 0.92, 0, annotated)

    for det in detections:
        x1, y1, x2, y2 = [int(round(v)) for v in det["box"]]
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(w - 1, x2), min(h - 1, y2)

        style = resolve_style(det)
        color = style["bgr"]

        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, box_thickness, cv2.LINE_AA)

        bw, bh = max(1, x2 - x1), max(1, y2 - y1)
        clen = max(10, min(28, int(min(bw, bh) * 0.22)))
        cv2.line(annotated, (x1, y1), (x1 + clen, y1), color, corner_thickness, cv2.LINE_AA)
        cv2.line(annotated, (x1, y1), (x1, y1 + clen), color, corner_thickness, cv2.LINE_AA)
        cv2.line(annotated, (x2, y1), (x2 - clen, y1), color, corner_thickness, cv2.LINE_AA)
        cv2.line(annotated, (x2, y1), (x2, y1 + clen), color, corner_thickness, cv2.LINE_AA)
        cv2.line(annotated, (x1, y2), (x1 + clen, y2), color, corner_thickness, cv2.LINE_AA)
        cv2.line(annotated, (x1, y2), (x1, y2 - clen), color, corner_thickness, cv2.LINE_AA)
        cv2.line(annotated, (x2, y2), (x2 - clen, y2), color, corner_thickness, cv2.LINE_AA)
        cv2.line(annotated, (x2, y2), (x2, y2 - clen), color, corner_thickness, cv2.LINE_AA)

        conf_pct = int(round(det["confidence"] * 100))
        label_text = f"{style['label']}  {conf_pct}%"

        (tw, th), _ = cv2.getTextSize(
            label_text, cv2.FONT_HERSHEY_DUPLEX, font_scale, font_thickness
        )
        pad_x = max(8, int(round(9 * scale)))
        pad_y = max(6, int(round(7 * scale)))
        pill_h = th + pad_y * 2
        pill_w = tw + pad_x * 2

        pill_y1 = y1 - pill_h - 4
        if pill_y1 < 0:
            pill_y1 = y1 + 4
        pill_y2 = min(h - 1, pill_y1 + pill_h)
        pill_x1 = x1
        pill_x2 = min(w - 1, pill_x1 + pill_w)

        pill_roi = annotated[pill_y1:pill_y2, pill_x1:pill_x2]
        if pill_roi.size > 0:
            dark_bg = np.full_like(pill_roi, (18, 18, 22))
            cv2.addWeighted(dark_bg, 0.84, pill_roi, 0.16, 0, pill_roi)
            annotated[pill_y1:pill_y2, pill_x1:pill_x2] = pill_roi

        cv2.rectangle(annotated, (pill_x1, pill_y1), (pill_x2, pill_y2), color, 1, cv2.LINE_AA)
        accent_w = max(4, int(round(4.5 * scale)))
        cv2.rectangle(
            annotated,
            (pill_x1, pill_y1),
            (min(pill_x2, pill_x1 + accent_w), pill_y2),
            color,
            -1,
        )

        text_x = pill_x1 + pad_x + 2
        text_y = pill_y1 + pad_y + th - 1
        cv2.putText(
            annotated,
            label_text,
            (text_x, text_y),
            cv2.FONT_HERSHEY_DUPLEX,
            font_scale,
            (250, 250, 252),
            font_thickness,
            cv2.LINE_AA,
        )

    return annotated


class CameraDetectionEngine:
    """
    Engine terpusat lintas-OS dengan dukungan Plug-and-Play model YOLO (*.pt).
    Otomatis mendeteksi daftar kelas (model.names) dari file .pt mana pun yang dimasukkan
    pengguna ke dalam folder model/.
    """

    def __init__(self):
        self.model = None
        self.model_filename = None
        self.model_path = None
        self.model_error = None
        self.model_lock = threading.Lock()
        self.state_lock = threading.Lock()
        self.frame_cond = threading.Condition()

        self.available_models = []
        self.class_catalog = []
        self.style_lookup = {}

        # Muat otomatis file .pt pertama di folder model/ (prioritas best.pt)
        self.reload_models()

        cameras = list_available_cameras()
        default_cam = cameras[0] if cameras else {
            "id": "msmf:0",
            "index": 0,
            "backend": "msmf",
            "name": "Default Camera",
            "label": "Default Camera",
            "is_camo": False,
        }

        self.camera_list_cache = cameras
        self.camera_id = default_cam["id"]
        self.camera_name = default_cam["name"]
        self.is_camo = default_cam.get("is_camo", False)
        self.resolution_key = "720p"
        self.conf_threshold = 0.45
        self.mirror = False

        self.running = False
        self.reopen_requested = False
        self.worker_thread = None
        self.active_clients = 0
        self.last_client_seen = 0.0

        self.frame_seq = 0
        self.latest_jpeg = None
        self.latest_annotated_bgr = None
        self.latest_raw_bgr = None
        self.actual_width = 0
        self.actual_height = 0
        self.fps = 0.0
        self.inference_ms = 0.0
        self.stream_status = "idle"
        self.stream_error = None
        self.latest_detections = []
        self.latest_counts = self._empty_counts()

    def _empty_counts(self):
        return {c["name"]: 0 for c in self.class_catalog}

    def reload_models(self, preferred_filename=None):
        """
        Memindai ulang folder model/ dan memuat model .pt yang dipilih (atau default pertama).
        Aman dijalankan walaupun folder model/ masih kosong.
        """
        models = list_available_models()
        self.available_models = models

        if not models:
            with self.model_lock:
                self.model = None
                self.model_filename = None
                self.model_path = None
                self.class_catalog = []
                self.style_lookup = {}
                self.model_error = (
                    "Belum ada file model (.pt) di dalam folder 'model/'. "
                    "Silakan masukkan file model YOLO (.pt) Anda ke folder 'model/'."
                )
            with self.state_lock:
                self.latest_counts = {}
                self.latest_detections = []
            print(f"[CameraManager] Info: {self.model_error}")
            return self.get_model_info()

        target = preferred_filename or self.model_filename
        filenames = [m["filename"] for m in models]
        chosen = target if target in filenames else models[0]["filename"]

        if chosen != self.model_filename or self.model is None:
            self.select_model(chosen)

        return self.get_model_info()

    def select_model(self, filename):
        safe_name = os.path.basename(filename)
        candidate_path = os.path.join(MODEL_DIR, safe_name)
        if not os.path.isfile(candidate_path):
            raise FileNotFoundError(f"File model '{safe_name}' tidak ditemukan di folder model/.")

        with self.model_lock:
            loaded = YOLO(candidate_path)
            raw_names = loaded.names or {}
            if isinstance(raw_names, list):
                items = list(enumerate(raw_names))
            else:
                items = sorted(raw_names.items(), key=lambda kv: int(kv[0]))

            catalog = []
            lookup = {}
            for cls_id, cls_name in items:
                st = get_style_for_class(cls_id, cls_name)
                catalog.append(st)
                lookup[str(cls_name)] = st

            self.model = loaded
            self.model_filename = safe_name
            self.model_path = candidate_path
            self.model_error = None
            self.class_catalog = catalog
            self.style_lookup = lookup

        self.available_models = list_available_models()
        with self.state_lock:
            self.latest_counts = self._empty_counts()
            self.latest_detections = []

        print(f"[CameraManager] Model aktif: {safe_name} -> {[c['name'] for c in catalog]}")
        return self.get_model_info()

    def get_model_info(self):
        return {
            "loaded": self.model is not None,
            "active_model": self.model_filename,
            "error": self.model_error,
            "available_models": self.available_models,
            "classes": [
                {
                    "id": c["id"],
                    "name": c["name"],
                    "label": c["label"],
                    "hex": c["hex"],
                }
                for c in self.class_catalog
            ],
        }

    def extract_detections(self, results):
        detections = []
        counts = self._empty_counts()

        for result in results:
            for box in result.boxes:
                coords = [round(x, 2) for x in box.xyxy[0].tolist()]
                conf = round(float(box.conf[0]), 4)
                cls_id = int(box.cls[0])
                names_map = self.model.names if self.model is not None else {}
                if isinstance(names_map, dict):
                    class_name = str(names_map.get(cls_id, cls_id))
                elif isinstance(names_map, list) and 0 <= cls_id < len(names_map):
                    class_name = str(names_map[cls_id])
                else:
                    class_name = str(cls_id)

                style = self.style_lookup.get(class_name) or get_style_for_class(cls_id, class_name)

                detections.append({
                    "box": coords,
                    "class": class_name,
                    "label": style["label"],
                    "class_id": cls_id,
                    "hex": style["hex"],
                    "confidence": conf,
                })
                counts[class_name] = counts.get(class_name, 0) + 1

        detections.sort(key=lambda d: d["confidence"], reverse=True)
        return detections, counts

    def predict_image_bgr(self, img_bgr, conf=0.45):
        if self.model is None:
            self.reload_models()
        if self.model is None:
            raise RuntimeError(
                self.model_error
                or "Belum ada file model (.pt) di folder 'model/'. Masukkan model Anda terlebih dahulu."
            )

        conf = max(0.10, min(0.95, float(conf)))
        t0 = time.perf_counter()
        with self.model_lock:
            results = self.model(img_bgr, imgsz=640, conf=conf, verbose=False)
            detections, counts = self.extract_detections(results)
            lookup_snapshot = dict(self.style_lookup)
        infer_ms = round((time.perf_counter() - t0) * 1000.0, 1)

        annotated = draw_modern_detections(img_bgr, detections, lookup_snapshot)
        ok, buffer = cv2.imencode(".jpg", annotated, [int(cv2.IMWRITE_JPEG_QUALITY), 92])
        if not ok:
            raise RuntimeError("Gagal mengenkode gambar hasil deteksi.")

        img_base64 = base64.b64encode(buffer).decode("utf-8")
        h, w = img_bgr.shape[:2]

        return {
            "detections": detections,
            "counts": counts,
            "total": len(detections),
            "inference_ms": infer_ms,
            "resolution": f"{w}x{h}",
            "conf_threshold": conf,
            "model": self.get_model_info(),
            "image": f"data:image/jpeg;base64,{img_base64}",
        }

    def refresh_cameras(self):
        cams = list_available_cameras()
        with self.state_lock:
            self.camera_list_cache = cams
            known_ids = {c["id"] for c in cams}
            if self.camera_id not in known_ids and cams:
                self.camera_id = cams[0]["id"]
                self.camera_name = cams[0]["name"]
                self.is_camo = cams[0].get("is_camo", False)
        return cams

    def configure(self, camera_id=None, resolution=None, conf=None, mirror=None, auto_start=False):
        reopen = False
        with self.state_lock:
            if camera_id is not None and camera_id != self.camera_id:
                self.camera_id = camera_id
                matched = next((c for c in self.camera_list_cache if c["id"] == camera_id), None)
                if matched:
                    self.camera_name = matched["name"]
                    self.is_camo = matched.get("is_camo", False)
                else:
                    self.camera_name = camera_id
                    self.is_camo = "camo" in camera_id.lower()
                reopen = True

            if resolution is not None and resolution in RESOLUTION_PRESETS:
                if resolution != self.resolution_key:
                    self.resolution_key = resolution
                    reopen = True

            if conf is not None:
                self.conf_threshold = max(0.10, min(0.95, float(conf)))

            if mirror is not None:
                self.mirror = bool(mirror)

            if reopen and self.running:
                self.reopen_requested = True
                self.stream_status = "connecting"

        if auto_start:
            self.start_stream()

        return self.get_stats()

    def start_stream(self):
        with self.state_lock:
            self.last_client_seen = time.time()
            if self.running and self.worker_thread and self.worker_thread.is_alive():
                return
            self.running = True
            self.stream_status = "connecting"
            self.stream_error = None
            self.worker_thread = threading.Thread(target=self._capture_loop, daemon=True)
            self.worker_thread.start()

    def stop_stream(self):
        with self.state_lock:
            self.running = False
            self.stream_status = "idle"
            self.fps = 0.0
            self.latest_detections = []
            self.latest_counts = self._empty_counts()
        with self.frame_cond:
            self.frame_cond.notify_all()

    def _parse_camera_id(self, cam_id):
        try:
            backend_str, idx_str = cam_id.split(":", 1)
            idx = int(idx_str)
            return idx, _backend_name_to_cv2(backend_str), backend_str
        except Exception:
            return 0, cv2.CAP_ANY, "any"

    def _find_index_by_name(self, backend, expected_name):
        if not HAS_CAMERA_ENUMERATOR or not expected_name:
            return None
        target = expected_name.strip().lower()
        try:
            for cam in enumerate_cameras(backend):
                if (cam.name or "").strip().lower() == target:
                    return int(cam.index)
        except Exception:
            pass
        return None

    def _open_capture(self, cam_id, res_key):
        idx, primary_backend, _ = self._parse_camera_id(cam_id)
        target_w, target_h = RESOLUTION_PRESETS.get(res_key, (1280, 720))

        with self.state_lock:
            matched = next((c for c in self.camera_list_cache if c["id"] == cam_id), None)
        expected_name = matched["name"] if matched else None

        # Susun pasangan (backend, index) secara akurat agar kamera tidak tertukar saat fallback
        attempts = [(primary_backend, idx)]
        if sys.platform.startswith("win"):
            alt = cv2.CAP_DSHOW if primary_backend == getattr(cv2, "CAP_MSMF", -1) else getattr(cv2, "CAP_MSMF", cv2.CAP_ANY)
            alt_idx = self._find_index_by_name(alt, expected_name)
            if alt_idx is not None:
                attempts.append((alt, alt_idx))
            elif not expected_name:
                attempts.append((alt, idx))

        for backend, dev_idx in attempts:
            try:
                cap = cv2.VideoCapture(dev_idx, backend)
            except Exception:
                cap = cv2.VideoCapture(dev_idx)

            if not cap.isOpened():
                cap.release()
                continue

            try:
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                if sys.platform.startswith("win") or sys.platform.startswith("linux"):
                    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, target_w)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, target_h)
            except Exception:
                pass

            # Beri hingga 3 kali percobaan baca untuk kamera virtual (mis. Camo) yang baru bangun
            for _ in range(3):
                ok, test_frame = cap.read()
                if ok and test_frame is not None and test_frame.size > 0:
                    return cap, test_frame
                time.sleep(0.03)

            cap.release()

        return None, None

    def _capture_loop(self):
        cap = None
        ema_fps = 0.0
        prev_time = time.perf_counter()

        try:
            while True:
                with self.state_lock:
                    if not self.running:
                        break
                    if self.active_clients <= 0 and (time.time() - self.last_client_seen) > 20.0:
                        self.running = False
                        self.stream_status = "idle"
                        self.fps = 0.0
                        break

                    need_reopen = (cap is None) or self.reopen_requested
                    cam_id = self.camera_id
                    res_key = self.resolution_key
                    conf = self.conf_threshold
                    mirror = self.mirror
                    if need_reopen:
                        self.reopen_requested = False
                        self.stream_status = "connecting"
                        self.stream_error = None

                if need_reopen:
                    if cap is not None:
                        try:
                            cap.release()
                        except Exception:
                            pass
                        cap = None

                    cap, first_frame = self._open_capture(cam_id, res_key)
                    if cap is None:
                        with self.state_lock:
                            self.stream_status = "error"
                            self.stream_error = (
                                f"Tidak dapat membuka kamera '{self.camera_name}'. "
                                "Pastikan kamera / Camo Studio aktif dan tidak dikunci aplikasi lain."
                            )
                            self.fps = 0.0
                        time.sleep(1.0)
                        continue
                    prev_time = time.perf_counter()
                    frame = first_frame
                else:
                    ok, frame = cap.read()
                    if not ok or frame is None:
                        with self.state_lock:
                            self.stream_status = "error"
                            self.stream_error = "Stream kamera terputus. Mencoba menghubungkan ulang..."
                        if cap is not None:
                            cap.release()
                            cap = None
                        time.sleep(0.5)
                        continue

                if mirror:
                    frame = cv2.flip(frame, 1)

                h, w = frame.shape[:2]

                t_infer0 = time.perf_counter()
                with self.model_lock:
                    if self.model is not None:
                        results = self.model(frame, imgsz=480, conf=conf, verbose=False)
                        detections, counts = self.extract_detections(results)
                        lookup_snapshot = dict(self.style_lookup)
                    else:
                        detections, counts = [], self._empty_counts()
                        lookup_snapshot = {}
                infer_ms = (time.perf_counter() - t_infer0) * 1000.0

                annotated = draw_modern_detections(frame, detections, lookup_snapshot)
                ok_jpg, buffer = cv2.imencode(
                    ".jpg", annotated, [int(cv2.IMWRITE_JPEG_QUALITY), 84]
                )
                if not ok_jpg:
                    continue

                now = time.perf_counter()
                dt = max(1e-4, now - prev_time)
                prev_time = now
                inst_fps = 1.0 / dt
                ema_fps = inst_fps if ema_fps == 0.0 else (0.82 * ema_fps + 0.18 * inst_fps)

                jpeg_bytes = buffer.tobytes()

                with self.state_lock:
                    self.latest_raw_bgr = frame
                    self.latest_annotated_bgr = annotated
                    self.latest_jpeg = jpeg_bytes
                    self.actual_width = w
                    self.actual_height = h
                    self.fps = round(ema_fps, 1)
                    self.inference_ms = round(infer_ms, 1)
                    self.latest_detections = detections
                    self.latest_counts = counts
                    self.stream_status = "streaming"
                    self.stream_error = None

                with self.frame_cond:
                    self.frame_seq += 1
                    self.frame_cond.notify_all()

        finally:
            if cap is not None:
                try:
                    cap.release()
                except Exception:
                    pass
            with self.frame_cond:
                self.frame_cond.notify_all()

    def mjpeg_generator(self):
        self.start_stream()
        with self.state_lock:
            self.active_clients += 1
            self.last_client_seen = time.time()

        last_sent_seq = -1
        try:
            while True:
                with self.frame_cond:
                    if not self.running:
                        break
                    if self.frame_seq == last_sent_seq:
                        self.frame_cond.wait(timeout=1.0)
                    seq = self.frame_seq
                    jpeg = self.latest_jpeg

                with self.state_lock:
                    if not self.running:
                        break
                    self.last_client_seen = time.time()

                if jpeg is not None and seq != last_sent_seq:
                    last_sent_seq = seq
                    yield (
                        b"--frame\r\n"
                        b"Content-Type: image/jpeg\r\n\r\n" + jpeg + b"\r\n"
                    )
        finally:
            with self.state_lock:
                self.active_clients = max(0, self.active_clients - 1)
                self.last_client_seen = time.time()

    def capture_single_frame_prediction(self, camera_id=None, conf=None):
        use_conf = self.conf_threshold if conf is None else float(conf)

        with self.state_lock:
            is_live = (
                self.running
                and self.stream_status == "streaming"
                and self.latest_raw_bgr is not None
                and (camera_id is None or camera_id == self.camera_id)
            )
            raw_copy = self.latest_raw_bgr.copy() if is_live else None
            target_cam = camera_id or self.camera_id
            res_key = self.resolution_key

        if raw_copy is not None:
            return self.predict_image_bgr(raw_copy, conf=use_conf)

        cap, first_frame = self._open_capture(target_cam, res_key)
        if cap is None or first_frame is None:
            raise RuntimeError(
                "Gagal mengambil foto dari kamera. Pastikan kamera / Camo Studio sudah terbuka."
            )
        try:
            frame = first_frame
            for _ in range(3):
                ok, nxt = cap.read()
                if ok and nxt is not None:
                    frame = nxt
        finally:
            cap.release()

        return self.predict_image_bgr(frame, conf=use_conf)

    def get_stats(self):
        model_info = self.get_model_info()
        with self.state_lock:
            return {
                "running": self.running,
                "status": self.stream_status,
                "error": self.stream_error,
                "camera_id": self.camera_id,
                "camera_name": self.camera_name,
                "is_camo": self.is_camo,
                "resolution_preset": self.resolution_key,
                "actual_resolution": (
                    f"{self.actual_width}x{self.actual_height}"
                    if self.actual_width and self.actual_height
                    else "-"
                ),
                "width": self.actual_width,
                "height": self.actual_height,
                "fps": self.fps,
                "inference_ms": self.inference_ms,
                "conf_threshold": self.conf_threshold,
                "mirror": self.mirror,
                "counts": dict(self.latest_counts),
                "total": len(self.latest_detections),
                "detections": list(self.latest_detections),
                "model_loaded": model_info["loaded"],
                "model": model_info,
            }


# Singleton engine yang dipakai bersama oleh seluruh route Flask
engine = CameraDetectionEngine()
