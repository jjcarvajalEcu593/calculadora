import ast
import operator
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path("historial_calculadora.db")

OPERADORES = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}

OPERADORES_UNARIOS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def evaluar_expresion(expresion: str) -> str:
    try:
        nodo = ast.parse(expresion, mode="eval").body
        resultado = _evaluar_nodo(nodo)
        # Evita mostrar ".0" en enteros exactos
        return str(int(resultado)) if resultado == int(resultado) else str(round(resultado, 8))
    except (SyntaxError, ValueError, ZeroDivisionError, KeyError, TypeError):
        return "Error"


def _evaluar_nodo(nodo):
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)):
        return nodo.value
    if isinstance(nodo, ast.UnaryOp) and type(nodo.op) in OPERADORES_UNARIOS:
        return OPERADORES_UNARIOS[type(nodo.op)](_evaluar_nodo(nodo.operand))
    if isinstance(nodo, ast.BinOp) and type(nodo.op) in OPERADORES:
        izq = _evaluar_nodo(nodo.left)
        der = _evaluar_nodo(nodo.right)
        return OPERADORES[type(nodo.op)](izq, der)
    raise ValueError("Operación no soportada")


class Historial:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._inicializar_tabla()

    def _conectar(self):
        return sqlite3.connect(self.db_path)

    def _inicializar_tabla(self):
        with self._conectar() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS historial (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    expresion TEXT NOT NULL,
                    resultado TEXT NOT NULL,
                    fecha TEXT NOT NULL
                )
            """)

    def guardar_operacion(self, expresion: str, resultado: str) -> None:
        if not expresion or resultado == "Error":
            return
        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._conectar() as conn:
            conn.execute(
                "INSERT INTO historial (expresion, resultado, fecha) VALUES (?, ?, ?)",
                (expresion, resultado, fecha_actual),
            )

    def obtener_ultimas(self, limite: int = 15) -> list[tuple]:
        with self._conectar() as conn:
            cursor = conn.execute(
                "SELECT expresion, resultado, fecha FROM historial ORDER BY id DESC LIMIT ?",
                (limite,),
            )
            return cursor.fetchall()

    def limpiar_historial(self) -> None:
        with self._conectar() as conn:
            conn.execute("DELETE FROM historial")
