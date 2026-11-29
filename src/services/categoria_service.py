from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.database.conexion import confirmar_cambios, engine
from src.database.modelos import Categoria, Equipo
from src.utils.validaciones import ErrorNegocio, texto_obligatorio


def _nombre_repetido(session, nombre, ignorar_id=None):
    consulta = select(Categoria).where(
        func.lower(Categoria.nombre) == nombre.lower()
    )

    if ignorar_id is not None:
        consulta = consulta.where(Categoria.id != ignorar_id)

    return session.scalars(consulta).first() is not None


def listar_categorias():
    with Session(engine) as session:
        categorias = session.scalars(
            select(Categoria).order_by(Categoria.nombre)
        )
        return [categoria.a_dict() for categoria in categorias]


def crear_categoria(nombre, descripcion=""):
    nombre = texto_obligatorio(nombre, "Nombre")
    descripcion = (descripcion or "").strip()

    with Session(engine) as session:
        if _nombre_repetido(session, nombre):
            raise ErrorNegocio(f"Ya existe una categoría con el nombre '{nombre}'.")

        categoria = Categoria(nombre=nombre, descripcion=descripcion)
        session.add(categoria)
        confirmar_cambios(session)
        return categoria.a_dict()


def actualizar_categoria(categoria_id, nombre, descripcion=""):
    nombre = texto_obligatorio(nombre, "Nombre")
    descripcion = (descripcion or "").strip()

    with Session(engine) as session:
        categoria = session.get(Categoria, categoria_id)

        if categoria is None:
            raise ErrorNegocio("La categoría seleccionada ya no existe.")

        if _nombre_repetido(session, nombre, ignorar_id=categoria_id):
            raise ErrorNegocio(f"Ya existe otra categoría con el nombre '{nombre}'.")

        categoria.nombre = nombre
        categoria.descripcion = descripcion
        confirmar_cambios(session)
        return categoria.a_dict()


def eliminar_categoria(categoria_id):
    with Session(engine) as session:
        categoria = session.get(Categoria, categoria_id)

        if categoria is None:
            raise ErrorNegocio("La categoría seleccionada ya no existe.")

        cantidad_equipos = session.scalar(
            select(func.count(Equipo.id)).where(
                Equipo.categoria_id == categoria_id
            )
        )

        if cantidad_equipos > 0:
            raise ErrorNegocio(
                f"No se puede eliminar '{categoria.nombre}': "
                f"tiene {cantidad_equipos} equipo(s) asociado(s)."
            )

        session.delete(categoria)
        confirmar_cambios(session)