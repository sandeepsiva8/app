# Family Safety Tracker - Build & Deploy Guide

## 📱 Building APK for Android

### Prerequisites
1. **Expo Account** - Create free account at https://expo.dev
2. **Node.js & npm** - Already installed in your environment
3. **EAS CLI** - Expo Application Services CLI

### Step 1: Install EAS CLI

```bash
cd /app/frontend
npm install -g eas-cli
```

### Step 2: Login to Expo

```bash
eas login
```
Enter your Expo credentials or create a new account.

### Step 3: Configure Your Project

The project is already configured with:
- ✅ `app.json` - Updated with proper app name, permissions, and bundle IDs
- ✅ `eas.json` - Build configuration file created
- ✅ All required permissions for location, contacts, and media

### Step 4: Build APK

**For Testing (Preview Build):**
```bash
cd /app/frontend
eas build --platform android --profile preview
```

**For Production:**
```bash
eas build --platform android --profile production
```

Build process takes 10-20 minutes. EAS will:
1. Upload your code to Expo servers
2. Build the APK in the cloud
3. Provide a download link when complete

### Step 5: Download Your APK

After build completes:
1. Check the terminal for the download link
2. Or visit: https://expo.dev/accounts/[your-username]/projects/family-safety-tracker/builds
3. Download the APK file (approximately 30-50 MB)

---

## ☁️ Hosting APK in Cloud

### Option 1: Firebase Storage (Recommended)

**Setup:**
```bash
# Install Firebase CLI
npm install -g firebase-tools

# Login
firebase login

# Initialize Firebase
firebase init storage
```

**Upload APK:**
```bash
# Upload to Firebase Storage
firebase deploy --only storage

# Or use Firebase Console:
# 1. Go to https://console.firebase.google.com
# 2. Select your project
# 3. Storage → Upload file
# 4. Upload your APK
# 5. Right-click → Get download URL
```

**Benefits:**
- ✅ Free tier available (5GB storage)
- ✅ Fast CDN delivery
- ✅ Easy to manage
- ✅ Secure download URLs

---

### Option 2: GitHub Releases

**Steps:**
1. Create a GitHub repository for your app
2. Go to "Releases" → "Create a new release"
3. Tag version (e.g., v1.0.0)
4. Attach your APK file
5. Publish release
6. Copy the download link

**Download URL Format:**
```
https://github.com/[username]/[repo]/releases/download/v1.0.0/family-safety-tracker.apk
```

**Benefits:**
- ✅ Free unlimited storage
- ✅ Version control
- ✅ Change logs
- ✅ Professional presentation

---

### Option 3: AWS S3

**Setup:**
```bash
# Install AWS CLI
pip install awscli

# Configure AWS
aws configure
```

**Upload APK:**
```bash
# Upload to S3
aws s3 cp family-safety-tracker.apk s3://your-bucket-name/apps/

# Make it public
aws s3api put-object-acl --bucket your-bucket-name --key apps/family-safety-tracker.apk --acl public-read

# Get URL
echo "https://your-bucket-name.s3.amazonaws.com/apps/family-safety-tracker.apk"
```

**Benefits:**
- ✅ Enterprise-grade reliability
- ✅ Custom domain support
- ✅ Analytics available
- ✅ Scalable

---

### Option 4: Simple Cloud Storage (Easiest)

**Google Drive:**
1. Upload APK to Google Drive
2. Right-click → Share → Copy link
3. Change sharing to "Anyone with the link"

**Dropbox:**
1. Upload APK to Dropbox
2. Create shareable link
3. Replace `?dl=0` with `?dl=1` for direct download

⚠️ **Note:** These are less professional but work for testing/personal use.

---

## 🔐 Important Configuration Before Building

### 1. Update Backend URL

In `/app/frontend/.env`:
```env
EXPO_PUBLIC_BACKEND_URL=https://your-production-backend.com
```

Make sure your backend is publicly accessible!

### 2. Test on Real Device First

Before distributing:
```bash
# Generate development build
eas build --profile development --platform android

# Install on your device
# Test all features:
# - Location tracking
# - Contacts sync
# - Gallery metadata
# - Parent-child pairing
```

### 3. App Signing

For production builds, EAS handles app signing automatically. For custom signing:

```json
// In eas.json
{
  "build": {
    "production": {
      "android": {
        "buildType": "apk",
        "credentialsSource": "local"
      }
    }
  }
}
```

---

## 📤 Distribution Options

### 1. Direct Download Link

**After hosting APK:**
1. Share the download link
2. Users must enable "Install from Unknown Sources" on Android
3. Download and install

**Example message to users:**
```
📱 Download Family Safety Tracker

1. Download: [Your APK Link]
2. Open downloaded file
3. Allow installation from unknown sources if prompted
4. Install the app

Note: This app requires location, contacts, and media permissions to function.
```

### 2. QR Code

Generate QR code for easy distribution:
1. Visit https://www.qr-code-generator.com/
2. Enter your APK download URL
3. Download QR code image
4. Users scan to download

### 3. Google Play Store (Future)

For wider distribution:
```bash
# Build AAB (Android App Bundle) instead of APK
eas build --platform android --profile production

# Submit to Play Store
eas submit --platform android
```

**Requirements:**
- Google Play Developer account ($25 one-time fee)
- Privacy policy URL
- App content rating
- Store listing (screenshots, descriptions)

---

## 🧪 Testing Checklist

Before distribution, test:

**Parent Device:**
- [ ] Device registration works
- [ ] Can generate pairing code
- [ ] Can view child devices
- [ ] Location updates showing
- [ ] Contacts list displaying
- [ ] Gallery metadata visible
- [ ] Manual refresh works

**Child Device:**
- [ ] Can enter parent device ID
- [ ] All permissions granted
- [ ] Background tracking starts
- [ ] Location syncs continuously
- [ ] Manual sync works
- [ ] App runs in background

**Parent-Child Connection:**
- [ ] Child appears in parent's device list
- [ ] Real-time location updates
- [ ] Contacts sync correctly
- [ ] Gallery metadata appears

---

## 📊 Monitoring & Updates

### Check Build Status
```bash
eas build:list
```

### View Build Details
```bash
eas build:view [build-id]
```

### Update App
1. Make code changes
2. Update version in `app.json`
3. Build new APK
4. Upload to hosting
5. Notify users to download update

---

## 🚨 Common Issues & Solutions

### Build Failed
- Check `eas build:view` for error details
- Ensure all dependencies are compatible
- Verify `app.json` configuration

### APK Too Large
- Use production profile (includes optimizations)
- Consider AAB format for Play Store
- Remove unused assets

### Permissions Not Working
- Check `app.json` has all required permissions
- Test on real device, not emulator
- Ensure user grants permissions in-app

### Backend Connection Issues
- Verify EXPO_PUBLIC_BACKEND_URL is correct
- Ensure backend is publicly accessible
- Check CORS settings on backend

---

## 📱 Quick Start Commands

```bash
# Complete build and deploy workflow

# 1. Navigate to frontend
cd /app/frontend

# 2. Login to Expo
eas login

# 3. Build APK
eas build --platform android --profile preview

# 4. Wait for build to complete (10-20 mins)

# 5. Download APK from provided link

# 6. Upload to your chosen hosting service

# 7. Share download link with users
```

---

## 🎯 Next Steps

After successful build:

1. **Test thoroughly** on multiple Android devices
2. **Host APK** using one of the cloud options above
3. **Create download page** with instructions
4. **Set up backend** on production server
5. **Distribute** to users with setup guide
6. **Collect feedback** and iterate

---

## 📞 Support Resources

- **Expo Documentation:** https://docs.expo.dev/build/introduction/
- **EAS Build:** https://docs.expo.dev/build/setup/
- **Troubleshooting:** https://docs.expo.dev/build-reference/troubleshooting/

---

## 🔒 Security Reminder

- Keep your Expo account credentials secure
- Use environment variables for sensitive data
- Implement proper authentication in production
- Review permissions before each release
- Monitor usage and respond to security concerns

**Your app is now ready to build and deploy! 🚀**
