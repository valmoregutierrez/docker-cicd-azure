# Tienda demo (Flask)

App web simple en Flask, sin base de datos. Los listados (productos, pedidos y equipo) se generan en memoria al arrancar.

Pantallas:

- `/` panel con totales y pedidos recientes
- `/productos` catálogo de demo, con búsqueda y filtro
- `/pedidos` pedidos de demo, filtrables por estado
- `/equipo` personas de demo, filtrables por área
- `/runtime` versión de Python, hostname, PID y tiempo en marcha

## Local

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Abre http://127.0.0.1:5000

## Docker

```bash
docker build -t tienda-demo .
docker run --rm -p 5000:5000 tienda-demo
```
