@bp.route("/shopping-list/clear", methods=["POST"])
def clear_shopping_list():
    session.pop("selected_items", None)
    wants_json = (
        request.headers.get("X-Requested-With") == "XMLHttpRequest"
        or request.accept_mimetypes.accept_json
        and not request.accept_mimetypes.accept_html
    )
    if wants_json:
        return jsonify({"ok": True, "selected_count": 0})
    return redirect(request.referrer or url_for("main.shopping_list"))