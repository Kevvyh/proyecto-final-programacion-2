import sys
from datetime import date, timedelta

from src.database import modelos  # noqa: F401  (registra las tablas en Base)
from src.database.conexion import Base, crear_tablas, engine
from src.services import arriendo_service, categoria_service, cliente_service, equipo_service
from src.utils.validaciones import ErrorNegocio

# (nombre, descripción)
CATEGORIAS = [
    ("Acuáticos", "Equipos para agua"),
    ("Montaña", "Trekking y camping"),
    ("Ciclismo", "Bicicletas y accesorios"),
    ("Raquetas", "Tenis y pádel"),
]

# (nombre, categoría, precio_diario, stock_total, tipo)
EQUIPOS = [
    ("Kayak doble", "Acuáticos", 15000, 6, "ACUATICO"),
    ("Tabla de paddle surf", "Acuáticos", 12000, 4, "ACUATICO"),
    ("Chaleco salvavidas", "Acuáticos", 3000, 12, "ACUATICO"),
    ("Carpa 4 personas", "Montaña", 9000, 6, "MONTANA"),
    ("Mochila 60L", "Montaña", 5000, 8, "MONTANA"),
    ("Saco de dormir", "Montaña", 4000, 10, "MONTANA"),
    ("Bicicleta MTB", "Ciclismo", 10000, 7, "CICLISMO"),
    ("Bicicleta de ruta", "Ciclismo", 12000, 4, "CICLISMO"),
    ("Casco", "Ciclismo", 2000, 10, "GENERAL"),
    ("Raqueta de tenis", "Raquetas", 3500, 8, "GENERAL"),
]

# (nombre, correo, teléfono)
CLIENTES = [
    ("Ana Pérez", "ana@correo.cl", "+56 9 1111 2222"),
    ("Luis Soto", "luis@correo.cl", "+56 9 3333 4444"),
    ("Marta Rojas", "marta@correo.cl", ""),
    ("Diego Muñoz", "diego@correo.cl", "+56 9 5555 6666"),
    ("Sofía Vera", "sofia@correo.cl", "+56 9 7777 8888"),
    ("Pedro Díaz", "pedro@correo.cl", ""),
]

# (equipo, cliente, cantidad, devuelto)
ARRIENDOS = [
    ("Kayak doble", "Ana Pérez", 2, True),
    ("Kayak doble", "Luis Soto", 1, True),
    ("Kayak doble", "Marta Rojas", 2, True),
    ("Kayak doble", "Pedro Díaz", 1, True),
    ("Kayak doble", "Diego Muñoz", 1, False),
    ("Kayak doble", "Sofía Vera", 2, False),
    ("Bicicleta MTB", "Ana Pérez", 3, True),
    ("Bicicleta MTB", "Diego Muñoz", 2, True),
    ("Bicicleta MTB", "Luis Soto", 1, False),
    ("Bicicleta MTB", "Sofía Vera", 1, False),
    ("Bicicleta MTB", "Marta Rojas", 2, False),
    ("Carpa 4 personas", "Marta Rojas", 2, True),
    ("Carpa 4 personas", "Ana Pérez", 2, True),
    ("Carpa 4 personas", "Pedro Díaz", 1, False),
    ("Carpa 4 personas", "Luis Soto", 1, False),
    ("Tabla de paddle surf", "Luis Soto", 1, True),
    ("Tabla de paddle surf", "Pedro Díaz", 1, True),
    ("Tabla de paddle surf", "Sofía Vera", 2, False),
    ("Mochila 60L", "Marta Rojas", 2, True),
    ("Mochila 60L", "Ana Pérez", 1, True),
    ("Mochila 60L", "Diego Muñoz", 3, False),
    ("Casco", "Ana Pérez", 2, True),
    ("Casco", "Sofía Vera", 3, False),
    ("Chaleco salvavidas", "Ana Pérez", 4, True),
    ("Chaleco salvavidas", "Marta Rojas", 3, False),
    ("Raqueta de tenis", "Diego Muñoz", 2, True),
    ("Raqueta de tenis", "Pedro Díaz", 2, False),
    ("Bicicleta de ruta", "Luis Soto", 1, False),
]


def _reiniciar_bd():
    Base.metadata.drop_all(engine)
    print("Base de datos reiniciada.")


def main():
    if "--reset" in sys.argv:
        _reiniciar_bd()
    crear_tablas()

    if categoria_service.listar_categorias():
        print("La base de datos ya tiene datos; no se cargó nada. "
              "Usa 'python datos_demo.py --reset' para borrar y recargar.")
        return

    categorias = {n: categoria_service.crear_categoria(n, d)["id"] for n, d in CATEGORIAS}
    equipos = {
        nombre: equipo_service.crear_equipo(nombre, categorias[cat], precio, stock, tipo)["id"]
        for nombre, cat, precio, stock, tipo in EQUIPOS
    }
    clientes = {
        nombre: cliente_service.crear_cliente(nombre, correo, telefono)["id"]
        for nombre, correo, telefono in CLIENTES
    }

    hoy = date.today()
    creados = devueltos = 0
    for i, (equipo, cliente, cantidad, devuelto) in enumerate(ARRIENDOS):
        if devuelto:
            inicio = hoy - timedelta(days=10 + (i * 3) % 25)   # arriendos pasados
            fin = inicio + timedelta(days=2 + i % 5)
        else:
            inicio = hoy - timedelta(days=i % 3)                # arriendos en curso
            fin = hoy + timedelta(days=2 + i % 4)
        try:
            arriendo = arriendo_service.registrar_arriendo(
                equipos[equipo], clientes[cliente], inicio, fin, cantidad
            )
            creados += 1
            if devuelto:
                arriendo_service.devolver_arriendo(arriendo["id"])
                devueltos += 1
        except ErrorNegocio as error:
            print(f"  Omitido ({equipo} / {cliente}): {error}")

    print(f"Datos de ejemplo cargados: {len(categorias)} categorías, {len(equipos)} equipos, "
          f"{len(clientes)} clientes, {creados} arriendos ({devueltos} devueltos, "
          f"{creados - devueltos} activos).")


if __name__ == "__main__":
    main()