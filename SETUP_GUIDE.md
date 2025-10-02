# 🎉 Raffle Platform Setup Guide

This guide will walk you through setting up your raffle platform step by step.

## 📋 Prerequisites

- Python 3.8 or higher
- Google account (for Google Sheets API)
- SendGrid account (for email delivery)
- Basic knowledge of command line

## 🚀 Step 1: Install Dependencies

1. **Navigate to your project directory:**
   ```bash
   cd /Users/hiteshshimpi/Desktop/personal/raffle-platform
   ```

2. **Create and activate virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install required packages:**
   ```bash
   pip install -r requirements.txt
   ```

## 📧 Step 2: Set Up SendGrid (Email Service)

### 2.1 Create SendGrid Account
1. Go to [SendGrid.com](https://sendgrid.com/)
2. Sign up for a free account
3. Verify your email address

### 2.2 Create API Key
1. In SendGrid dashboard, go to **Settings** → **API Keys**
2. Click **Create API Key**
3. Choose **Restricted Access**
4. Give it a name like "Raffle Platform"
5. Grant these permissions:
   - ✅ **Mail Send** → **Full Access**
6. Click **Create & View**
7. **Copy the API key** (you won't see it again!)

### 2.3 Verify Sender Email
1. Go to **Settings** → **Sender Authentication**
2. Click **Verify a Single Sender**
3. Fill in your details:
   - **From Name**: Your Company Name
   - **From Email**: your-email@yourdomain.com
   - **Reply To**: your-email@yourdomain.com
4. Click **Create**
5. Check your email and click the verification link

## 📊 Step 3: Set Up Google Sheets API

### 3.1 Create Google Cloud Project
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **Select a project** → **New Project**
3. Name it "Raffle Platform" (or any name you prefer)
4. Click **Create**

### 3.2 Enable Google Sheets API
1. In the Google Cloud Console, go to **APIs & Services** → **Library**
2. Search for "Google Sheets API"
3. Click on it and press **Enable**

### 3.3 Create Service Account
1. Go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **Service Account**
3. Fill in details:
   - **Service account name**: raffle-platform-service
   - **Description**: Service account for raffle platform
4. Click **Create and Continue**
5. Skip the optional steps and click **Done**

### 3.4 Generate Service Account Key
1. In **Credentials**, find your service account
2. Click on the service account email
3. Go to **Keys** tab
4. Click **Add Key** → **Create New Key**
5. Choose **JSON** format
6. Click **Create**
7. **Download the JSON file** and save it as `credentials.json` in your project root

### 3.5 Create Google Form and Sheet
1. Go to [Google Forms](https://forms.google.com/)
2. Create a new form with these fields:
   - **Email Address** (Required)
   - **Name** (Required)
   - **Phone Number** (Optional)
   - Add any other custom questions you want
3. Click **Responses** tab → **Create Spreadsheet**
4. Choose **Create a new spreadsheet**
5. **Copy the Google Sheet ID** from the URL:
   ```
   https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID_HERE/edit
   ```

### 3.6 Share Sheet with Service Account
1. Open your Google Sheet
2. Click **Share** button
3. Add the service account email (from your JSON file) as **Editor**
4. The email looks like: `raffle-platform-service@your-project.iam.gserviceaccount.com`

## ⚙️ Step 4: Configure Environment Variables

1. **Create `.env` file in your project root:**
   ```bash
   touch .env
   ```

2. **Add your configuration:**
   ```bash
   # Email Service (SendGrid)
   SENDGRID_API_KEY=your_sendgrid_api_key_here
   FROM_EMAIL=your-email@yourdomain.com

   # Google Sheets API
   GOOGLE_SHEETS_CREDENTIALS_JSON=credentials.json
   GOOGLE_SHEET_ID=your_google_sheet_id_here

   # Raffle Configuration
   RAFFLE_NAME=My Awesome Raffle
   RAFFLE_DESCRIPTION=Enter for a chance to win amazing prizes!
   NOTIFICATION_MINUTES_BEFORE=10

   # Flask Configuration
   FLASK_SECRET_KEY=your-secret-key-change-this-in-production
   FLASK_HOST=0.0.0.0
   FLASK_PORT=5000
   FLASK_DEBUG=True

   # Form Configuration
   GOOGLE_FORM_URL=https://docs.google.com/forms/d/e/your_form_id/viewform
   ```

3. **Replace the placeholder values:**
   - `your_sendgrid_api_key_here` → Your SendGrid API key
   - `your-email@yourdomain.com` → Your verified sender email
   - `your_google_sheet_id_here` → Your Google Sheet ID
   - `your_form_id` → Your Google Form ID
   - `your-secret-key-change-this-in-production` → A random secret key

## 🎯 Step 5: Test Your Setup

1. **Start the application:**
   ```bash
   python main.py
   ```

2. **Check if everything works:**
   - Open your browser to `http://localhost:5000`
   - You should see the dashboard
   - Click **Sync Participants** to test Google Sheets connection
   - Click **Generate QR Code** to test QR generation

3. **Test the complete flow:**
   - Scan the QR code with your phone
   - Fill out the Google Form
   - Check if you receive a confirmation email with PDF ticket
   - Check if the participant appears in the dashboard

## 🔧 Step 6: Production Deployment (Optional)

### 6.1 Security Considerations
- Change `FLASK_SECRET_KEY` to a strong random key
- Set `FLASK_DEBUG=False`
- Use environment variables for all sensitive data
- Consider using HTTPS in production

### 6.2 Server Deployment
- Use a production WSGI server like Gunicorn
- Set up a reverse proxy with Nginx
- Use a process manager like PM2 or systemd
- Set up SSL certificates

## 🎮 How to Use Your Raffle Platform

### For Event Organizers:

1. **Before the Event:**
   - Generate QR codes and print them
   - Place QR codes around your event venue
   - Test the system with a few entries

2. **During the Event:**
   - Participants scan QR codes and fill forms
   - They receive email confirmations with PDF tickets
   - Monitor the dashboard for new participants

3. **Running Raffles:**
   - Click **"Start Raffle"** to notify all participants
   - Wait 10 minutes for people to gather
   - Click **"Select Winner Now"** to pick a winner
   - Winner receives congratulations email
   - Winner is excluded from future rounds

### For Participants:
1. Scan QR code with phone camera
2. Fill out the Google Form
3. Receive email with 6-digit ticket number and PDF
4. Wait for raffle notifications
5. Come to booth when notified
6. Check email for winner announcements

## 🆘 Troubleshooting

### Common Issues:

**1. "No eligible participants" error:**
- Make sure participants have filled the Google Form
- Check if Google Sheets API is working
- Verify the Sheet ID is correct

**2. Email not sending:**
- Check SendGrid API key
- Verify sender email is verified
- Check SendGrid activity logs

**3. Google Sheets connection failed:**
- Verify service account has access to the sheet
- Check if Google Sheets API is enabled
- Ensure credentials.json is in the right location

**4. QR code not working:**
- Check if Google Form URL is correct
- Test the form URL in a browser
- Ensure form is published and accessible

### Getting Help:
- Check the logs in `logs/` directory
- Use the `/health` endpoint to check system status
- Verify all environment variables are set correctly

## 🎉 You're Ready!

Your raffle platform is now set up and ready to use! The system will:
- Generate 6-digit ticket numbers
- Send PDF tickets via email
- Allow manual raffle control
- Send 10-minute pre-notifications
- Exclude winners from future rounds

Happy raffling! 🎊
