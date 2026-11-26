import mysql.connector

from Con import config


CONEXIONES = {}


def obtener_conexion(modo="lectura"):
    if modo not in config.USUARIOS:
        raise ValueError("Modo inválido: usa 'lectura' o 'escritura'")
    if modo in CONEXIONES and CONEXIONES[modo].is_connected():
        return CONEXIONES[modo]
    credenciales = config.USUARIOS[modo]
    if not credenciales["usuario"] or not credenciales["password"]:
        raise ValueError("Faltan los datos de conexión en el archivo .env")
    CONEXIONES[modo] = mysql.connector.connect(
        host=config.HOST,
        port=config.PUERTO,
        user=credenciales["usuario"],
        password=credenciales["password"],
        database=config.BASE_DE_DATOS,
        autocommit=True,
    )
    return CONEXIONES[modo]
