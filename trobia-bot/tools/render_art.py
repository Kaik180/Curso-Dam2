"""Genera las ilustraciones de los Trobimons que aún no tienen arte pintado.

Uso:  python tools/render_art.py [id ...]     (sin argumentos: todas las definidas)
Salida: assets/trobimons/<id>.jpg (640x640).  Requiere numpy + Pillow (solo para desarrollo).
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import creatures_a  # noqa: E402

try:
    import creatures_b  # noqa: E402
except ImportError:
    creatures_b = None

DST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "trobimons")
REGISTRY = {}
for mod in (creatures_a, creatures_b):
    if mod:
        for name in dir(mod):
            fn = getattr(mod, name)
            if callable(fn) and getattr(fn, "__module__", "") == mod.__name__ and not name.startswith("_") and name.islower():
                if fn.__code__.co_argcount == 0:
                    REGISTRY[name] = fn

if __name__ == "__main__":
    out = os.environ.get("ART_OUT", DST)
    os.makedirs(out, exist_ok=True)
    wanted = sys.argv[1:] or sorted(REGISTRY)
    for cid in wanted:
        t = time.time()
        art = REGISTRY[cid]()
        art.save(os.path.join(out, f"{cid}.jpg"))
        print(f"{cid}: {time.time() - t:.1f}s")
