from flask import Flask, render_template, request, redirect, send_file
import sqlite3
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet

app = Flask(__name__)

# ---------- DATABASE INIT ----------
def init_db():
    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            quantity INTEGER DEFAULT 1,
            completed INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------- HOME ----------
@app.route("/", methods=["GET", "POST"])
def home():
    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()

    if request.method == "POST":
        name = request.form.get("item")
        category = request.form.get("category")
        quantity = request.form.get("quantity")

        if name and category:
            qty = int(quantity) if quantity else 1
            cursor.execute(
                "INSERT INTO items (name, category, quantity) VALUES (?, ?, ?)",
                (name, category, qty)
            )
            conn.commit()

        conn.close()
        return redirect("/")

    search = request.args.get("search")

    if search:
        cursor.execute("""
            SELECT id, name, category, quantity, completed
            FROM items
            WHERE name LIKE ?
        """, ('%' + search + '%',))
    else:
        cursor.execute("""
            SELECT id, name, category, quantity, completed
            FROM items
        """)

    items = cursor.fetchall()

    conn.close()
    return render_template("index.html", items=items)

# ---------- TOGGLE COMPLETE ----------
@app.route("/complete/<int:item_id>")
def complete(item_id):
    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE items
        SET completed = CASE WHEN completed = 0 THEN 1 ELSE 0 END
        WHERE id = ?
    """, (item_id,))

    conn.commit()
    conn.close()
    return redirect("/")

# ---------- DELETE ----------
@app.route("/delete/<int:item_id>")
def delete(item_id):
    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM items WHERE id = ?", (item_id,))

    conn.commit()
    conn.close()
    return redirect("/")

# ---------- EXPORT PDF ----------
@app.route("/export_pdf")
def export_pdf():
    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name, category, quantity, completed FROM items")
    items = cursor.fetchall()
    conn.close()

    file_path = "checklist.pdf"
    doc = SimpleDocTemplate(file_path, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("<b>Shop Checklist</b>", styles['Title']))
    elements.append(Spacer(1, 20))

    for name, category, quantity, completed in items:
        status = "✅" if completed else "⬜"
        line = f"{status} {name} ({category}) - Qty: {quantity}"
        elements.append(Paragraph(line, styles['Normal']))
        elements.append(Spacer(1, 5))

    doc.build(elements)

    return send_file(file_path, as_attachment=True)

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)