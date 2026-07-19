import pyodbc
from flask import Flask, render_template, request, jsonify, g

app = Flask(__name__)

# ---------- DB CONNECTION ----------
def get_db():
    if 'db' not in g:
        g.db = pyodbc.connect(
            "DRIVER={ODBC Driver 17 for SQL Server};"
            "SERVER=DESKTOP-ACC55L5G;"
            "DATABASE=workman;"
            "Trusted_Connection=yes;"
        )
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop('db', None)
    if db:
        db.close()


# ---------- ROUTES ----------
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/AddBill', methods=['POST'])
def add_bill():
    try:
        bill_no = request.form.get('BillNo')
        details = request.form.get('Details')
        qty = request.form.get('Qty')
        rate = request.form.get('Rate')

        # ---- VALIDATION ----
        if not bill_no or not details or not qty or not rate:
            return "Missing fields", 400

        qty = int(qty)
        rate = float(rate)

        db = get_db()
        cursor = db.cursor()

        cursor.execute("""
            INSERT INTO Bills (BillNo, Details, Qty, Rate)
            VALUES (?, ?, ?, ?)
        """, (bill_no, details, qty, rate))

        db.commit()

        return "Bill added successfully!", 200

    except ValueError:
        return "Qty must be integer and Rate must be number", 400

    except Exception as e:
        return f"Error: {str(e)}", 500


if __name__ == "__main__":
    app.run(debug=True)