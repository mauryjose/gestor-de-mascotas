from app.database import get_connection
from passlib.hash import argon2
import uuid

# ========== USUARIOS ==========
def crear_usuario(nombre, email, password, role='owner'):
    hashed = argon2.hash(password)
    token = str(uuid.uuid4())
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO users (name, email, password_hash, role, verification_token) VALUES (%s,%s,%s,%s,%s)",
            (nombre, email, hashed, role, token)
        )

    conn.close()
    return token

def verificar_usuario(token):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT id,email,name FROM users WHERE verification_token=%s", (token,))
        user = cur.fetchone()
        if user:
            cur.execute("UPDATE users SET verified=1, verification_token=NULL WHERE id=%s", (user["id"],))
    conn.close()
    return user

def autenticar(email, password):
    user = obtener_usuario_por_email(email)
    if not user or not argon2.verify(password, user["password_hash"]):
        return None
    return user

def obtener_usuario_por_email(email):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cur.fetchone()
    conn.close()
    return user

def obtener_usuario_por_id(user_id):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM users WHERE id=%s", (user_id,))
        user = cur.fetchone()
    conn.close()
    return user

def obtener_usuarios():
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT id,name,email,role,verified,created_at FROM users")
        users = cur.fetchall()
    conn.close()
    return users

def eliminar_usuario(user_id):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM users WHERE id=%s", (user_id,))
    conn.close()

# ========== MASCOTAS ==========
def crear_mascota(name, species, breed, age, owner_id, image_url=None):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO pets (name,species,breed,age,owner_id,image_url) VALUES (%s,%s,%s,%s,%s,%s)",
            (name, species, breed, age, owner_id, image_url)
        )
        pet_id = cur.lastrowid
    conn.close()
    return pet_id

def obtener_mascotas(user_id=None, role=None):
    conn = get_connection()
    with conn.cursor() as cur:
        if role == 'owner':
            cur.execute("""
                SELECT p.*, u.name AS owner_name 
                FROM pets p 
                JOIN users u ON p.owner_id=u.id 
                WHERE p.owner_id=%s
            """, (user_id,))
        else:
            cur.execute("""
                SELECT p.*, u.name AS owner_name 
                FROM pets p 
                JOIN users u ON p.owner_id=u.id
            """)
        pets = cur.fetchall()
    conn.close()
    return pets

def obtener_mascota(pet_id):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT p.*, u.name AS owner_name, u.email AS owner_email
            FROM pets p 
            JOIN users u ON p.owner_id=u.id 
            WHERE p.id=%s
        """, (pet_id,))
        pet = cur.fetchone()
    conn.close()
    return pet

def actualizar_mascota(pet_id, name=None, species=None, breed=None, age=None, status=None):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("""
            UPDATE pets 
            SET name=COALESCE(%s,name), species=COALESCE(%s,species), 
                breed=COALESCE(%s,breed), age=COALESCE(%s,age), status=COALESCE(%s,status)
            WHERE id=%s
        """, (name, species, breed, age, status, pet_id))
    conn.close()

def eliminar_mascota(pet_id):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM pets WHERE id=%s", (pet_id,))
    conn.close()

# ========== CITAS ==========
def crear_cita(pet_id, date, time, reason, vet_id=None):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO appointments (pet_id,vet_id,date,time,reason) VALUES (%s,%s,%s,%s,%s)",
            (pet_id, vet_id, date, time, reason)
        )
        appointment_id = cur.lastrowid
    conn.close()
    return appointment_id

def obtener_citas(user_id=None, role=None):
    conn = get_connection()
    with conn.cursor() as cur:
        if role == 'owner':
            cur.execute("""
                SELECT a.*, p.name AS pet_name, v.name AS vet_name, u.email AS owner_email, u.name AS owner_name
                FROM appointments a
                JOIN pets p ON a.pet_id=p.id
                JOIN users u ON p.owner_id=u.id
                LEFT JOIN users v ON a.vet_id=v.id
                WHERE p.owner_id=%s
                ORDER BY a.date DESC, a.time DESC
            """, (user_id,))
        elif role == 'veterinarian':
            cur.execute("""
                SELECT a.*, p.name AS pet_name, v.name AS vet_name, u.email AS owner_email, u.name AS owner_name
                FROM appointments a
                JOIN pets p ON a.pet_id=p.id
                JOIN users u ON p.owner_id=u.id
                LEFT JOIN users v ON a.vet_id=v.id
                WHERE a.vet_id=%s OR a.vet_id IS NULL
                ORDER BY a.date DESC, a.time DESC
            """, (user_id,))
        else:
            cur.execute("""
                SELECT a.*, p.name AS pet_name, v.name AS vet_name, u.email AS owner_email, u.name AS owner_name
                FROM appointments a
                JOIN pets p ON a.pet_id=p.id
                JOIN users u ON p.owner_id=u.id
                LEFT JOIN users v ON a.vet_id=v.id
                ORDER BY a.date DESC, a.time DESC
            """)
        citas = cur.fetchall()
    conn.close()
    return citas

def obtener_cita(appointment_id):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT a.*, p.name AS pet_name, v.name AS vet_name, u.email AS owner_email, u.name AS owner_name
            FROM appointments a
            JOIN pets p ON a.pet_id=p.id
            JOIN users u ON p.owner_id=u.id
            LEFT JOIN users v ON a.vet_id=v.id
            WHERE a.id=%s
        """, (appointment_id,))
        cita = cur.fetchone()
    conn.close()
    return cita

def actualizar_cita(appointment_id, vet_id=None, status=None, date=None, time=None):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("""
            UPDATE appointments 
            SET vet_id=COALESCE(%s,vet_id), status=COALESCE(%s,status),
                date=COALESCE(%s,date), time=COALESCE(%s,time)
            WHERE id=%s
        """, (vet_id, status, date, time, appointment_id))
    conn.close()

def eliminar_cita(appointment_id):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM appointments WHERE id=%s", (appointment_id,))
    conn.close()

# ========== REGISTROS MÉDICOS ==========
def crear_registro_medico(pet_id, vet_id, diagnosis, treatment, weight=None, temperature=None, notes=None, next_visit=None, appointment_id=None):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO medical_records 
            (pet_id,vet_id,diagnosis,treatment,weight,temperature,notes,next_visit,appointment_id)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (pet_id, vet_id, diagnosis, treatment, weight, temperature, notes, next_visit, appointment_id))
        record_id = cur.lastrowid
    conn.close()
    return record_id

def obtener_registros_medicos(user_id=None, role=None, pet_id=None):
    conn = get_connection()
    with conn.cursor() as cur:
        if pet_id:
            cur.execute("""
                SELECT m.*, p.name AS pet_name, v.name AS vet_name
                FROM medical_records m
                JOIN pets p ON m.pet_id=p.id
                LEFT JOIN users v ON m.vet_id=v.id
                WHERE m.pet_id=%s
                ORDER BY m.created_at DESC
            """, (pet_id,))
        elif role == 'owner':
            cur.execute("""
                SELECT m.*, p.name AS pet_name, v.name AS vet_name
                FROM medical_records m
                JOIN pets p ON m.pet_id=p.id
                LEFT JOIN users v ON m.vet_id=v.id
                WHERE p.owner_id=%s
                ORDER BY m.created_at DESC
            """, (user_id,))
        else:
            cur.execute("""
                SELECT m.*, p.name AS pet_name, v.name AS vet_name
                FROM medical_records m
                JOIN pets p ON m.pet_id=p.id
                LEFT JOIN users v ON m.vet_id=v.id
                ORDER BY m.created_at DESC
            """)
        records = cur.fetchall()
    conn.close()
    return records

def obtener_registro_medico(record_id):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT m.*, p.name AS pet_name, v.name AS vet_name, p.owner_id, u.email AS owner_email, u.name AS owner_name
            FROM medical_records m
            JOIN pets p ON m.pet_id=p.id
            JOIN users u ON p.owner_id=u.id
            LEFT JOIN users v ON m.vet_id=v.id
            WHERE m.id=%s
        """, (record_id,))
        record = cur.fetchone()
    conn.close()
    return record

def actualizar_registro_medico(record_id, diagnosis=None, treatment=None, weight=None, temperature=None, notes=None, next_visit=None):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("""
            UPDATE medical_records 
            SET diagnosis=COALESCE(%s,diagnosis), treatment=COALESCE(%s,treatment),
                weight=COALESCE(%s,weight), temperature=COALESCE(%s,temperature),
                notes=COALESCE(%s,notes), next_visit=COALESCE(%s,next_visit)
            WHERE id=%s
        """, (diagnosis, treatment, weight, temperature, notes, next_visit, record_id))
    conn.close()

def eliminar_registro_medico(record_id):
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM medical_records WHERE id=%s", (record_id,))
    conn.close()