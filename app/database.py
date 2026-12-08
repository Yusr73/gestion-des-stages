"""Accès SQLite (bibliothèque standard) : les données survivent aux redémarrages."""
import os
import sqlite3

from dotenv import load_dotenv

load_dotenv()

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS offres (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titre TEXT NOT NULL,
    description TEXT NOT NULL,
    entreprise TEXT NOT NULL,
    date_limite TEXT NOT NULL,
    auteur_id INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS candidatures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    etudiant TEXT NOT NULL,
    etudiant_id INTEGER,
    offre TEXT NOT NULL,
    offre_id INTEGER,
    statut TEXT NOT NULL,
    cv TEXT,
    lettre TEXT
);
CREATE TABLE IF NOT EXISTS fichiers (
    candidature_id INTEGER PRIMARY KEY,
    cv BLOB NOT NULL,
    lettre BLOB NOT NULL
);
CREATE TABLE IF NOT EXISTS stage_encadrants (
    candidature_id INTEGER PRIMARY KEY,
    encadrant_id INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS rapports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    candidature_id INTEGER NOT NULL,
    etudiant_id INTEGER NOT NULL,
    version INTEGER NOT NULL,
    nom_fichier TEXT NOT NULL,
    statut TEXT NOT NULL,
    date_depot TEXT NOT NULL,
    UNIQUE (candidature_id, version)
);
CREATE TABLE IF NOT EXISTS rapport_fichiers (
    rapport_id INTEGER PRIMARY KEY,
    contenu BLOB NOT NULL
);
CREATE TABLE IF NOT EXISTS journal_entrees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    candidature_id INTEGER NOT NULL,
    etudiant_id INTEGER NOT NULL,
    date_entree TEXT NOT NULL,
    contenu TEXT NOT NULL
);
"""


def get_connection() -> sqlite3.Connection:
    """Nouvelle connexion à chaque appel (sûr avec les threads de FastAPI)."""
    conn = sqlite3.connect(os.getenv("DATABASE_PATH", "stages.db"))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript(SCHEMA)


def fetch_one(query: str, params: tuple = ()):
    conn = get_connection()
    try:
        row = conn.execute(query, params).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def fetch_all(query: str, params: tuple = ()) -> list[dict]:
    conn = get_connection()
    try:
        return [dict(r) for r in conn.execute(query, params).fetchall()]
    finally:
        conn.close()


def execute(query: str, params: tuple = ()) -> int:
    """Exécute une écriture et retourne l'id de la ligne insérée."""
    conn = get_connection()
    try:
        with conn:
            return conn.execute(query, params).lastrowid
    finally:
        conn.close()
