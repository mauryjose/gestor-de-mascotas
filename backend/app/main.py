from fastapi import FastAPI, Depends, HTTPException, Form, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
from app.config import settings
from app import models, auth
from app.auth import get_current_user
from app.services import email_service
import os
import uuid
import io
from datetime import datetime

app = FastAPI(title="Pet Manager API", version="1.0")

base_dir = os.path.dirname(os.path.dirname(__file__))
static_dir = os.path.join(base_dir, "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

origins = ["http://127.0.0.1:8001", settings.FRONTEND_URL] if settings.FRONTEND_URL else ["http://127.0.0.1:8001"]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

# ========== AUTH ==========
@app.post("/api/register")
def register(name: str = Form(...), email: str = Form(...), password: str = Form(...)):
    if models.obtener_usuario_por_email(email):
        raise HTTPException(status_code=400, detail="Email ya registrado")
    
    # Siempre crear como owner por seguridad; roles elevados se asignan por admin
    token = models.crear_usuario(name, email, password)
    
    html = email_service.email_verificacion(name, token)
    email_service.enviar_email(email, "Verifica tu cuenta - Pet Manager", html)
    
    return {"message": "Usuario creado. Revisa tu correo para verificar tu cuenta"}

@app.get("/api/verify-email")
def verify_email(token: str):
    user = models.verificar_usuario(token)
    if not user:
        raise HTTPException(status_code=400, detail="Token inválido")
    
    html = email_service.email_cuenta_verificada(user["name"])
    email_service.enviar_email(user["email"], "Cuenta verificada - Pet Manager", html)
    
    return {"message": "Cuenta verificada"}

@app.post("/api/login")
def login(email: str = Form(...), password: str = Form(...)):
    user = models.obtener_usuario_por_email(email)
    if not user:
        raise HTTPException(status_code=404, detail="Email no registrado")
    authenticated = models.autenticar(email, password)
    if not authenticated:
        raise HTTPException(status_code=401, detail="Contraseña incorrecta")
    if not authenticated.get("verified", False):
        raise HTTPException(status_code=403, detail="Cuenta no verificada")
    
    token = auth.create_access_token({
        "user_id": authenticated["id"],
        "email": authenticated["email"],
        "role": authenticated["role"]
    })
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": authenticated["id"],
            "name": authenticated["name"],
            "email": authenticated["email"],
            "role": authenticated["role"]
        }
    }

# ========== USUARIOS (ADMIN) ==========
@app.get("/api/users")
def get_users(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Solo admin")
    return models.obtener_usuarios()

@app.delete("/api/users/{user_id}")
def delete_user(user_id: int, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Solo admin")
    models.eliminar_usuario(user_id)
    return {"message": "Usuario eliminado"}

# ========== MASCOTAS ==========
@app.post("/api/pets")
def create_pet(
    name: str = Form(...),
    species: str = Form(...),
    breed: str = Form(None),
    age: float = Form(None),
    image_url: str = Form(None),
    image_file: UploadFile = File(None),
    current_user: dict = Depends(get_current_user)
):
    owner_id = current_user["id"] if current_user["role"] == "owner" else None
    if not owner_id:
        raise HTTPException(status_code=403, detail="Solo owners pueden crear mascotas")

    final_image_url = image_url
    if image_file is not None:
        pets_dir = os.path.join(static_dir, "pets")
        os.makedirs(pets_dir, exist_ok=True)
        original_name = image_file.filename or "image.jpg"
        ext = os.path.splitext(original_name)[1] or ".jpg"
        filename = f"{uuid.uuid4()}{ext}"
        file_path = os.path.join(pets_dir, filename)
        with open(file_path, "wb") as f:
            f.write(image_file.file.read())
        final_image_url = f"/static/pets/{filename}"

    models.crear_mascota(name, species, breed, age, owner_id, final_image_url)
    return {"message": "Mascota creada"}

@app.get("/api/pets")
def get_pets(current_user: dict = Depends(get_current_user)):
    return models.obtener_mascotas(current_user["id"], current_user["role"])

@app.get("/api/pets/{pet_id}")
def get_pet(pet_id: int, current_user: dict = Depends(get_current_user)):
    pet = models.obtener_mascota(pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")
    if current_user["role"] == "owner" and pet["owner_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="No es tu mascota")
    return pet

@app.put("/api/pets/{pet_id}")
def update_pet(
    pet_id: int,
    name: str = Form(None),
    species: str = Form(None),
    breed: str = Form(None),
    age: float = Form(None),
    status: str = Form(None),
    current_user: dict = Depends(get_current_user)
):
    pet = models.obtener_mascota(pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")
    
    if current_user["role"] == "owner" and pet["owner_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="No es tu mascota")
    
    if status and current_user["role"] not in ["veterinarian", "admin"]:
        raise HTTPException(status_code=403, detail="Solo vet puede cambiar status")
    
    models.actualizar_mascota(pet_id, name, species, breed, age, status)
    return {"message": "Mascota actualizada"}

@app.delete("/api/pets/{pet_id}")
def delete_pet(pet_id: int, current_user: dict = Depends(get_current_user)):
    pet = models.obtener_mascota(pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")
    if current_user["role"] not in ["owner", "admin"] or (current_user["role"] == "owner" and pet["owner_id"] != current_user["id"]):
        raise HTTPException(status_code=403, detail="Sin permisos")
    models.eliminar_mascota(pet_id)
    return {"message": "Mascota eliminada"}

# ========== CITAS ==========
@app.post("/api/appointments")
def create_appointment(
    pet_id: int = Form(...),
    date: str = Form(...),
    time: str = Form(...),
    reason: str = Form(...),
    vet_id: int = Form(None),
    current_user: dict = Depends(get_current_user)
):
    pet = models.obtener_mascota(pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")
    if current_user["role"] == "owner" and pet["owner_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="No es tu mascota")
    
    appointment_id = models.crear_cita(pet_id, date, time, reason, vet_id)
    
    html = email_service.email_cita_creada(pet["owner_name"], pet["name"], date, time, reason)
    email_service.enviar_email(pet["owner_email"], "Nueva cita agendada - Pet Manager", html)
    
    return {"message": "Cita creada"}

@app.get("/api/appointments")
def get_appointments(current_user: dict = Depends(get_current_user)):
    return models.obtener_citas(current_user["id"], current_user["role"])

@app.get("/api/appointments/{appointment_id}")
def get_appointment(appointment_id: int, current_user: dict = Depends(get_current_user)):
    cita = models.obtener_cita(appointment_id)
    if not cita:
        raise HTTPException(status_code=404, detail="Cita no encontrada")
    return cita

@app.put("/api/appointments/{appointment_id}")
def update_appointment(
    appointment_id: int,
    vet_id: int = Form(None),
    status: str = Form(None),
    date: str = Form(None),
    time: str = Form(None),
    current_user: dict = Depends(get_current_user)
):
    cita = models.obtener_cita(appointment_id)
    if not cita:
        raise HTTPException(status_code=404, detail="Cita no encontrada")
    
    if status and current_user["role"] not in ["veterinarian", "admin"]:
        raise HTTPException(status_code=403, detail="Solo vet puede cambiar status")
    
    old_vet_id = cita.get("vet_id")
    models.actualizar_cita(appointment_id, vet_id, status, date, time)
    
    if vet_id and vet_id != old_vet_id:
        vet = models.obtener_usuario_por_id(vet_id)
        if vet:
            html = email_service.email_cita_asignada(
                cita["owner_name"], 
                cita["pet_name"], 
                vet["name"], 
                cita["date"], 
                cita["time"]
            )
            email_service.enviar_email(cita["owner_email"], "Veterinario asignado - Pet Manager", html)
    
    return {"message": "Cita actualizada"}

@app.delete("/api/appointments/{appointment_id}")
def delete_appointment(appointment_id: int, current_user: dict = Depends(get_current_user)):
    models.eliminar_cita(appointment_id)
    return {"message": "Cita eliminada"}

# ========== REGISTROS MÉDICOS ==========
@app.post("/api/medical-records")
def create_medical_record(
    pet_id: int = Form(...),
    diagnosis: str = Form(...),
    treatment: str = Form(...),
    weight: float = Form(None),
    temperature: float = Form(None),
    notes: str = Form(None),
    next_visit: str = Form(None),
    appointment_id: int = Form(None),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["veterinarian", "admin"]:
        raise HTTPException(status_code=403, detail="Solo vet puede crear registros")
    
    record_id = models.crear_registro_medico(pet_id, current_user["id"], diagnosis, treatment, weight, temperature, notes, next_visit, appointment_id)
    
    record = models.obtener_registro_medico(record_id)
    if record:
        html = email_service.email_registro_medico(
            record["owner_name"],
            record["pet_name"],
            record["vet_name"],
            diagnosis,
            treatment
        )
        email_service.enviar_email(record["owner_email"], "Nuevo registro médico - Pet Manager", html)
    
    return {"message": "Registro médico creado"}

@app.get("/api/medical-records")
def get_medical_records(current_user: dict = Depends(get_current_user)):
    return models.obtener_registros_medicos(current_user["id"], current_user["role"])

@app.get("/api/medical-records/pet/{pet_id}")
def get_pet_medical_records(pet_id: int, current_user: dict = Depends(get_current_user)):
    pet = models.obtener_mascota(pet_id)
    if not pet:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")
    if current_user["role"] == "owner" and pet["owner_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="No es tu mascota")
    
    return models.obtener_registros_medicos(pet_id=pet_id)

@app.get("/api/medical-records/{record_id}")
def get_medical_record(record_id: int, current_user: dict = Depends(get_current_user)):
    record = models.obtener_registro_medico(record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Registro no encontrado")
    return record

@app.put("/api/medical-records/{record_id}")
def update_medical_record(
    record_id: int,
    diagnosis: str = Form(None),
    treatment: str = Form(None),
    weight: float = Form(None),
    temperature: float = Form(None),
    notes: str = Form(None),
    next_visit: str = Form(None),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["veterinarian", "admin"]:
        raise HTTPException(status_code=403, detail="Solo vet puede editar registros")
    
    record = models.obtener_registro_medico(record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Registro no encontrado")
    
    if current_user["role"] == "veterinarian" and record["vet_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="No es tu registro")
    
    models.actualizar_registro_medico(record_id, diagnosis, treatment, weight, temperature, notes, next_visit)
    return {"message": "Registro actualizado"}

@app.delete("/api/medical-records/{record_id}")
def delete_medical_record(record_id: int, current_user: dict = Depends(get_current_user)):
    if current_user["rol"] not in ["veterinarian", "admin"]:
        raise HTTPException(status_code=403, detail="Solo vet puede eliminar registros")
    
    record = models.obtener_registro_medico(record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Registro no encontrado")
    
    if current_user["rol"] == "veterinarian" and record["vet_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="No es tu registro")
    
    models.eliminar_registro_medico(record_id)
    return {"message": "Registro eliminado"}

@app.get("/api/admin/report.pdf")
def generate_admin_report(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Solo admin")

    # Obtener datos
    users = models.obtener_usuarios()
    pets = models.obtener_mascotas()
    appointments = models.obtener_citas()
    
    # Obtener registros médicos si la función existe
    try:
        records = models.obtener_registros_medicos()
    except:
        records = []

    buffer = io.BytesIO()

    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    except ImportError:
        raise HTTPException(status_code=500, detail="Reportlab no está instalado en el servidor")

    # Configuración del documento
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    
    # Estilos personalizados
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=30,
        alignment=1  # 0=izq, 1=centro, 2=derecha
    )
    
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Heading2'],
        fontSize=12,
        spaceAfter=15
    )

    # Título
    elements.append(Paragraph("Reporte Administrativo - Pet Manager", title_style))
    
    # Información de generación
    elements.append(Paragraph(f"Generado el: {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles['Normal']))
    elements.append(Paragraph(f"Generado por: {current_user['name']} ({current_user['email']})", styles['Normal']))
    elements.append(Spacer(1, 30))

    # Resumen general
    elements.append(Paragraph("Resumen General", subtitle_style))
    
    # Crear tabla de resumen
    summary_data = [
        ["Total de Usuarios", len(users)],
        ["Total de Mascotas", len(pets)],
        ["Total de Citas", len(appointments)],
        ["Total de Registros Médicos", len(records)]
    ]
    
    summary_table = Table(summary_data, colWidths=[300, 200])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    elements.append(summary_table)
    elements.append(Spacer(1, 30))

    # Sección de Usuarios
    elements.append(Paragraph("Usuarios Registrados", subtitle_style))
    if users:
        users_data = [["ID", "Nombre", "Email", "Rol", "Verificado"]]
        for user in users[:10]:  # Mostrar solo los primeros 10 usuarios
            users_data.append([
                str(user.get('id', '')),
                user.get('name', ''),
                user.get('email', ''),
                user.get('role', ''),
                'Sí' if user.get('verified') else 'No'
            ])
        
        users_table = Table(users_data, colWidths=[50, 150, 200, 100, 70])
        users_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8)
        ]))
        elements.append(users_table)
        if len(users) > 10:
            elements.append(Paragraph(f"... y {len(users) - 10} usuarios más", styles['Italic']))
    else:
        elements.append(Paragraph("No hay usuarios registrados", styles['Italic']))
    
    elements.append(Spacer(1, 20))

    # Sección de Mascotas
    elements.append(Paragraph("Mascotas Registradas", subtitle_style))
    if pets:
        pets_data = [["ID", "Nombre", "Especie", "Raza", "Edad"]]
        for pet in pets[:10]:  # Mostrar solo las primeras 10 mascotas
            pets_data.append([
                str(pet.get('id', '')),
                pet.get('name', ''),
                pet.get('species', ''),
                pet.get('breed', '') or 'No especificada',
                str(pet.get('age', '')) if pet.get('age') is not None else ''
            ])
        
        pets_table = Table(pets_data, colWidths=[50, 100, 100, 150, 50])
        pets_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8)
        ]))
        elements.append(pets_table)
        if len(pets) > 10:
            elements.append(Paragraph(f"... y {len(pets) - 10} mascotas más", styles['Italic']))
    else:
        elements.append(Paragraph("No hay mascotas registradas", styles['Italic']))
    
    # Construir el PDF
    doc.build(elements)
    buffer.seek(0)
    
    # Configurar la respuesta
    filename = f"reporte_admin_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@app.get("/")
def root():
    return {"message": "🐾 Pet Manager API funcionando"}