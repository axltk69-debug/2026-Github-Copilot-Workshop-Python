from flask import Blueprint, jsonify, request


def create_timer_routes(timer_service):
    timer_bp = Blueprint("timer", __name__, url_prefix="/api/timer")

    @timer_bp.route("/start", methods=["POST"])
    def start_timer():
        data = request.get_json(silent=True) or {}
        user_id = data.get("user_id", "default-user")
        duration = int(data.get("duration", 1500))
        session = timer_service.start_timer(user_id, duration)
        return jsonify(session), 201

    @timer_bp.route("/pause", methods=["POST"])
    def pause_timer():
        data = request.get_json(silent=True) or {}
        session_id = data.get("session_id", "")
        session = timer_service.pause_timer(session_id)
        if not session:
            return jsonify({"error": "session not found"}), 404
        return jsonify(session), 200

    @timer_bp.route("/stop", methods=["POST"])
    def stop_timer():
        data = request.get_json(silent=True) or {}
        session_id = data.get("session_id", "")
        session = timer_service.stop_timer(session_id)
        if not session:
            return jsonify({"error": "session not found"}), 404
        return jsonify(session), 200

    return timer_bp
