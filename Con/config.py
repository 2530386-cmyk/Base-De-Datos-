import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

HOST = os.getenv("TIENDA_HOST", "127.0.0.1")
PUERTO = int(os.getenv("TIENDA_PUERTO", "3306"))
BASE_DE_DATOS = os.getenv("TIENDA_BD", "Tienda")

USUARIOS = {
    "lectura": {
        "usuario": os.getenv("TIENDA_USUARIO_LECTURA"),
        "password": os.getenv("TIENDA_PASSWORD_LECTURA"),
    },
    "escritura": {
        "usuario": os.getenv("TIENDA_USUARIO_ESCRITURA"),
        "password": os.getenv("TIENDA_PASSWORD_ESCRITURA"),
    },
}
