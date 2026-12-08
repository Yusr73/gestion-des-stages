import os
import tempfile

# Base SQLite jetable pour les tests : doit être définie AVANT l'import de l'application
os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
