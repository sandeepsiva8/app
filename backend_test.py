#!/usr/bin/env python3
"""
Comprehensive Backend API Tests for Family Safety Tracker
Tests all backend endpoints with realistic data and edge cases
"""

import requests
import json
import time
from datetime import datetime
import uuid

# Backend URL from frontend/.env
BASE_URL = "https://mobilesentinel.preview.emergentagent.com/api"

class FamilySafetyTrackerTests:
    def __init__(self):
        self.session = requests.Session()
        self.test_results = []
        self.parent_device_id = f"parent_{uuid.uuid4().hex[:8]}"
        self.child1_device_id = f"child1_{uuid.uuid4().hex[:8]}"
        self.child2_device_id = f"child2_{uuid.uuid4().hex[:8]}"
        
    def log_result(self, test_name, success, message, response_data=None):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message,
            "response_data": response_data
        })
        
    def test_api_health(self):
        """Test if API is accessible"""
        try:
            response = self.session.get(f"{BASE_URL}/")
            if response.status_code == 200:
                data = response.json()
                self.log_result("API Health Check", True, f"API is active: {data.get('message', 'Unknown')}")
                return True
            else:
                self.log_result("API Health Check", False, f"API returned status {response.status_code}")
                return False
        except Exception as e:
            self.log_result("API Health Check", False, f"Failed to connect: {str(e)}")
            return False
    
    def test_device_registration_flow(self):
        """Test complete device registration flow"""
        print("\n=== DEVICE REGISTRATION FLOW ===")
        
        # 1. Register parent device
        parent_data = {
            "device_id": self.parent_device_id,
            "device_name": "Sarah's iPhone 14",
            "mode": "parent",
            "parent_device_id": None
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/devices/register", json=parent_data)
            if response.status_code == 200:
                result = response.json()
                self.log_result("Register Parent Device", True, f"Parent registered: {result.get('message')}")
            else:
                self.log_result("Register Parent Device", False, f"Status {response.status_code}: {response.text}")
                return False
        except Exception as e:
            self.log_result("Register Parent Device", False, f"Exception: {str(e)}")
            return False
        
        # 2. Register first child device
        child1_data = {
            "device_id": self.child1_device_id,
            "device_name": "Emma's Samsung Galaxy",
            "mode": "child",
            "parent_device_id": self.parent_device_id
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/devices/register", json=child1_data)
            if response.status_code == 200:
                result = response.json()
                self.log_result("Register Child Device 1", True, f"Child 1 registered: {result.get('message')}")
            else:
                self.log_result("Register Child Device 1", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Register Child Device 1", False, f"Exception: {str(e)}")
        
        # 3. Register second child device
        child2_data = {
            "device_id": self.child2_device_id,
            "device_name": "Jake's iPad",
            "mode": "child",
            "parent_device_id": self.parent_device_id
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/devices/register", json=child2_data)
            if response.status_code == 200:
                result = response.json()
                self.log_result("Register Child Device 2", True, f"Child 2 registered: {result.get('message')}")
            else:
                self.log_result("Register Child Device 2", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Register Child Device 2", False, f"Exception: {str(e)}")
        
        # 4. Update existing device information
        updated_parent_data = {
            "device_id": self.parent_device_id,
            "device_name": "Sarah's iPhone 15 Pro",
            "mode": "parent",
            "parent_device_id": None
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/devices/register", json=updated_parent_data)
            if response.status_code == 200:
                result = response.json()
                self.log_result("Update Device Info", True, f"Device updated: {result.get('message')}")
            else:
                self.log_result("Update Device Info", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Update Device Info", False, f"Exception: {str(e)}")
        
        # 5. Retrieve device info
        try:
            response = self.session.get(f"{BASE_URL}/devices/{self.parent_device_id}")
            if response.status_code == 200:
                device_info = response.json()
                if device_info.get('device_name') == "Sarah's iPhone 15 Pro":
                    self.log_result("Retrieve Device Info", True, "Device info retrieved and updated correctly")
                else:
                    self.log_result("Retrieve Device Info", False, "Device name not updated correctly")
            else:
                self.log_result("Retrieve Device Info", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Retrieve Device Info", False, f"Exception: {str(e)}")
        
        # 6. Get child devices list
        try:
            response = self.session.get(f"{BASE_URL}/devices/parent/{self.parent_device_id}/children")
            if response.status_code == 200:
                children = response.json()
                if len(children) == 2:
                    self.log_result("Get Child Devices", True, f"Retrieved {len(children)} child devices")
                else:
                    self.log_result("Get Child Devices", False, f"Expected 2 children, got {len(children)}")
            else:
                self.log_result("Get Child Devices", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Get Child Devices", False, f"Exception: {str(e)}")
        
        return True
    
    def test_location_tracking_flow(self):
        """Test location tracking functionality"""
        print("\n=== LOCATION TRACKING FLOW ===")
        
        # Test locations for Emma (child1) - school to home route
        test_locations = [
            {"latitude": 40.7589, "longitude": -73.9851, "accuracy": 5.0, "speed": 0.0, "heading": 0.0},  # Times Square
            {"latitude": 40.7505, "longitude": -73.9934, "accuracy": 8.0, "speed": 15.5, "heading": 180.0},  # Moving south
            {"latitude": 40.7282, "longitude": -74.0776, "accuracy": 3.0, "speed": 0.0, "heading": 270.0},  # Near home
        ]
        
        # 1. Save location updates
        for i, loc_data in enumerate(test_locations):
            location_update = {
                "device_id": self.child1_device_id,
                **loc_data
            }
            
            try:
                response = self.session.post(f"{BASE_URL}/locations", json=location_update)
                if response.status_code == 200:
                    self.log_result(f"Save Location {i+1}", True, f"Location saved: {loc_data['latitude']}, {loc_data['longitude']}")
                else:
                    self.log_result(f"Save Location {i+1}", False, f"Status {response.status_code}: {response.text}")
                
                # Small delay between location updates
                time.sleep(0.5)
            except Exception as e:
                self.log_result(f"Save Location {i+1}", False, f"Exception: {str(e)}")
        
        # 2. Retrieve latest location
        try:
            response = self.session.get(f"{BASE_URL}/locations/{self.child1_device_id}/latest")
            if response.status_code == 200:
                latest_location = response.json()
                if latest_location and latest_location.get('latitude') == 40.7282:
                    self.log_result("Get Latest Location", True, f"Latest location retrieved: {latest_location['latitude']}, {latest_location['longitude']}")
                else:
                    self.log_result("Get Latest Location", False, "Latest location not matching expected")
            else:
                self.log_result("Get Latest Location", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Get Latest Location", False, f"Exception: {str(e)}")
        
        # 3. Retrieve location history
        try:
            response = self.session.get(f"{BASE_URL}/locations/{self.child1_device_id}/history")
            if response.status_code == 200:
                history = response.json()
                if len(history) >= 3:
                    self.log_result("Get Location History", True, f"Retrieved {len(history)} location points")
                else:
                    self.log_result("Get Location History", False, f"Expected at least 3 points, got {len(history)}")
            else:
                self.log_result("Get Location History", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Get Location History", False, f"Exception: {str(e)}")
        
        # 4. Test with different accuracy/speed values
        edge_case_location = {
            "device_id": self.child2_device_id,
            "latitude": 40.7831, 
            "longitude": -73.9712,
            "accuracy": 100.0,  # Poor accuracy
            "speed": 65.5,      # High speed
            "heading": 45.0
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/locations", json=edge_case_location)
            if response.status_code == 200:
                self.log_result("Edge Case Location", True, "High speed/low accuracy location saved")
            else:
                self.log_result("Edge Case Location", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Edge Case Location", False, f"Exception: {str(e)}")
    
    def test_contacts_management_flow(self):
        """Test contacts management functionality"""
        print("\n=== CONTACTS MANAGEMENT FLOW ===")
        
        # 1. Batch upload contacts for child device
        contacts_data = {
            "device_id": self.child1_device_id,
            "contacts": [
                {
                    "id": "contact_001",
                    "name": "Mom - Sarah Johnson",
                    "phoneNumbers": ["+1-555-0123", "+1-555-0124"],
                    "emails": ["sarah.johnson@email.com", "sarah.work@company.com"]
                },
                {
                    "id": "contact_002", 
                    "name": "Dad - Michael Johnson",
                    "phoneNumbers": ["+1-555-0125"],
                    "emails": ["mike.johnson@email.com"]
                },
                {
                    "id": "contact_003",
                    "name": "Grandma Betty",
                    "phoneNumbers": ["+1-555-0126", "+1-555-0127"],
                    "emails": []
                },
                {
                    "id": "contact_004",
                    "name": "Best Friend - Alex",
                    "phoneNumbers": ["+1-555-0128"],
                    "emails": ["alex.friend@email.com"]
                },
                {
                    "id": "contact_005",
                    "name": "Emergency - 911",
                    "phoneNumbers": ["911"],
                    "emails": []
                }
            ]
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/contacts/batch", json=contacts_data)
            if response.status_code == 200:
                result = response.json()
                self.log_result("Batch Upload Contacts", True, f"Uploaded {result.get('count', 0)} contacts")
            else:
                self.log_result("Batch Upload Contacts", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Batch Upload Contacts", False, f"Exception: {str(e)}")
        
        # 2. Retrieve contacts list
        try:
            response = self.session.get(f"{BASE_URL}/contacts/{self.child1_device_id}")
            if response.status_code == 200:
                contacts = response.json()
                if len(contacts) == 5:
                    self.log_result("Retrieve Contacts", True, f"Retrieved {len(contacts)} contacts")
                    
                    # Verify contact with multiple phones/emails
                    mom_contact = next((c for c in contacts if c['name'] == 'Mom - Sarah Johnson'), None)
                    if mom_contact and len(mom_contact['phone_numbers']) == 2 and len(mom_contact['emails']) == 2:
                        self.log_result("Multiple Phone/Email Test", True, "Contact with multiple phones/emails stored correctly")
                    else:
                        self.log_result("Multiple Phone/Email Test", False, "Contact with multiple phones/emails not stored correctly")
                else:
                    self.log_result("Retrieve Contacts", False, f"Expected 5 contacts, got {len(contacts)}")
            else:
                self.log_result("Retrieve Contacts", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Retrieve Contacts", False, f"Exception: {str(e)}")
        
        # 3. Test replacing contacts (should delete old ones)
        new_contacts_data = {
            "device_id": self.child1_device_id,
            "contacts": [
                {
                    "id": "contact_new_001",
                    "name": "Updated Contact List - Mom",
                    "phoneNumbers": ["+1-555-9999"],
                    "emails": ["new.mom@email.com"]
                }
            ]
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/contacts/batch", json=new_contacts_data)
            if response.status_code == 200:
                # Verify old contacts were deleted
                response = self.session.get(f"{BASE_URL}/contacts/{self.child1_device_id}")
                if response.status_code == 200:
                    contacts = response.json()
                    if len(contacts) == 1 and contacts[0]['name'] == 'Updated Contact List - Mom':
                        self.log_result("Replace Contacts Test", True, "Old contacts deleted, new contacts saved")
                    else:
                        self.log_result("Replace Contacts Test", False, f"Expected 1 new contact, got {len(contacts)}")
                else:
                    self.log_result("Replace Contacts Test", False, "Failed to retrieve contacts after replacement")
            else:
                self.log_result("Replace Contacts Test", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Replace Contacts Test", False, f"Exception: {str(e)}")
        
        # 4. Test empty contacts array
        empty_contacts_data = {
            "device_id": self.child2_device_id,
            "contacts": []
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/contacts/batch", json=empty_contacts_data)
            if response.status_code == 200:
                result = response.json()
                self.log_result("Empty Contacts Test", True, f"Empty contacts handled: {result.get('count', 0)} contacts")
            else:
                self.log_result("Empty Contacts Test", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Empty Contacts Test", False, f"Exception: {str(e)}")
    
    def test_gallery_metadata_flow(self):
        """Test gallery metadata functionality"""
        print("\n=== GALLERY METADATA FLOW ===")
        
        # 1. Batch upload media metadata
        media_data = {
            "device_id": self.child1_device_id,
            "media_items": [
                {
                    "id": "photo_001",
                    "filename": "IMG_20241201_143022.jpg",
                    "mediaType": "photo",
                    "creationTime": 1733058622.0,
                    "modificationTime": 1733058622.0,
                    "width": 4032,
                    "height": 3024,
                    "location": {
                        "latitude": 40.7589,
                        "longitude": -73.9851
                    }
                },
                {
                    "id": "video_001", 
                    "filename": "VID_20241201_150045.mp4",
                    "mediaType": "video",
                    "creationTime": 1733060445.0,
                    "modificationTime": 1733060445.0,
                    "width": 1920,
                    "height": 1080,
                    "duration": 45.5,
                    "location": {
                        "latitude": 40.7505,
                        "longitude": -73.9934
                    }
                },
                {
                    "id": "photo_002",
                    "filename": "IMG_20241201_160012.jpg", 
                    "mediaType": "photo",
                    "creationTime": 1733064012.0,
                    "modificationTime": 1733064012.0,
                    "width": 3024,
                    "height": 4032
                    # No location data for this photo
                }
            ]
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/media/batch", json=media_data)
            if response.status_code == 200:
                result = response.json()
                self.log_result("Batch Upload Media", True, f"Uploaded {result.get('count', 0)} media items")
            else:
                self.log_result("Batch Upload Media", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Batch Upload Media", False, f"Exception: {str(e)}")
        
        # 2. Retrieve media list
        try:
            response = self.session.get(f"{BASE_URL}/media/{self.child1_device_id}")
            if response.status_code == 200:
                media_list = response.json()
                if len(media_list) == 3:
                    self.log_result("Retrieve Media List", True, f"Retrieved {len(media_list)} media items")
                    
                    # Verify photos and videos are stored correctly
                    photos = [m for m in media_list if m['media_type'] == 'photo']
                    videos = [m for m in media_list if m['media_type'] == 'video']
                    
                    if len(photos) == 2 and len(videos) == 1:
                        self.log_result("Media Type Test", True, "Photos and videos stored correctly")
                    else:
                        self.log_result("Media Type Test", False, f"Expected 2 photos, 1 video; got {len(photos)} photos, {len(videos)} videos")
                    
                    # Verify location data handling
                    items_with_location = [m for m in media_list if m.get('location_latitude') is not None]
                    items_without_location = [m for m in media_list if m.get('location_latitude') is None]
                    
                    if len(items_with_location) == 2 and len(items_without_location) == 1:
                        self.log_result("Location Data Test", True, "Media with/without location data handled correctly")
                    else:
                        self.log_result("Location Data Test", False, f"Location data not handled correctly")
                        
                else:
                    self.log_result("Retrieve Media List", False, f"Expected 3 media items, got {len(media_list)}")
            else:
                self.log_result("Retrieve Media List", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Retrieve Media List", False, f"Exception: {str(e)}")
        
        # 3. Test with empty media array
        empty_media_data = {
            "device_id": self.child2_device_id,
            "media_items": []
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/media/batch", json=empty_media_data)
            if response.status_code == 200:
                result = response.json()
                self.log_result("Empty Media Test", True, f"Empty media handled: {result.get('count', 0)} items")
            else:
                self.log_result("Empty Media Test", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Empty Media Test", False, f"Exception: {str(e)}")
    
    def test_geofencing_flow(self):
        """Test geofencing functionality"""
        print("\n=== GEOFENCING FLOW ===")
        
        # 1. Create geofences for a device
        geofences_to_create = [
            {
                "device_id": self.child1_device_id,
                "name": "Home",
                "latitude": 40.7282,
                "longitude": -74.0776,
                "radius": 100.0
            },
            {
                "device_id": self.child1_device_id,
                "name": "School",
                "latitude": 40.7589,
                "longitude": -73.9851,
                "radius": 200.0
            },
            {
                "device_id": self.child1_device_id,
                "name": "Grandma's House",
                "latitude": 40.7505,
                "longitude": -73.9934,
                "radius": 150.0
            }
        ]
        
        created_geofence_ids = []
        
        for geofence in geofences_to_create:
            try:
                response = self.session.post(f"{BASE_URL}/geofences", json=geofence)
                if response.status_code == 200:
                    result = response.json()
                    geofence_id = result.get('id')
                    created_geofence_ids.append(geofence_id)
                    self.log_result(f"Create Geofence - {geofence['name']}", True, f"Geofence created with ID: {geofence_id}")
                else:
                    self.log_result(f"Create Geofence - {geofence['name']}", False, f"Status {response.status_code}: {response.text}")
            except Exception as e:
                self.log_result(f"Create Geofence - {geofence['name']}", False, f"Exception: {str(e)}")
        
        # 2. List geofences
        try:
            response = self.session.get(f"{BASE_URL}/geofences/{self.child1_device_id}")
            if response.status_code == 200:
                geofences = response.json()
                if len(geofences) == 3:
                    self.log_result("List Geofences", True, f"Retrieved {len(geofences)} geofences")
                    
                    # Verify geofence data
                    home_geofence = next((g for g in geofences if g['name'] == 'Home'), None)
                    if home_geofence and home_geofence['radius'] == 100.0:
                        self.log_result("Geofence Data Verification", True, "Geofence data stored correctly")
                    else:
                        self.log_result("Geofence Data Verification", False, "Geofence data not stored correctly")
                else:
                    self.log_result("List Geofences", False, f"Expected 3 geofences, got {len(geofences)}")
            else:
                self.log_result("List Geofences", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("List Geofences", False, f"Exception: {str(e)}")
        
        # 3. Delete geofences
        if created_geofence_ids:
            geofence_id_to_delete = created_geofence_ids[0]  # Delete the first one (Home)
            try:
                response = self.session.delete(f"{BASE_URL}/geofences/{self.child1_device_id}/{geofence_id_to_delete}")
                if response.status_code == 200:
                    self.log_result("Delete Geofence", True, "Geofence deleted successfully")
                    
                    # Verify deletion
                    response = self.session.get(f"{BASE_URL}/geofences/{self.child1_device_id}")
                    if response.status_code == 200:
                        remaining_geofences = response.json()
                        if len(remaining_geofences) == 2:
                            self.log_result("Verify Geofence Deletion", True, f"Geofence deleted, {len(remaining_geofences)} remaining")
                        else:
                            self.log_result("Verify Geofence Deletion", False, f"Expected 2 remaining, got {len(remaining_geofences)}")
                else:
                    self.log_result("Delete Geofence", False, f"Status {response.status_code}: {response.text}")
            except Exception as e:
                self.log_result("Delete Geofence", False, f"Exception: {str(e)}")
    
    def test_alerts_system_flow(self):
        """Test alerts system functionality"""
        print("\n=== ALERTS SYSTEM FLOW ===")
        
        # 1. Create alerts
        alerts_to_create = [
            {
                "device_id": self.child1_device_id,
                "alert_type": "geofence_enter",
                "message": "Emma entered the School geofence",
                "data": {
                    "geofence_name": "School",
                    "latitude": 40.7589,
                    "longitude": -73.9851
                }
            },
            {
                "device_id": self.child1_device_id,
                "alert_type": "geofence_exit",
                "message": "Emma left the School geofence",
                "data": {
                    "geofence_name": "School",
                    "latitude": 40.7589,
                    "longitude": -73.9851
                }
            },
            {
                "device_id": self.child1_device_id,
                "alert_type": "new_contact",
                "message": "New contact added: Alex Friend",
                "data": {
                    "contact_name": "Alex Friend",
                    "phone_number": "+1-555-0128"
                }
            }
        ]
        
        created_alert_ids = []
        
        for alert in alerts_to_create:
            try:
                response = self.session.post(f"{BASE_URL}/alerts", json=alert)
                if response.status_code == 200:
                    self.log_result(f"Create Alert - {alert['alert_type']}", True, f"Alert created: {alert['message']}")
                else:
                    self.log_result(f"Create Alert - {alert['alert_type']}", False, f"Status {response.status_code}: {response.text}")
            except Exception as e:
                self.log_result(f"Create Alert - {alert['alert_type']}", False, f"Exception: {str(e)}")
        
        # Small delay to ensure alerts are created
        time.sleep(1)
        
        # 2. Retrieve all alerts
        try:
            response = self.session.get(f"{BASE_URL}/alerts/{self.child1_device_id}")
            if response.status_code == 200:
                all_alerts = response.json()
                if len(all_alerts) >= 3:
                    self.log_result("Retrieve All Alerts", True, f"Retrieved {len(all_alerts)} alerts")
                    
                    # Store alert IDs for later use
                    created_alert_ids = [alert['id'] for alert in all_alerts[:3]]
                    
                    # Verify alert types
                    alert_types = [alert['alert_type'] for alert in all_alerts]
                    expected_types = ['geofence_enter', 'geofence_exit', 'new_contact']
                    if all(t in alert_types for t in expected_types):
                        self.log_result("Alert Types Verification", True, "All alert types stored correctly")
                    else:
                        self.log_result("Alert Types Verification", False, f"Alert types not matching: {alert_types}")
                else:
                    self.log_result("Retrieve All Alerts", False, f"Expected at least 3 alerts, got {len(all_alerts)}")
            else:
                self.log_result("Retrieve All Alerts", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Retrieve All Alerts", False, f"Exception: {str(e)}")
        
        # 3. Retrieve unread alerts only
        try:
            response = self.session.get(f"{BASE_URL}/alerts/{self.child1_device_id}?unread_only=true")
            if response.status_code == 200:
                unread_alerts = response.json()
                if len(unread_alerts) >= 3:
                    self.log_result("Retrieve Unread Alerts", True, f"Retrieved {len(unread_alerts)} unread alerts")
                else:
                    self.log_result("Retrieve Unread Alerts", False, f"Expected at least 3 unread alerts, got {len(unread_alerts)}")
            else:
                self.log_result("Retrieve Unread Alerts", False, f"Status {response.status_code}: {response.text}")
        except Exception as e:
            self.log_result("Retrieve Unread Alerts", False, f"Exception: {str(e)}")
        
        # 4. Mark alerts as read
        if created_alert_ids:
            alert_id_to_mark = created_alert_ids[0]
            try:
                response = self.session.put(f"{BASE_URL}/alerts/{alert_id_to_mark}/read")
                if response.status_code == 200:
                    self.log_result("Mark Alert as Read", True, "Alert marked as read successfully")
                    
                    # Verify the alert is now read
                    response = self.session.get(f"{BASE_URL}/alerts/{self.child1_device_id}?unread_only=true")
                    if response.status_code == 200:
                        unread_alerts = response.json()
                        marked_alert_still_unread = any(alert['id'] == alert_id_to_mark for alert in unread_alerts)
                        if not marked_alert_still_unread:
                            self.log_result("Verify Alert Read Status", True, "Alert correctly marked as read")
                        else:
                            self.log_result("Verify Alert Read Status", False, "Alert still showing as unread")
                else:
                    self.log_result("Mark Alert as Read", False, f"Status {response.status_code}: {response.text}")
            except Exception as e:
                self.log_result("Mark Alert as Read", False, f"Exception: {str(e)}")
    
    def test_edge_cases(self):
        """Test edge cases and error conditions"""
        print("\n=== EDGE CASES AND ERROR CONDITIONS ===")
        
        # 1. Test non-existent device
        try:
            response = self.session.get(f"{BASE_URL}/devices/non_existent_device_123")
            if response.status_code == 404:
                self.log_result("Non-existent Device Test", True, "Correctly returned 404 for non-existent device")
            else:
                self.log_result("Non-existent Device Test", False, f"Expected 404, got {response.status_code}")
        except Exception as e:
            self.log_result("Non-existent Device Test", False, f"Exception: {str(e)}")
        
        # 2. Test location for non-existent device
        try:
            response = self.session.get(f"{BASE_URL}/locations/non_existent_device_123/latest")
            if response.status_code == 200:
                result = response.json()
                if result is None:
                    self.log_result("Non-existent Device Location", True, "Correctly returned null for non-existent device location")
                else:
                    self.log_result("Non-existent Device Location", False, "Should return null for non-existent device")
            else:
                self.log_result("Non-existent Device Location", False, f"Unexpected status code: {response.status_code}")
        except Exception as e:
            self.log_result("Non-existent Device Location", False, f"Exception: {str(e)}")
        
        # 3. Test invalid geofence deletion
        try:
            response = self.session.delete(f"{BASE_URL}/geofences/{self.child1_device_id}/invalid_geofence_id")
            if response.status_code == 404 or response.status_code == 400:
                self.log_result("Invalid Geofence Deletion", True, f"Correctly handled invalid geofence ID with status {response.status_code}")
            else:
                self.log_result("Invalid Geofence Deletion", False, f"Expected 404 or 400, got {response.status_code}")
        except Exception as e:
            self.log_result("Invalid Geofence Deletion", False, f"Exception: {str(e)}")
    
    def run_all_tests(self):
        """Run all test suites"""
        print("🚀 Starting Family Safety Tracker Backend API Tests")
        print("=" * 60)
        
        # Check API health first
        if not self.test_api_health():
            print("❌ API is not accessible. Stopping tests.")
            return
        
        # Run all test suites
        self.test_device_registration_flow()
        self.test_location_tracking_flow()
        self.test_contacts_management_flow()
        self.test_gallery_metadata_flow()
        self.test_geofencing_flow()
        self.test_alerts_system_flow()
        self.test_edge_cases()
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print test results summary"""
        print("\n" + "=" * 60)
        print("📊 TEST RESULTS SUMMARY")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = len([r for r in self.test_results if r['success']])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print(f"\n🔍 FAILED TESTS:")
            for result in self.test_results:
                if not result['success']:
                    print(f"  ❌ {result['test']}: {result['message']}")
        
        print("\n" + "=" * 60)

if __name__ == "__main__":
    tester = FamilySafetyTrackerTests()
    tester.run_all_tests()