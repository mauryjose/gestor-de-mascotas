from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, date, time

# ========== USERS ==========
class UserBase(BaseModel):
    name: str
    email: EmailStr
    role: str

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    verified: bool
    created_at: datetime

# ========== PETS ==========
class PetBase(BaseModel):
    name: str
    species: str
    breed: Optional[str] = None
    age: Optional[float] = None
    image_url: Optional[str] = None

class PetCreate(PetBase):
    owner_id: int

class PetUpdate(BaseModel):
    name: Optional[str] = None
    species: Optional[str] = None
    breed: Optional[str] = None
    age: Optional[float] = None
    status: Optional[str] = None
    image_url: Optional[str] = None

class PetResponse(PetBase):
    id: int
    owner_id: int
    owner_name: str
    status: str
    created_at: datetime
    updated_at: datetime

# ========== APPOINTMENTS ==========
class AppointmentBase(BaseModel):
    pet_id: int
    date: date
    time: time
    reason: str

class AppointmentCreate(AppointmentBase):
    vet_id: Optional[int] = None

class AppointmentUpdate(BaseModel):
    vet_id: Optional[int] = None
    date: Optional[date] = None
    time: Optional[time] = None
    reason: Optional[str] = None
    status: Optional[str] = None

class AppointmentResponse(AppointmentBase):
    id: int
    vet_id: Optional[int]
    pet_name: str
    vet_name: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime

# ========== MEDICAL RECORDS ==========
class MedicalRecordBase(BaseModel):
    pet_id: int
    diagnosis: str
    treatment: str

class MedicalRecordCreate(MedicalRecordBase):
    weight: Optional[float] = None
    temperature: Optional[float] = None
    notes: Optional[str] = None
    next_visit: Optional[date] = None
    appointment_id: Optional[int] = None

class MedicalRecordUpdate(BaseModel):
    diagnosis: Optional[str] = None
    treatment: Optional[str] = None
    weight: Optional[float] = None
    temperature: Optional[float] = None
    notes: Optional[str] = None
    next_visit: Optional[date] = None

class MedicalRecordResponse(MedicalRecordBase):
    id: int
    vet_id: Optional[int]
    pet_name: str
    vet_name: Optional[str]
    weight: Optional[float]
    temperature: Optional[float]
    notes: Optional[str]
    next_visit: Optional[date]
    appointment_id: Optional[int]
    created_at: datetime
    updated_at: datetime