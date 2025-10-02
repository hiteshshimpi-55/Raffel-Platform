# 🎉 Raffle Platform

A comprehensive online raffle hosting platform that allows users to scan QR codes, fill forms, and automatically selects winners every hour with fast email notifications.

## ✨ Features

### Core Functionality
- **QR Code Entry**: Users scan QR codes to access Google Forms
- **Automated Winner Selection**: Hourly winner selection with email notifications
- **Fast Email Delivery**: Uses SendGrid for reliable, fast email delivery
- **Form Customization**: Flexible Google Forms integration
- **Data Export**: Export participant data in multiple formats (CSV, Excel, JSON)

### User Workflow
1. 👆 User scans QR code
2. 📝 QR code opens Google Form
3. 📧 User receives raffle ticket via email
4. ⏰ Every hour, system sends pre-winner notification
5. 🏆 System selects winner and sends congratulations email
6. 🚫 Winners are excluded from future selections

### Management Features
- **Web Dashboard**: Comprehensive admin interface
- **Real-time Statistics**: Live participant and winner tracking
- **QR Code Generation**: Multiple QR code styles (basic, styled, branded)
- **Data Export**: Multiple export formats with detailed reports
- **Automated Scheduling**: Background tasks for winner selection and data sync
- **Health Monitoring**: System status and service monitoring

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Google Cloud Platform account (for Google Sheets API)
- SendGrid account (for email delivery)
- Google Form set up with response collection to Google Sheets

### Installation

1. **Clone and Setup**
   ```bash
   git clone <your-repo-url>
   cd raffle-platform
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   ```bash
   cp .env.template .env
   # Edit .env with your configuration
   ```

3. **Set up Google Sheets API**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select existing one
   - Enable Google Sheets API
   - Create a Service Account and download credentials JSON
   - Share your Google Sheet with the service account email

4. **Set up SendGrid**
   - Create account at [SendGrid](https://sendgrid.com/)
   - Generate an API key
   - Verify your sender email

5. **Create Google Form**
   - Create a Google Form with required fields (Email, Name, etc.)
   - Set responses to save to a Google Sheet
   - Note the Form URL and Sheet ID

6. **Run the Application**
   ```bash
   python main.py
   ```

### Configuration

Edit `.env` file with your settings:

```bash
# Email Service (SendGrid)
SENDGRID_API_KEY=your_sendgrid_api_key
FROM_EMAIL=your_email@example.com

# Google Sheets API
GOOGLE_SHEETS_CREDENTIALS_JSON=path/to/credentials.json
GOOGLE_SHEET_ID=your_google_sheet_id

# Raffle Configuration
RAFFLE_NAME=My Awesome Raffle
RAFFLE_DESCRIPTION=Enter for a chance to win amazing prizes!
WINNER_SELECTION_INTERVAL=3600  # seconds (1 hour)
NOTIFICATION_MINUTES_BEFORE=5   # minutes before winner selection

# Flask Configuration
FLASK_SECRET_KEY=your_secret_key_here
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
FLASK_DEBUG=True

# Form Configuration
GOOGLE_FORM_URL=https://docs.google.com/forms/d/e/your_form_id/viewform
```

## 📚 Usage Guide

### Web Interface

Access the web dashboard at `http://localhost:5000` (or your configured host/port).

#### Dashboard Features
- **Statistics Overview**: Total participants, winners, eligible participants
- **Quick Actions**: Manual winner selection, participant sync, QR generation
- **System Status**: Scheduler status, service health
- **Recent Activity**: Latest participants and winners

#### Navigation
- **Participants**: View all participants with filtering options
- **Winners**: Track all winners with selection timestamps
- **QR Codes**: Generate and manage QR codes in different styles
- **Exports**: Download data in various formats
- **Settings**: System configuration and status

### API Endpoints

The platform provides RESTful API endpoints for integration:

- `POST /api/select-winner` - Manually select a winner
- `POST /api/sync-participants` - Sync participants from Google Sheets
- `POST /api/generate-qr` - Generate QR codes
- `POST /api/export-data` - Export data in specified format
- `GET /api/statistics` - Get current statistics
- `GET /api/participant/<ticket_id>` - Get participant details
- `GET /health` - Health check endpoint

### QR Code Generation

Generate QR codes in multiple styles:

1. **Basic QR Code**: Simple black and white QR code
2. **Styled QR Code**: Rounded corners with custom colors
3. **Branded QR Code**: Full branding with title, instructions, and styling

### Data Export

Export data in multiple formats:

- **CSV**: Participant data, winners only, or form responses
- **Excel**: Multi-sheet workbook with participants, winners, and summary
- **JSON**: Complete data dump with metadata

## 🔧 System Architecture

### Components

1. **Flask Web Application**: Main web interface and API
2. **Raffle Manager**: Core raffle logic and participant management
3. **Email Service**: SendGrid integration for fast email delivery
4. **Google Sheets Service**: Form data synchronization
5. **Scheduler**: Automated winner selection and notifications
6. **QR Generator**: Multiple QR code generation styles
7. **Data Exporter**: Multi-format data export functionality

### Data Flow

1. **Form Submission**: User submits Google Form → Data saved to Google Sheets
2. **Data Sync**: Scheduler syncs new participants every 5 minutes
3. **Participant Processing**: System validates data and sends confirmation emails
4. **Winner Selection**: Hourly automated winner selection
5. **Notifications**: Pre-winner alerts and winner announcements

### File Structure

```
raffle-platform/
├── src/raffle/           # Core application modules
│   ├── app.py           # Flask application
│   ├── raffle_manager.py # Raffle logic
│   ├── email_service.py  # Email functionality
│   ├── google_sheets_service.py # Google Sheets integration
│   ├── scheduler.py      # Automated tasks
│   ├── qr_generator.py   # QR code generation
│   └── data_exporter.py  # Data export utilities
├── config/              # Configuration
│   └── settings.py      # Application settings
├── templates/           # HTML templates
├── static/             # Static files and generated QR codes
├── logs/               # Application logs
├── exports/            # Generated export files
├── data/               # Application data storage
├── requirements.txt    # Python dependencies
├── .env.template       # Environment variables template
└── main.py            # Application entry point
```

## 🛡️ Security Considerations

- **Environment Variables**: Never commit `.env` files
- **API Keys**: Store securely and rotate regularly
- **Google Sheets**: Use service accounts with minimal permissions
- **Email**: Verify sender domain for better deliverability
- **Web Interface**: Consider adding authentication for production use

## 🔍 Troubleshooting

### Common Issues

1. **Google Sheets API Errors**
   - Verify service account has access to the sheet
   - Check that the Sheet ID is correct
   - Ensure Google Sheets API is enabled

2. **Email Delivery Issues**
   - Verify SendGrid API key is valid
   - Check sender email is verified
   - Review SendGrid activity logs

3. **Scheduler Not Running**
   - Check application logs for errors
   - Verify all dependencies are installed
   - Ensure proper configuration

### Logs

Application logs are stored in the `logs/` directory:
- `app.log` - Main application log
- `raffle.log` - Raffle-specific operations

### Health Check

Visit `/health` endpoint to check system status:
```bash
curl http://localhost:5000/health
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License. See LICENSE file for details.

## 🙏 Acknowledgments

- [SendGrid](https://sendgrid.com/) for reliable email delivery
- [Google Sheets API](https://developers.google.com/sheets/api) for form data integration
- [Flask](https://flask.palletsprojects.com/) for the web framework
- [Bootstrap](https://getbootstrap.com/) for the UI framework

## 📞 Support

For questions or issues:
1. Check the troubleshooting section
2. Review application logs
3. Create an issue in the repository

---

**Happy Raffling! 🎉**