"""Adaptador de la unidad 04. El turno de la 03 solo cambia el estado de tareas existentes."""
from .contrato import validar


class AlmacenTurnoSQLite:
    def __init__(self, db):
        self.db = db

    def leer(self):
        tareas = self.db.execute(
            "SELECT id, title, priority, completed, taller_id FROM tareas ORDER BY id"
        )
        talleres = self.db.execute("SELECT id, nombre FROM talleres ORDER BY id")
        return validar({
            "tareas": [
                dict(id=n, title=t, priority=p, completed=bool(c), taller_id=ref)
                for n, t, p, c, ref in tareas
            ],
            "talleres": [dict(id=codigo, nombre=nombre) for codigo, nombre in talleres],
        })

    def guardar(self, documento):
        # El turno solo puede completar. Rechaza otros cambios en lugar de perderlos.
        validar(documento)
        esperado = self.leer()
        cambios = []
        for anterior, nueva in zip(esperado["tareas"], documento["tareas"]):
            if nueva["completed"] and not anterior["completed"]:
                anterior["completed"] = True
                cambios.append((anterior["id"],))
        if esperado != documento:
            raise ValueError("Este turno solo admite completar tareas.")
        self.db.executemany("UPDATE tareas SET completed = 1 WHERE id = ?", cambios)
