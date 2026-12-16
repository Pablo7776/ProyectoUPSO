#!/bin/bash
# =====================================================================
# iniciar.sh: levanta todo el sistema con un solo comando (Linux)
#   1. Base de datos (XAMPP)
#   2. Frontend en http://localhost:8000
#   3. API en http://localhost:5000
# Uso:  ./iniciar.sh      (se corta todo con Ctrl+C)
# =====================================================================

cd "$(dirname "$0")"

echo "1) Iniciando la base de datos (XAMPP)..."
sudo /opt/lampp/lampp start

echo "2) Iniciando el frontend en http://localhost:8000 ..."
(cd frontend && python3 -m http.server 8000 > /dev/null 2>&1) &
FRONTEND_PID=$!

# Al cortar con Ctrl+C, también se apaga el servidor del frontend
trap "kill $FRONTEND_PID 2>/dev/null; echo; echo 'Frontend detenido.'" EXIT

echo "3) Iniciando la API en http://localhost:5000 ..."
echo
echo "   Abrí en el navegador:"
echo "     Usuarios:  http://localhost:8000/"
echo "     Comercios: http://localhost:8000/admin/"
echo
source .venv/bin/activate
python main.py
