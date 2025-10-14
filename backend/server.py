from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# ============= MODELS =============

class DeviceRegistration(BaseModel):
    device_id: str
    device_name: str
    mode: str  # "parent" or "child"
    parent_device_id: Optional[str] = None

class Device(BaseModel):
    device_id: str
    device_name: str
    mode: str
    parent_device_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_active: datetime = Field(default_factory=datetime.utcnow)

class LocationUpdate(BaseModel):
    device_id: str
    latitude: float
    longitude: float
    accuracy: Optional[float] = None
    speed: Optional[float] = None
    heading: Optional[float] = None

class Location(BaseModel):
    device_id: str
    latitude: float
    longitude: float
    accuracy: Optional[float] = None
    speed: Optional[float] = None
    heading: Optional[float] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ContactInfo(BaseModel):
    device_id: str
    contact_id: str
    name: Optional[str] = None
    phone_numbers: List[str] = []
    emails: List[str] = []
    added_date: datetime = Field(default_factory=datetime.utcnow)

class ContactsBatch(BaseModel):
    device_id: str
    contacts: List[dict]

class MediaMetadata(BaseModel):
    device_id: str
    media_id: str
    filename: str
    media_type: str  # "photo" or "video"
    creation_time: Optional[float] = None
    modification_time: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None
    duration: Optional[float] = None
    location_latitude: Optional[float] = None
    location_longitude: Optional[float] = None

class MediaBatch(BaseModel):
    device_id: str
    media_items: List[dict]

class Geofence(BaseModel):
    device_id: str
    name: str
    latitude: float
    longitude: float
    radius: float  # in meters
    created_at: datetime = Field(default_factory=datetime.utcnow)

class GeofenceCreate(BaseModel):
    device_id: str
    name: str
    latitude: float
    longitude: float
    radius: float

class Alert(BaseModel):
    device_id: str
    alert_type: str  # "geofence_enter", "geofence_exit", "new_contact", etc.
    message: str
    data: Optional[dict] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    read: bool = False

# ============= ROUTES =============

@api_router.get("/")
async def root():
    return {"message": "Family Safety Tracker API", "status": "active"}

# Device Management
@api_router.post("/devices/register")
async def register_device(device: DeviceRegistration):
    # Check if device already exists
    existing = await db.devices.find_one({"device_id": device.device_id})
    if existing:
        # Update existing device
        await db.devices.update_one(
            {"device_id": device.device_id},
            {"$set": {
                "device_name": device.device_name,
                "mode": device.mode,
                "parent_device_id": device.parent_device_id,
                "last_active": datetime.utcnow()
            }}
        )
        return {"message": "Device updated", "device_id": device.device_id}
    
    # Create new device
    device_obj = Device(**device.dict())
    await db.devices.insert_one(device_obj.dict())
    return {"message": "Device registered", "device_id": device.device_id}

@api_router.get("/devices/{device_id}")
async def get_device(device_id: str):
    device = await db.devices.find_one({"device_id": device_id})
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    device.pop("_id", None)
    return device

@api_router.get("/devices/parent/{parent_id}/children")
async def get_child_devices(parent_id: str):
    children = await db.devices.find({"parent_device_id": parent_id}).to_list(100)
    for child in children:
        child.pop("_id", None)
    return children

# Location Tracking
@api_router.post("/locations")
async def save_location(location: LocationUpdate):
    location_obj = Location(**location.dict())
    await db.locations.insert_one(location_obj.dict())
    
    # Update device last_active
    await db.devices.update_one(
        {"device_id": location.device_id},
        {"$set": {"last_active": datetime.utcnow()}}
    )
    
    # Check geofences
    geofences = await db.geofences.find({"device_id": location.device_id}).to_list(100)
    for geofence in geofences:
        # Simple distance calculation (for demo purposes)
        # In production, use proper geospatial queries
        pass
    
    return {"message": "Location saved"}

@api_router.get("/locations/{device_id}/latest")
async def get_latest_location(device_id: str):
    location = await db.locations.find_one(
        {"device_id": device_id},
        sort=[("timestamp", -1)]
    )
    if not location:
        return None
    location.pop("_id", None)
    return location

@api_router.get("/locations/{device_id}/history")
async def get_location_history(device_id: str, limit: int = 100):
    locations = await db.locations.find(
        {"device_id": device_id}
    ).sort("timestamp", -1).limit(limit).to_list(limit)
    
    for loc in locations:
        loc.pop("_id", None)
    return locations

# Contacts Management
@api_router.post("/contacts/batch")
async def save_contacts_batch(batch: ContactsBatch):
    # Clear existing contacts for this device
    await db.contacts.delete_many({"device_id": batch.device_id})
    
    # Insert new contacts
    if batch.contacts:
        contacts_to_insert = []
        for contact in batch.contacts:
            contact_obj = ContactInfo(
                device_id=batch.device_id,
                contact_id=contact.get("id", ""),
                name=contact.get("name"),
                phone_numbers=contact.get("phoneNumbers", []),
                emails=contact.get("emails", [])
            )
            contacts_to_insert.append(contact_obj.dict())
        
        if contacts_to_insert:
            await db.contacts.insert_many(contacts_to_insert)
    
    return {"message": "Contacts saved", "count": len(batch.contacts)}

@api_router.get("/contacts/{device_id}")
async def get_contacts(device_id: str):
    contacts = await db.contacts.find({"device_id": device_id}).to_list(1000)
    for contact in contacts:
        contact.pop("_id", None)
    return contacts

# Gallery/Media Metadata
@api_router.post("/media/batch")
async def save_media_batch(batch: MediaBatch):
    # Clear existing media for this device
    await db.media.delete_many({"device_id": batch.device_id})
    
    # Insert new media metadata
    if batch.media_items:
        media_to_insert = []
        for item in batch.media_items:
            media_obj = MediaMetadata(
                device_id=batch.device_id,
                media_id=item.get("id", ""),
                filename=item.get("filename", ""),
                media_type=item.get("mediaType", "photo"),
                creation_time=item.get("creationTime"),
                modification_time=item.get("modificationTime"),
                width=item.get("width"),
                height=item.get("height"),
                duration=item.get("duration"),
                location_latitude=item.get("location", {}).get("latitude") if item.get("location") else None,
                location_longitude=item.get("location", {}).get("longitude") if item.get("location") else None
            )
            media_to_insert.append(media_obj.dict())
        
        if media_to_insert:
            await db.media.insert_many(media_to_insert)
    
    return {"message": "Media metadata saved", "count": len(batch.media_items)}

@api_router.get("/media/{device_id}")
async def get_media_metadata(device_id: str):
    media = await db.media.find({"device_id": device_id}).sort("creation_time", -1).to_list(1000)
    for item in media:
        item.pop("_id", None)
    return media

# Geofencing
@api_router.post("/geofences")
async def create_geofence(geofence: GeofenceCreate):
    geofence_obj = Geofence(**geofence.dict())
    result = await db.geofences.insert_one(geofence_obj.dict())
    return {"message": "Geofence created", "id": str(result.inserted_id)}

@api_router.get("/geofences/{device_id}")
async def get_geofences(device_id: str):
    geofences = await db.geofences.find({"device_id": device_id}).to_list(100)
    for gf in geofences:
        gf["id"] = str(gf.pop("_id"))
    return geofences

@api_router.delete("/geofences/{device_id}/{geofence_id}")
async def delete_geofence(device_id: str, geofence_id: str):
    from bson import ObjectId
    from bson.errors import InvalidId
    
    try:
        result = await db.geofences.delete_one({
            "_id": ObjectId(geofence_id),
            "device_id": device_id
        })
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Geofence not found")
        return {"message": "Geofence deleted"}
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid geofence ID format")

# Alerts
@api_router.post("/alerts")
async def create_alert(alert: Alert):
    await db.alerts.insert_one(alert.dict())
    return {"message": "Alert created"}

@api_router.get("/alerts/{device_id}")
async def get_alerts(device_id: str, unread_only: bool = False):
    query = {"device_id": device_id}
    if unread_only:
        query["read"] = False
    
    alerts = await db.alerts.find(query).sort("timestamp", -1).limit(50).to_list(50)
    for alert in alerts:
        alert["id"] = str(alert.pop("_id"))
    return alerts

@api_router.put("/alerts/{alert_id}/read")
async def mark_alert_read(alert_id: str):
    from bson import ObjectId
    from bson.errors import InvalidId
    
    try:
        result = await db.alerts.update_one(
            {"_id": ObjectId(alert_id)},
            {"$set": {"read": True}}
        )
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Alert not found")
        return {"message": "Alert marked as read"}
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid alert ID format")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
