from flask import Flask, request, jsonify, render_template
import sqlite3

app = Flask(__name__)

# Create database
def init_db():
    conn = sqlite3.connect("qr_database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            qr TEXT UNIQUE,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()
init_db()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/scan", methods=["POST"])
def scan_qr():
    data = request.json
    qr_content = data.get("qr_data")

    if not qr_content:
        return jsonify({"status": "Fraud", "message": "Empty QR detected!"})

    # Basic format check
    if not qr_content.startswith(("upi://", "http://", "https://")):
        return jsonify({
            "status": "Fraud",
            "message": "Suspicious QR format detected!"
        })

    try:
        conn = sqlite3.connect("qr_database.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO scans (qr, status) VALUES (?, ?)",(qr_content, "Safe"))
        conn.commit()
        conn.close()

        return jsonify({
            "status": "Safe",
            "message": "QR code is valid."
        })

    except sqlite3.IntegrityError:
        return jsonify({
            "status": "Fraud",
            "message": "QR code already used!"
        })
@app.route("/stats")
def stats():
    conn = sqlite3.connect("qr_database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM scans")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM scans WHERE status='Safe'")
    safe = cursor.fetchone()[0]

    fraud = total - safe

    conn.close()

    return jsonify({
        "total_scans": total,
        "safe_scans": safe,
        "fraud_scans": fraud
    })
if __name__ == "__main__":
    app.run(debug=True)