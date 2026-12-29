import os
import platform
import socket
import time
from datetime import datetime, timedelta

from flask import Flask, render_template, request

app = Flask(__name__)
STARTED_AT = time.time()

CATEGORIAS = ["Electrónica", "Hogar", "Oficina", "Deporte", "Alimentos"]
ESTADOS_PEDIDO = ["Pendiente", "Enviado", "Entregado", "Cancelado"]
AREAS = ["Ventas", "Soporte", "Operaciones", "Producto", "Finanzas"]


def _productos():
    items = []
    for i in range(1, 121):
        precio = round(8 + (i * 17 % 490) + (i % 7) * 0.5, 2)
        stock = (i * 13) % 240
        items.append(
            {
                "sku": f"SKU-{1000 + i}",
                "nombre": f"Producto demo {i:03d}",
                "categoria": CATEGORIAS[i % len(CATEGORIAS)],
                "precio": precio,
                "stock": stock,
                "activo": i % 11 != 0,
            }
        )
    return items


def _pedidos(productos):
    base = datetime(2026, 1, 6, 9, 0)
    pedidos = []
    for i in range(1, 81):
        prod = productos[i % len(productos)]
        cantidad = (i % 6) + 1
        pedidos.append(
            {
                "id": f"PED-{4000 + i}",
                "cliente": f"Cliente {(i % 25) + 1:02d}",
                "producto": prod["nombre"],
                "cantidad": cantidad,
                "total": round(prod["precio"] * cantidad, 2),
                "estado": ESTADOS_PEDIDO[i % len(ESTADOS_PEDIDO)],
                "fecha": (base + timedelta(hours=i * 5)).strftime("%Y-%m-%d %H:%M"),
            }
        )
    return pedidos


def _equipo():
    nombres = [
        "Ana", "Luis", "María", "Carlos", "Sofía", "Diego", "Elena", "Jorge",
        "Lucía", "Pedro", "Valeria", "Andrés", "Camila", "Hugo", "Nora",
        "Iván", "Paula", "Raúl", "Irene", "Tomás", "Clara", "Mateo", "Rosa", "Óscar",
    ]
    personas = []
    for i, nombre in enumerate(nombres, start=1):
        personas.append(
            {
                "id": f"EMP-{i:03d}",
                "nombre": f"{nombre} Demo",
                "area": AREAS[i % len(AREAS)],
                "rol": "Analista" if i % 3 else "Coordinación",
                "ciudad": ["Madrid", "Bogotá", "CDMX", "Lima", "Buenos Aires"][i % 5],
                "activo": i % 9 != 0,
            }
        )
    return personas


PRODUCTOS = _productos()
PEDIDOS = _pedidos(PRODUCTOS)
EQUIPO = _equipo()


def _uptime():
    seconds = int(time.time() - STARTED_AT)
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


@app.context_processor
def inject_nav():
    return {"anio": datetime.now().year}


@app.get("/")
def inicio():
    resumen = {
        "productos": len(PRODUCTOS),
        "pedidos": len(PEDIDOS),
        "equipo": len(EQUIPO),
        "stock_bajo": sum(1 for p in PRODUCTOS if p["stock"] < 20),
        "ventas": round(sum(p["total"] for p in PEDIDOS if p["estado"] != "Cancelado"), 2),
    }
    recientes = list(reversed(PEDIDOS[-8:]))
    return render_template("inicio.html", resumen=resumen, recientes=recientes)


@app.get("/productos")
def productos():
    q = request.args.get("q", "").strip().lower()
    categoria = request.args.get("categoria", "")
    filas = PRODUCTOS
    if q:
        filas = [p for p in filas if q in p["nombre"].lower() or q in p["sku"].lower()]
    if categoria:
        filas = [p for p in filas if p["categoria"] == categoria]
    return render_template(
        "productos.html",
        filas=filas,
        categorias=CATEGORIAS,
        q=request.args.get("q", ""),
        categoria=categoria,
        total=len(PRODUCTOS),
    )


@app.get("/pedidos")
def pedidos():
    estado = request.args.get("estado", "")
    filas = PEDIDOS
    if estado:
        filas = [p for p in filas if p["estado"] == estado]
    return render_template(
        "pedidos.html",
        filas=list(reversed(filas)),
        estados=ESTADOS_PEDIDO,
        estado=estado,
        total=len(PEDIDOS),
    )


@app.get("/equipo")
def equipo():
    area = request.args.get("area", "")
    filas = EQUIPO
    if area:
        filas = [p for p in filas if p["area"] == area]
    return render_template(
        "equipo.html",
        filas=filas,
        areas=AREAS,
        area=area,
        total=len(EQUIPO),
    )


@app.get("/runtime")
def runtime():
    info = {
        "python": platform.python_version(),
        "implementacion": platform.python_implementation(),
        "sistema": f"{platform.system()} {platform.release()}",
        "maquina": platform.machine(),
        "hostname": socket.gethostname(),
        "pid": os.getpid(),
        "uptime": _uptime(),
        "inicio": datetime.fromtimestamp(STARTED_AT).strftime("%Y-%m-%d %H:%M:%S"),
        "ahora": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "puerto": os.environ.get("PORT", "5000"),
        "flask_env": os.environ.get("FLASK_ENV", "production"),
        "cwd": os.getcwd(),
    }
    return render_template("runtime.html", info=info)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
