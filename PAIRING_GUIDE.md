# Family Safety Tracker - Device Pairing Guide

## Overview
This guide explains how to connect parent and child devices in the Family Safety Tracker app.

## Device Pairing Process

### Step 1: Set Up Parent Device

1. **Open the app** on the parent's device
2. **Select "Parent Mode"**
3. **Enter device name** (e.g., "Mom's iPhone")
4. **Tap "Continue"** to complete registration
5. You'll be taken to the Parent Dashboard

### Step 2: Get Pairing Information

1. On the Parent device, **go to Settings tab** (bottom navigation)
2. **Tap "Pair New Child Device"**
3. You'll see:
   - **Pairing Code**: A 6-digit code (e.g., ABC123)
   - **Parent Device ID**: A unique identifier string
4. **Share this information** with the child device using:
   - Screenshot
   - Share button (sends via messaging apps)
   - Copy button (for Device ID)

### Step 3: Set Up Child Device

1. **Open the app** on the child's device
2. **Select "Child Mode"**
3. **Enter device name** (e.g., "Sarah's Phone")
4. **Enter the Parent Device ID** (from Step 2)
   - This links the child device to the parent
5. **Tap "Continue"** to complete registration

### Step 4: Enable Tracking on Child Device

1. The app will request permissions:
   - **Location** (Always/Background) - Required for location tracking
   - **Contacts** - Required to sync contact list
   - **Media Library** - Required for gallery metadata
2. **Grant all permissions** for full functionality
3. **Tap "Start Tracking"** to begin sharing data
4. The app will run in the background and sync data automatically

### Step 5: View Data on Parent Device

1. On the Parent device, **navigate through the tabs**:
   - **Location Tab**: View child's current location and history
   - **Contacts Tab**: See child's contact list
   - **Gallery Tab**: View gallery metadata (titles, dates, locations)
   - **Settings Tab**: Manage app settings

2. **Pull down to refresh** to get latest data from child devices

## Features

### Continuous Background Tracking
- Child device updates location every 1 minute or when moved 50 meters
- Works even when app is closed
- Battery usage: High (continuous GPS tracking)

### Manual Data Sync
- Child can manually sync all data using "Sync All Data Now" button
- Syncs: Location, Contacts, Gallery Metadata

### Multiple Child Devices
- One parent can monitor multiple child devices
- Each child device must be paired separately
- Parent can switch between children using the selector

## Privacy & Consent

⚠️ **Important**: This app is designed for family safety with explicit consent.

- Child devices must be set up with the knowledge of the device owner
- All tracking requires explicit permission grants
- This is intended for parents monitoring their children's devices
- Unauthorized tracking is illegal and unethical

## Data Stored

### ✅ What IS Stored:
- Device information (name, ID, mode)
- GPS location history (latitude, longitude, timestamp)
- Contact list (names, phone numbers, emails)
- Gallery metadata (filename, type, date, dimensions, GPS location if available)
- Geofences and alerts

### ❌ What IS NOT Stored:
- Actual photos or videos (only metadata)
- Message content
- Call recordings
- App usage details
- Browsing history

## Troubleshooting

### Child Device Not Appearing
1. Verify the Parent Device ID was entered correctly
2. Check internet connection on both devices
3. Try logging out and logging back in

### Location Not Updating
1. Ensure Location permissions are set to "Always Allow"
2. Check if tracking is started on child device
3. Verify internet connection
4. On parent device, pull down to refresh

### No Contacts/Gallery Data
1. Ensure permissions were granted on child device
2. Tap "Sync All Data Now" on child device
3. Wait a moment and refresh on parent device

## Security Best Practices

1. **Keep Parent Device ID Private**: Don't share publicly
2. **Use Strong Device Passwords**: Protect physical access
3. **Regular Communication**: Discuss tracking with family members
4. **Review Data Regularly**: Check what's being shared
5. **Respect Privacy**: Only use for intended safety purposes

## Support

For technical issues or questions:
- Check backend API status at `/api/`
- Review app logs for error messages
- Ensure all devices are running the latest version
