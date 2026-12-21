import os, sys, secrets
sys.path.insert(0, "/opt")
from generate_flags import flag_for
from flask import Flask, request, jsonify, send_file, abort

CTF_SECRET = os.environ["CTF_SECRET"]
PROMO_CODE = "DWP-STAFF-PREVIEW-22"
ADMIN_PREVIEW_TOKEN = "preview_9c4e1a7b3d0f"

app = Flask(__name__)

STATE = {"receipts": {}, "credits": 0, "replay_count": 0}

@app.get("/")
def index():
    return """<h1>DriftwoodPay Wallet</h1><p><a href="/download/driftwoodpay-wallet.apk">Download the app</a></p>"""

@app.get("/download/driftwoodpay-wallet.apk")
def download_apk():
    return send_file("/opt/driftwoodpay-wallet.apk", mimetype="application/vnd.android.package-archive")

@app.get("/api/ping")
def ping():
    return jsonify(status="ok", flag_1=flag_for(1, CTF_SECRET))

@app.get("/api/integrity/info")
def integrity_info():
    return jsonify(su_paths_checked=4, note="client-side-only gate, see IntegrityCheck",
                    flag_2=flag_for(2, CTF_SECRET))

@app.post("/api/iap/restore")
def restore():
    # Supposed to require a passed client integrity check -- backend never asks.
    return jsonify(restored=True, flag_3=flag_for(3, CTF_SECRET))

@app.post("/api/iap/purchase")
def purchase():
    data = request.get_json(silent=True) or {}
    item = data.get("item", "credits_99c")
    receipt = "rcpt_" + secrets.token_hex(8)
    STATE["receipts"][receipt] = {"item": item, "consumed_count": 0}
    return jsonify(receipt_token=receipt, flag_4=flag_for(4, CTF_SECRET))

@app.post("/api/iap/validate")
def validate():
    data = request.get_json(silent=True) or {}
    receipt = data.get("receipt_token")
    rec = STATE["receipts"].get(receipt)
    if not rec:
        abort(400)
    # Bug: never marks the receipt consumed, so validating it again just
    # grants credits again.
    rec["consumed_count"] += 1
    STATE["credits"] += 100
    STATE["replay_count"] += 1
    resp = {"credits_total": STATE["credits"], "times_validated": rec["consumed_count"]}
    if rec["consumed_count"] == 2:
        resp["flag_5"] = flag_for(5, CTF_SECRET)
    if STATE["credits"] >= 300:
        resp["flag_6"] = flag_for(6, CTF_SECRET)
    return jsonify(resp)

@app.get("/api/whale/tier")
def whale_tier():
    if STATE["credits"] < 300:
        abort(403)
    return jsonify(tier="whale", promo_hint="staff preview codes follow DWP-STAFF-PREVIEW-NN",
                    flag_7=flag_for(7, CTF_SECRET))

@app.post("/api/promo/redeem")
def promo_redeem():
    data = request.get_json(silent=True) or {}
    if data.get("code") != PROMO_CODE:
        abort(403)
    return jsonify(admin_preview_token=ADMIN_PREVIEW_TOKEN, flag_8=flag_for(8, CTF_SECRET))

@app.get("/api/admin/vault/preview")
def vault_preview():
    if request.headers.get("X-Preview-Token") != ADMIN_PREVIEW_TOKEN:
        abort(401)
    return jsonify(preview="vault-export-ready", flag_9=flag_for(9, CTF_SECRET))

@app.post("/api/admin/vault/export")
def vault_export():
    if request.headers.get("X-Preview-Token") != ADMIN_PREVIEW_TOKEN:
        abort(401)
    return jsonify(root_flag=flag_for(10, CTF_SECRET))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
