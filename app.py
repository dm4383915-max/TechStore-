from flask import Flask, redirect, render_template, request, url_for, flash
from database.conexion import obtener_conexion

app = Flask(__name__)
app.secret_key = "adso2026"


def validar_producto(codigo, nombre, precio, categoria):
    """
    Valida los datos de un producto.
    Retorna una lista de mensajes de error (vacía si todo está bien).
    """
    errores = []

    if not codigo or not codigo.strip():
        errores.append("El código es obligatorio.")
    elif len(codigo.strip()) > 20:
        errores.append("El código no puede tener más de 20 caracteres.")

    if not nombre or not nombre.strip():
        errores.append("El nombre es obligatorio.")
    elif len(nombre.strip()) < 3:
        errores.append("El nombre debe tener al menos 3 caracteres.")
    elif len(nombre.strip()) > 100:
        errores.append("El nombre no puede tener más de 100 caracteres.")

    if not categoria or not categoria.strip():
        errores.append("La categoría es obligatoria.")

    if not precio or not str(precio).strip():
        errores.append("El precio es obligatorio.")
    else:
        try:
            precio_num = float(precio)
            if precio_num <= 0:
                errores.append("El precio debe ser mayor a 0.")
            elif precio_num > 999999999:
                errores.append("El precio ingresado es demasiado alto.")
        except ValueError:
            errores.append("El precio debe ser un número válido (ej: 150000 o 150000.50).")

    return errores


@app.route("/")
def inicio():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT * FROM productos")
    productos = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template("index1.html", productos=productos)


@app.route("/productos")
def productos():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT * FROM productos")
    productos = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template("productos.html", productos=productos)


@app.route("/contacto")
def contacto():
    return render_template("contacto.html")


@app.route("/nosotros")
def nosotros():
    return render_template("nosotros.html")


@app.route("/servicios")
def servicios():
    return render_template("servicios.html")


@app.route("/catalogo")
def catalogo():
    return render_template("catalogo.html")


@app.route("/registro_producto")
def registro_producto():
    return render_template("registro_producto.html")


@app.route("/guardar_producto", methods=["POST"])
def guardar_producto():
    codigo = request.form.get("codigo", "")
    nombre = request.form.get("nombre", "")
    precio = request.form.get("precio", "")
    categoria = request.form.get("categoria", "")

    errores = validar_producto(codigo, nombre, precio, categoria)

    if errores:
        for error in errores:
            flash(error, "error")
        # Se devuelven los valores ya escritos para que el usuario no tenga que
        # volver a llenar todo el formulario.
        return render_template(
            "registro_producto.html",
            codigo=codigo,
            nombre=nombre,
            precio=precio,
            categoria=categoria,
        )

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        sql = """INSERT INTO productos (codigo, nombre, precio, categoria) VALUES (%s, %s, %s, %s)"""
        cursor.execute(sql, (codigo.strip(), nombre.strip(), float(precio), categoria.strip()))
        conexion.commit()
        flash("Producto registrado correctamente", "success")
    except Exception as e:
        conexion.rollback()
        # Código duplicado u otro error de base de datos
        flash(f"No se pudo registrar el producto. Verifica que el código no exista ya. ({e})", "error")
        cursor.close()
        conexion.close()
        return render_template(
            "registro_producto.html",
            codigo=codigo,
            nombre=nombre,
            precio=precio,
            categoria=categoria,
        )

    cursor.close()
    conexion.close()

    return redirect(url_for("productos"))


@app.route("/editar_productos/<codigo>")
def editar_producto(codigo):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    sql = """SELECT * FROM productos WHERE codigo = %s"""
    cursor.execute(sql, (codigo,))
    producto = cursor.fetchone()

    cursor.close()
    conexion.close()

    if producto:
        return render_template("editar_productos.html", producto=producto)
    else:
        flash("Producto no encontrado", "error")
        return redirect(url_for("productos"))


@app.route("/actualizar_productos/<codigo>", methods=["POST"])
def actualizar_producto(codigo):
    nombre = request.form.get("nombre", "")
    precio = request.form.get("precio", "")
    categoria = request.form.get("categoria", "")

    # El código no se edita (viene fijo por la URL), así que solo se valida
    # como referencia para reutilizar la misma función de validación.
    errores = validar_producto(codigo, nombre, precio, categoria)

    if errores:
        for error in errores:
            flash(error, "error")
        producto = {
            "codigo": codigo,
            "nombre": nombre,
            "precio": precio,
            "categoria": categoria,
        }
        return render_template("editar_productos.html", producto=producto)

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    sql = """UPDATE productos SET nombre = %s, precio = %s, categoria = %s WHERE codigo = %s"""
    cursor.execute(sql, (nombre.strip(), float(precio), categoria.strip(), codigo))

    conexion.commit()

    flash("Producto actualizado correctamente", "success")

    cursor.close()
    conexion.close()

    return redirect(url_for("productos"))


@app.route("/eliminar_productos/<codigo>")
def eliminar_producto(codigo):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    sql = """DELETE FROM productos WHERE codigo = %s"""
    cursor.execute(sql, (codigo,))

    conexion.commit()

    flash("Producto eliminado correctamente", "success")

    cursor.close()
    conexion.close()

    return redirect(url_for("productos"))


if __name__ == "__main__":
    app.run(debug=True)

# TechStore/
# │
# ├── app.py
# │
# ├── templates/
# │   ├── index1.html
# │   ├── registro_producto.html
# │   ├── editar_productos.html
# │   └── respuesta.html
# │
# └── static/