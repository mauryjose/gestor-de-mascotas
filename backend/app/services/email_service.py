import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import settings

def enviar_email(to_email: str, subject: str, html_body: str):
    """Envía un correo HTML"""
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = settings.EMAIL_FROM
        msg['To'] = to_email
        
        html_part = MIMEText(html_body, 'html')
        msg.attach(html_part)
        
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.EMAIL_FROM, to_email, msg.as_string())
        
        return True
    except Exception as e:
        print(f"Error al enviar email: {e}")
        return False

# ========== TEMPLATES DE CORREOS ==========

def email_verificacion(nombre: str, token: str) -> str:
    """Template para verificación de cuenta"""
    link = f"{settings.FRONTEND_URL}/pages/verificar-email.html?token={token}"
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px; }}
            .container {{ max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; }}
            .header {{ text-align: center; color: #0d6efd; }}
            .button {{ display: inline-block; background-color: #0d6efd; color: white; padding: 12px 30px; 
                      text-decoration: none; border-radius: 5px; margin: 20px 0; }}
            .footer {{ text-align: center; color: #666; font-size: 12px; margin-top: 30px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1 class="header">🐾 Bienvenido a Pet Manager</h1>
            <p>Hola <strong>{nombre}</strong>,</p>
            <p>Gracias por registrarte en nuestro sistema de gestión veterinaria.</p>
            <p>Para activar tu cuenta, haz clic en el siguiente botón:</p>
            <div style="text-align: center;">
                <a href="{link}" class="button">Verificar mi cuenta</a>
            </div>
            <p>O copia y pega este enlace en tu navegador:</p>
            <p style="word-break: break-all; color: #0d6efd;">{link}</p>
            <div class="footer">
                <p>Si no solicitaste esta cuenta, ignora este correo.</p>
                <p>© 2025 Pet Manager - Sistema de Gestión Veterinaria</p>
            </div>
        </div>
    </body>
    </html>
    """

def email_cuenta_verificada(nombre: str) -> str:
    """Template para cuenta verificada"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px; }}
            .container {{ max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; }}
            .header {{ text-align: center; color: #198754; }}
            .icon {{ font-size: 50px; text-align: center; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="icon">✅</div>
            <h1 class="header">¡Cuenta Verificada!</h1>
            <p>Hola <strong>{nombre}</strong>,</p>
            <p>Tu cuenta ha sido verificada exitosamente. Ya puedes iniciar sesión y comenzar a usar Pet Manager.</p>
            <p>Gracias por confiar en nosotros para el cuidado de tus mascotas.</p>
            <div style="text-align: center; margin-top: 30px; color: #666; font-size: 12px;">
                <p>© 2025 Pet Manager</p>
            </div>
        </div>
    </body>
    </html>
    """

def email_cita_creada(owner_name: str, pet_name: str, date: str, time: str, reason: str) -> str:
    """Template para nueva cita"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px; }}
            .container {{ max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; }}
            .header {{ text-align: center; color: #0d6efd; }}
            .info-box {{ background-color: #e7f3ff; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1 class="header">📅 Nueva Cita Agendada</h1>
            <p>Hola <strong>{owner_name}</strong>,</p>
            <p>Tu cita para <strong>{pet_name}</strong> ha sido agendada exitosamente.</p>
            <div class="info-box">
                <p><strong>📅 Fecha:</strong> {date}</p>
                <p><strong>🕐 Hora:</strong> {time}</p>
                <p><strong>📋 Motivo:</strong> {reason}</p>
            </div>
            <p>Te recomendamos llegar 10 minutos antes de tu cita.</p>
            <div style="text-align: center; margin-top: 30px; color: #666; font-size: 12px;">
                <p>© 2025 Pet Manager</p>
            </div>
        </div>
    </body>
    </html>
    """

def email_cita_asignada(owner_name: str, pet_name: str, vet_name: str, date: str, time: str) -> str:
    """Template para cita asignada a veterinario"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px; }}
            .container {{ max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; }}
            .header {{ text-align: center; color: #198754; }}
            .info-box {{ background-color: #d1f2eb; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1 class="header">👨‍⚕️ Veterinario Asignado</h1>
            <p>Hola <strong>{owner_name}</strong>,</p>
            <p>Tu cita para <strong>{pet_name}</strong> ha sido asignada al Dr./Dra. <strong>{vet_name}</strong>.</p>
            <div class="info-box">
                <p><strong>👨‍⚕️ Veterinario:</strong> {vet_name}</p>
                <p><strong>📅 Fecha:</strong> {date}</p>
                <p><strong>🕐 Hora:</strong> {time}</p>
            </div>
            <div style="text-align: center; margin-top: 30px; color: #666; font-size: 12px;">
                <p>© 2025 Pet Manager</p>
            </div>
        </div>
    </body>
    </html>
    """

def email_registro_medico(owner_name: str, pet_name: str, vet_name: str, diagnosis: str, treatment: str) -> str:
    """Template para nuevo registro médico"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px; }}
            .container {{ max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; }}
            .header {{ text-align: center; color: #198754; }}
            .info-box {{ background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #198754; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1 class="header">📋 Nuevo Registro Médico</h1>
            <p>Hola <strong>{owner_name}</strong>,</p>
            <p>Se ha creado un nuevo registro médico para <strong>{pet_name}</strong>.</p>
            <div class="info-box">
                <p><strong>👨‍⚕️ Veterinario:</strong> {vet_name}</p>
                <p><strong>🔍 Diagnóstico:</strong> {diagnosis}</p>
                <p><strong>💊 Tratamiento:</strong> {treatment}</p>
            </div>
            <p>Puedes ver el historial completo en tu panel de usuario.</p>
            <div style="text-align: center; margin-top: 30px; color: #666; font-size: 12px;">
                <p>© 2025 Pet Manager</p>
            </div>
        </div>
    </body>
    </html>
    """

def email_recordatorio_cita(owner_name: str, pet_name: str, date: str, time: str, vet_name: str) -> str:
    """Template para recordatorio de cita (24h antes)"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px; }}
            .container {{ max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; }}
            .header {{ text-align: center; color: #ffc107; }}
            .info-box {{ background-color: #fff3cd; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1 class="header">⏰ Recordatorio de Cita</h1>
            <p>Hola <strong>{owner_name}</strong>,</p>
            <p>Te recordamos que mañana tienes una cita para <strong>{pet_name}</strong>.</p>
            <div class="info-box">
                <p><strong>📅 Fecha:</strong> {date}</p>
                <p><strong>🕐 Hora:</strong> {time}</p>
                <p><strong>👨‍⚕️ Veterinario:</strong> {vet_name}</p>
            </div>
            <p>Por favor llega 10 minutos antes. ¡Te esperamos!</p>
            <div style="text-align: center; margin-top: 30px; color: #666; font-size: 12px;">
                <p>© 2025 Pet Manager</p>
            </div>
        </div>
    </body>
    </html>
    """