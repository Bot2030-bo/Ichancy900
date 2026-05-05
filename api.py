import os
import json
import time
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

API_KEY = "ICHFUSY2009"
DATA_FILE = "site_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"sessions": {}, "transactions": []}

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def check_auth():
    return request.headers.get('X-API-Key') == API_KEY

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat(), "version": "1.0.0"})

@app.route('/api/balance', methods=['GET'])
def get_balance():
    if not check_auth():
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    session_code = request.args.get('session_code')
    if not session_code:
        return jsonify({"success": False, "error": "session_code required"}), 400
    data = load_data()
    balance = data["sessions"].get(session_code, {}).get("balance", 0)
    return jsonify({"success": True, "session_code": session_code, "balance": balance})

@app.route('/api/sync_balance', methods=['POST'])
def sync_balance():
    if not check_auth():
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    data = request.json
    session_code = data.get('session_code')
    balance = data.get('balance')
    if not session_code or balance is None:
        return jsonify({"success": False, "error": "session_code and balance required"}), 400
    site_data = load_data()
    if session_code not in site_data["sessions"]:
        site_data["sessions"][session_code] = {"balance": 0, "created_at": datetime.now().isoformat()}
    site_data["sessions"][session_code]["balance"] = balance
    save_data(site_data)
    return jsonify({"success": True, "message": "Balance synced", "balance": balance})

@app.route('/api/charge', methods=['POST'])
def charge_balance():
    if not check_auth():
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    data = request.json
    session_code = data.get('session_code')
    amount = data.get('amount')
    if not session_code or not amount or amount <= 0:
        return jsonify({"success": False, "error": "Invalid amount"}), 400
    site_data = load_data()
    if session_code not in site_data["sessions"]:
        site_data["sessions"][session_code] = {"balance": 0, "created_at": datetime.now().isoformat()}
    if site_data["sessions"][session_code].get("balance", 0) < amount:
        return jsonify({"success": False, "error": "Insufficient balance"}), 400
    site_data["sessions"][session_code]["balance"] -= amount
    save_data(site_data)
    return jsonify({"success": True, "message": f"Charged {amount}", "new_balance": site_data["sessions"][session_code]["balance"]})

@app.route('/api/withdraw', methods=['POST'])
def withdraw_balance():
    if not check_auth():
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    data = request.json
    session_code = data.get('session_code')
    amount = data.get('amount')
    if not session_code or not amount or amount <= 0:
        return jsonify({"success": False, "error": "Invalid amount"}), 400
    site_data = load_data()
    if session_code not in site_data["sessions"]:
        site_data["sessions"][session_code] = {"balance": 0, "created_at": datetime.now().isoformat()}
    site_data["sessions"][session_code]["balance"] += amount
    save_data(site_data)
    return jsonify({"success": True, "message": f"Withdrawn {amount}", "new_balance": site_data["sessions"][session_code]["balance"]})

@app.route('/api/transactions', methods=['GET'])
def get_transactions():
    if not check_auth():
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    session_code = request.args.get('session_code')
    limit = int(request.args.get('limit', 50))
    data = load_data()
    transactions = data["transactions"]
    if session_code:
        transactions = [t for t in transactions if t["session_code"] == session_code]
    transactions = sorted(transactions, key=lambda x: x["timestamp"], reverse=True)[:limit]
    return jsonify({"success": True, "transactions": transactions, "count": len(transactions)})

@app.route('/api/stats', methods=['GET'])
def get_stats():
    if not check_auth():
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    data = load_data()
    total_balance = sum(session.get("balance", 0) for session in data["sessions"].values())
    return jsonify({
        "success": True,
        "stats": {
            "total_sessions": len(data["sessions"]),
            "total_balance": total_balance,
            "total_transactions": len(data["transactions"])
        }
    })

# ================== الدالة الجديدة لاستقبال طلبات الشحن من الموقع ==================

@app.route('/api/request_charge', methods=['POST'])
def request_charge():
    # 1. التحقق من المفتاح
    if request.headers.get('X-API-Key') != API_KEY:
        return jsonify({"success": False, "error": "Unauthorized"}), 401

    data = request.json
    user_id = data.get('user_id')
    amount = data.get('amount')

    if not user_id or not amount:
        return jsonify({"success": False, "error": "user_id and amount required"}), 400

    # 2. تخزين الطلب في ملف مؤقت ليقرأه البوت
    pending_requests = {}
    if os.path.exists('pending.json'):
        with open('pending.json', 'r', encoding='utf-8') as f:
            pending_requests = json.load(f)

    request_id = f"{user_id}_{int(time.time())}"
    pending_requests[request_id] = {
        'user_id': user_id,
        'amount': amount,
        'status': 'pending',
        'created_at': datetime.now().isoformat()
    }

    with open('pending.json', 'w', encoding='utf-8') as f:
        json.dump(pending_requests, f, ensure_ascii=False, indent=2)

    return jsonify({"success": True, "request_id": request_id, "message": "waiting_for_bot"})

# ================== صفحة الويب الرئيسية ==================

@app.route('/')
def index():
    return '''
    <!DOCTYPE html>
    <html>
    <head><title>ICHANCY API</title><meta charset="UTF-8"></head>
    <body style="text-align:center;font-family:Arial;padding:50px">
        <h1>🎮 ICHANCY API</h1>
        <p>API is running successfully!</p>
        <p>📡 <a href="/api/health">/api/health</a></p>
        <p>📡 <a href="/api/stats">/api/stats</a></p>
    </body>
    </html>
    '''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)), debug=False)