"""CRUD de clientes (Integrante 2: Joaquín)."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.database.conexion import confirmar_cambios, engine
from src.database.modelos import Arriendo, Cliente
from src.utils.validaciones import ErrorNegocio, texto_obligatorio, validar_correo, validar_telefono


def _correo_repetido(session, correo, ignorar_id=None):
    consulta = select(Cliente).where(Cliente.correo == correo)
    if ignorar_id is not None:
        consulta = consulta.where(Cliente.id != ignorar_id)
    return session.scalars(consulta).first() is not None


def listar_clientes():
    with Session(engine) as session:
        clientes = session.scalars(select(Cliente).order_by(Cliente.nombre))
        return [c.a_dict() for c in clientes]


def crear_cliente(nombre, correo, telefono=""):
    nombre = texto_obligatorio(nombre, "Nombre")
    correo = validar_correo(correo)
    telefono = validar_telefono(telefono)
    with Session(engine) as session:
        if _correo_repetido(session, correo):
            raise ErrorNegocio(f"Ya existe un cliente con el correo '{correo}'.")
        cliente = Cliente(nombre=nombre, correo=correo, telefono=telefono)
        session.add(cliente)
        confirmar_cambios(session)
        return cliente.a_dict()


def actualizar_cliente(cliente_id, nombre, correo, telefono=""):
    nombre = texto_obligatorio(nombre, "Nombre")
    correo = validar_correo(correo)
    telefono = validar_telefono(telefono)
    with Session(engine) as session:
        cliente = session.get(Cliente, cliente_id)
        if cliente is None:
            raise ErrorNegocio("El cliente seleccionado ya no existe.")
        if _correo_repetido(session, correo, ignorar_id=cliente_id):
            raise ErrorNegocio(f"Ya existe otro cliente con el correo '{correo}'.")
        cliente.nombre = nombre
        cliente.correo = correo
        cliente.telefono = telefono
        confirmar_cambios(session)
        return cliente.a_dict()


def eliminar_cliente(cliente_id):
    with Session(engine) as session:
        cliente = session.get(Cliente, cliente_id)
        if cliente is None:
            raise ErrorNegocio("El cliente seleccionado ya no existe.")
        cantidad = session.scalar(select(func.count(Arriendo.id)).where(Arriendo.cliente_id == cliente_id))
        if cantidad > 0:
            raise ErrorNegocio(
                f"No se puede eliminar a '{cliente.nombre}': tiene {cantidad} arriendo(s) registrado(s) "
                "(activos o en el historial)."
            )
        session.delete(cliente)
        confirmar_cambios(session)
