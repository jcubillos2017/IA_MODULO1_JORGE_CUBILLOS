"""
Recrea manualmente la base de datos temporal (tablas + usuarios semilla).

Normalmente NO es necesario: el backend ya lo hace solo en cada arranque.
Útil para scripts o pruebas fuera del servidor. Ojo: borra todos los datos.
"""
from app.db.bootstrap import inicializar_bd


if __name__ == "__main__":
    inicializar_bd()
