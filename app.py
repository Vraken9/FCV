import os
import time
import socket
import cv2
import numpy as np
from werkzeug.utils import secure_filename
from flask import Flask, Response, request, jsonify, send_from_directory
from camera_manager import engine, BASE_DIR, MODEL_DIR

REALTIME_DIR = os.path.join(BASE_DIR, "realtime")


def find_available_port(preferred_port=5000):
    """
    Memilih port yang tersedia agar aplikasi tetap jalan walaupun port 5000 sedang terpakai
    (misalnya oleh fitur AirPlay Receiver di macOS atau aplikasi lain di laptop).
    """
    env_port = os.environ.get("PORT")
    candidates = []
    if env_port and env_port.isdigit():
        candidates.append(int(env_port))
    for p in (preferred_port, 5050, 5001, 5002, 8000):
        if p not in candidates:
            candidates.append(p)

    for port in candidates:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return preferred_port


def register_routes(flask_app, default_page="upload"):
    """
    Mendaftarkan seluruh route UI dan REST API pada instance Flask.
    Mendukung mode terpadu (Upload Gambar + Kamera Live + Plug-and-Play Model .pt).
    """

    @flask_app.route("/")
    def index():
        if default_page == "realtime":
            return send_from_directory(REALTIME_DIR, "index.html")
        return send_from_directory(BASE_DIR, "index.html")

    @flask_app.route("/upload")
    def upload_page():
        return send_from_directory(BASE_DIR, "index.html")

    @flask_app.route("/realtime")
    @flask_app.route("/realtime/")
    def realtime_page():
        return send_from_directory(REALTIME_DIR, "index.html")

    @flask_app.route("/api/models", methods=["GET"])
    def api_models():
        refresh = request.args.get("refresh", "0") == "1"
        info = engine.reload_models() if refresh else engine.get_model_info()
        return jsonify(info)

    @flask_app.route("/api/models/select", methods=["POST"])
    def api_select_model():
        data = request.get_json(silent=True) or {}
        filename = data.get("filename")
        if not filename:
            return jsonify({"error": "Nama file model (.pt) harus diisi."}), 400
        try:
            info = engine.select_model(filename)
            return jsonify({"ok": True, "model": info})
        except Exception as e:
            return jsonify({"error": str(e)}), 400

    @flask_app.route("/api/models/upload", methods=["POST"])
    def api_upload_model():
        if "file" not in request.files:
            return jsonify({"error": "Tidak ada file model yang dikirim."}), 400
        file = request.files["file"]
        safe_name = secure_filename(file.filename or "")
        if not safe_name.lower().endswith(".pt"):
            return jsonify({"error": "Format model wajib berekstensi .pt (Ultralytics YOLO)."}), 400

        os.makedirs(MODEL_DIR, exist_ok=True)
        dest_path = os.path.join(MODEL_DIR, safe_name)
        file.save(dest_path)

        try:
            info = engine.select_model(safe_name)
            return jsonify({"ok": True, "model": info})
        except Exception as e:
            return jsonify({"error": f"Gagal memuat model '{safe_name}': {e}"}), 400

    @flask_app.route("/predict", methods=["POST"])
    def predict():
        if engine.model is None:
            engine.reload_models()
        if engine.model is None:
            return jsonify({
                "error": (
                    "Belum ada model (.pt) di folder 'model/'. "
                    "Masukkan file .pt Anda ke folder 'model/' terlebih dahulu."
                )
            }), 400

        if "file" not in request.files:
            return jsonify({"error": "Tidak ada file gambar yang di-upload."}), 400

        file = request.files["file"]
        if file.filename == "":
            return jsonify({"error": "Nama file tidak valid."}), 400

        conf = request.form.get("conf", request.args.get("conf", 0.45))

        try:
            image_bytes = file.read()
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            if img is None:
                return jsonify({"error": "Gagal membaca format gambar."}), 400

            result_payload = engine.predict_image_bgr(img, conf=float(conf))
            return jsonify(result_payload)

        except Exception as e:
            print(f"[Predict Error] {e}")
            return jsonify({"error": str(e)}), 500

    @flask_app.route("/api/cameras", methods=["GET"])
    def api_cameras():
        refresh = request.args.get("refresh", "0") == "1"
        cameras = engine.refresh_cameras() if refresh else engine.camera_list_cache
        if not cameras:
            cameras = engine.refresh_cameras()
        return jsonify({
            "cameras": cameras,
            "stats": engine.get_stats(),
        })

    @flask_app.route("/api/camera/config", methods=["POST"])
    def api_camera_config():
        data = request.get_json(silent=True) or {}
        stats = engine.configure(
            camera_id=data.get("camera_id"),
            resolution=data.get("resolution"),
            conf=data.get("conf"),
            mirror=data.get("mirror"),
            auto_start=bool(data.get("auto_start", False)),
        )
        return jsonify({"ok": True, "stats": stats})

    @flask_app.route("/api/camera/start", methods=["POST"])
    def api_camera_start():
        data = request.get_json(silent=True) or {}
        if data:
            engine.configure(
                camera_id=data.get("camera_id"),
                resolution=data.get("resolution"),
                conf=data.get("conf"),
                mirror=data.get("mirror"),
                auto_start=True,
            )
        else:
            engine.start_stream()
        return jsonify({"ok": True, "stats": engine.get_stats()})

    @flask_app.route("/api/camera/stop", methods=["POST"])
    def api_camera_stop():
        engine.stop_stream()
        return jsonify({"ok": True, "stats": engine.get_stats()})

    @flask_app.route("/api/realtime/stats", methods=["GET"])
    def api_realtime_stats():
        return jsonify(engine.get_stats())

    @flask_app.route("/api/camera/capture", methods=["POST"])
    def api_camera_capture():
        data = request.get_json(silent=True) or {}
        camera_id = data.get("camera_id")
        conf = data.get("conf", 0.45)
        try:
            payload = engine.capture_single_frame_prediction(
                camera_id=camera_id, conf=conf
            )
            return jsonify(payload)
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    @flask_app.route("/api/snapshot", methods=["GET"])
    def api_snapshot():
        with engine.state_lock:
            jpeg_bytes = engine.latest_jpeg

        if jpeg_bytes is None:
            return jsonify({"error": "Belum ada frame kamera aktif untuk disimpan."}), 400

        ts = time.strftime("%Y%m%d-%H%M%S")
        response = Response(jpeg_bytes, mimetype="image/jpeg")
        response.headers["Content-Disposition"] = (
            f'attachment; filename="yolo-snapshot-{ts}.jpg"'
        )
        response.headers["Cache-Control"] = "no-store"
        return response

    @flask_app.route("/video_stream")
    def video_stream():
        cam_id = request.args.get("camera_id")
        res = request.args.get("resolution")
        if cam_id or res:
            engine.configure(camera_id=cam_id, resolution=res)

        response = Response(
            engine.mjpeg_generator(),
            mimetype="multipart/x-mixed-replace; boundary=frame",
        )
        response.headers["Cache-Control"] = (
            "no-store, no-cache, must-revalidate, max-age=0"
        )
        response.headers["Pragma"] = "no-cache"
        return response


app = Flask(__name__)
register_routes(app, default_page="upload")


def run_server(target_app, start_path=""):
    port = find_available_port(5000)
    print("\n" + "=" * 58)
    print("  YOLO Object Detection Web Studio")
    print(f"  Buka di Browser : http://localhost:{port}{start_path}")
    print(f"  Folder Model    : {MODEL_DIR}")
    print("=" * 58 + "\n")
    target_app.run(debug=False, use_reloader=False, host="0.0.0.0", port=port, threaded=True)


if __name__ == "__main__":
    run_server(app, "")
