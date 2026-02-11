from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def conectar():
    return sqlite3.connect("comentarios.db")

def init_db():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS comentarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mensaje TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# MOSTRAR Y AGREGAR
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        mensaje = request.form["comentario"]
        if mensaje.strip():
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO comentarios (mensaje) VALUES (?)",
                (mensaje,)
            )
            conn.commit()
            conn.close()
        return redirect(url_for("index"))

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, mensaje FROM comentarios ORDER BY id DESC")
    comentarios = cursor.fetchall()
    conn.close()

    return render_template("index.html", comentarios=comentarios)

# BORRAR
@app.route("/borrar/<int:id>")
def borrar(id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM comentarios WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

# EDITAR
@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    conn = conectar()
    cursor = conn.cursor()

    if request.method == "POST":
        nuevo = request.form["comentario"]
        cursor.execute(
            "UPDATE comentarios SET mensaje = ? WHERE id = ?",
            (nuevo, id)
        )
        conn.commit()
        conn.close()
        return redirect(url_for("index"))

    cursor.execute("SELECT mensaje FROM comentarios WHERE id = ?", (id,))
    fila = cursor.fetchone()
    conn.close()

    if fila is None:
        return redirect(url_for("index"))

    return render_template("editar.html", comentario=fila[0], id=id)


if __name__ == "__main__":
    app.run(debug=True)
