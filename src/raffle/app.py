from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_file
import os
import sys
import logging
from datetime import datetime, timezone

# Add the src directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import Config
from raffle.raffle_manager import RaffleManager
from raffle.email_service import EmailService
from raffle.google_sheets_service import GoogleSheetsService
from raffle.qr_generator import QRCodeGenerator
from raffle.data_exporter import DataExporter
from raffle.raffle_service import RaffleService
from raffle.scheduler_service import SchedulerService

app = Flask(__name__, template_folder=Config.TEMPLATES_DIR, static_folder=Config.STATIC_DIR)
app.config.from_object(Config)

# Initialize services
config = Config()
raffle_manager = RaffleManager(config)
email_service = EmailService(config)
sheets_service = GoogleSheetsService(config)
qr_generator = QRCodeGenerator(config)
data_exporter = DataExporter(config, raffle_manager, sheets_service)
raffle_service = RaffleService(config, raffle_manager, email_service, sheets_service)
scheduler_service = SchedulerService(raffle_service, config)

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(config.LOGS_DIR, 'app.log')),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@app.route('/')
def dashboard():
    """Main dashboard"""
    try:
        stats = raffle_manager.get_statistics()
        recent_participants = raffle_manager.get_all_participants()[-10:] if raffle_manager.get_all_participants() else []
        recent_winners = raffle_manager.get_all_winners()[-5:] if raffle_manager.get_all_winners() else []
        scheduler_status = scheduler_service.get_status()
        
        return render_template('dashboard.html', 
                             stats=stats, 
                             recent_participants=recent_participants,
                             recent_winners=recent_winners,
                             scheduler_status=scheduler_status,
                             config=config)
    except Exception as e:
        logger.error(f"Error loading dashboard: {e}")
        flash(f'Error loading dashboard: {str(e)}', 'error')
        return render_template('error.html', error=str(e))

@app.route('/participants')
def participants():
    """View all participants"""
    try:
        all_participants = raffle_manager.get_all_participants()
        eligible_participants = raffle_manager.get_eligible_participants()
        
        return render_template('participants.html', 
                             participants=all_participants,
                             eligible_count=len(eligible_participants))
    except Exception as e:
        logger.error(f"Error loading participants: {e}")
        flash(f'Error loading participants: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

@app.route('/winners')
def winners():
    """View all winners"""
    try:
        all_winners = raffle_manager.get_all_winners()
        return render_template('winners.html', winners=all_winners)
    except Exception as e:
        logger.error(f"Error loading winners: {e}")
        flash(f'Error loading winners: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

@app.route('/qr-codes')
def qr_codes():
    """QR code management"""
    try:
        qr_codes_list = qr_generator.get_qr_codes_list()
        return render_template('qr_codes.html', qr_codes=qr_codes_list, config=config)
    except Exception as e:
        logger.error(f"Error loading QR codes: {e}")
        flash(f'Error loading QR codes: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

@app.route('/exports')
def exports():
    """Data export management"""
    try:
        export_files = data_exporter.get_export_files_list()
        return render_template('exports.html', export_files=export_files)
    except Exception as e:
        logger.error(f"Error loading exports: {e}")
        flash(f'Error loading exports: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

@app.route('/settings')
def settings():
    """Settings page"""
    try:
        sheets_connected = sheets_service.test_connection() if sheets_service.service else False
        
        return render_template('settings.html', 
                             config=config,
                             sheets_connected=sheets_connected)
    except Exception as e:
        logger.error(f"Error loading settings: {e}")
        flash(f'Error loading settings: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

@app.route('/wheel')
def wheel():
    """Raffle wheel for participant selection"""
    try:
        return render_template('wheel.html')
    except Exception as e:
        logger.error(f"Error loading wheel: {e}")
        flash(f'Error loading wheel: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

# API Routes
@app.route('/api/start-raffle', methods=['POST'])
def api_start_raffle():
    """Start a raffle with pre-notification"""
    try:
        result = raffle_service.start_raffle()
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error starting raffle: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/select-winner', methods=['POST'])
def api_select_winner():
    """Manually select a winner"""
    try:
        # Check if a specific ticket_id is provided (from wheel selection)
        if request.json and 'ticket_id' in request.json:
            ticket_id = request.json['ticket_id']
            participant = raffle_manager.get_participant_by_ticket(ticket_id)
            
            if not participant:
                return jsonify({'success': False, 'message': 'Participant not found'})
            
            if participant.get('is_winner', False):
                return jsonify({'success': False, 'message': 'Participant already won'})
            
            # Mark as winner
            raffle_manager.winners.add(ticket_id)
            raffle_manager.participants[ticket_id]['is_winner'] = True
            raffle_manager.participants[ticket_id]['win_time'] = datetime.now(timezone.utc).isoformat()
            raffle_manager._save_raffle_data()
            
            # Send winner notification
            try:
                raffle_service.send_winner_notification(participant)
            except Exception as e:
                logger.warning(f"Failed to send winner notification: {e}")
            
            return jsonify({
                'success': True, 
                'message': 'Winner selected successfully',
                'winner': participant
            })
        else:
            # Random selection
            result = raffle_service.select_winner()
            return jsonify(result)
    except Exception as e:
        logger.error(f"Error selecting winner: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/sync-participants', methods=['POST'])
def api_sync_participants():
    """Manually sync participants from Google Sheets"""
    try:
        result = raffle_service.sync_participants()
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error syncing participants: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/generate-qr', methods=['POST'])
def api_generate_qr():
    """Generate QR codes"""
    try:
        qr_type = request.json.get('type', 'all')
        form_url = request.json.get('form_url') or config.GOOGLE_FORM_URL
        
        if qr_type == 'all':
            results = qr_generator.generate_all_formats(form_url)
        elif qr_type == 'basic':
            result = qr_generator.generate_basic_qr(form_url)
            results = {'basic': result}
        elif qr_type == 'styled':
            result = qr_generator.generate_styled_qr(form_url)
            results = {'styled': result}
        elif qr_type == 'branded':
            result = qr_generator.generate_branded_qr(form_url)
            results = {'branded': result}
        else:
            return jsonify({'success': False, 'message': 'Invalid QR type'})
        
        return jsonify({'success': True, 'results': results})
    except Exception as e:
        logger.error(f"Error generating QR codes: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/export-data', methods=['POST'])
def api_export_data():
    """Export data in specified format"""
    try:
        export_type = request.json.get('type', 'all')
        
        if export_type == 'all':
            results = data_exporter.export_all_formats()
        elif export_type == 'csv_participants':
            result = data_exporter.export_participants_csv()
            results = {'csv_participants': result}
        elif export_type == 'csv_winners':
            result = data_exporter.export_participants_csv(include_winners_only=True)
            results = {'csv_winners': result}
        elif export_type == 'excel':
            result = data_exporter.export_participants_excel()
            results = {'excel': result}
        elif export_type == 'json':
            result = data_exporter.export_json(include_raw_data=True)
            results = {'json': result}
        else:
            return jsonify({'success': False, 'message': 'Invalid export type'})
        
        return jsonify({'success': True, 'results': results})
    except Exception as e:
        logger.error(f"Error exporting data: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/participant/<ticket_id>')
def api_get_participant(ticket_id):
    """Get participant details"""
    try:
        participant = raffle_manager.get_participant_by_ticket(ticket_id)
        if participant:
            return jsonify({'success': True, 'participant': participant})
        else:
            return jsonify({'success': False, 'message': 'Participant not found'})
    except Exception as e:
        logger.error(f"Error getting participant: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/statistics')
def api_statistics():
    """Get current statistics"""
    try:
        stats = raffle_manager.get_statistics()
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/participants')
def api_participants():
    """Get all participants for the wheel"""
    try:
        all_participants = raffle_manager.get_all_participants()
        eligible_participants = raffle_manager.get_eligible_participants()
        
        return jsonify({
            'success': True,
            'participants': eligible_participants,
            'total_participants': len(all_participants),
            'eligible_count': len(eligible_participants)
        })
    except Exception as e:
        logger.error(f"Error getting participants: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/scheduler/status')
def api_scheduler_status():
    """Get scheduler status"""
    try:
        status = scheduler_service.get_status()
        return jsonify({
            'success': True,
            'scheduler': status
        })
    except Exception as e:
        logger.error(f"Error getting scheduler status: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/scheduler/start', methods=['POST'])
def api_scheduler_start():
    """Start the scheduler"""
    try:
        success = scheduler_service.start()
        if success:
            return jsonify({'success': True, 'message': 'Scheduler started successfully'})
        else:
            return jsonify({'success': False, 'message': 'Failed to start scheduler'})
    except Exception as e:
        logger.error(f"Error starting scheduler: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/scheduler/cleanup', methods=['POST'])
def api_scheduler_cleanup():
    """Clean up duplicate scheduler jobs"""
    try:
        success = scheduler_service.cleanup_duplicate_jobs()
        if success:
            return jsonify({'success': True, 'message': 'Duplicate jobs cleaned up successfully'})
        else:
            return jsonify({'success': False, 'message': 'Failed to clean up duplicate jobs'})
    except Exception as e:
        logger.error(f"Error cleaning up scheduler: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/scheduler/global-status', methods=['GET'])
def api_scheduler_global_status():
    """Get global status of all scheduler instances"""
    try:
        from raffle.scheduler_service import SchedulerService
        status = SchedulerService.get_global_status()
        return jsonify({'success': True, 'data': status})
    except Exception as e:
        logger.error(f"Error getting global scheduler status: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/scheduler/stop', methods=['POST'])
def api_scheduler_stop():
    """Stop the scheduler"""
    try:
        success = scheduler_service.stop()
        if success:
            return jsonify({'success': True, 'message': 'Scheduler stopped successfully'})
        else:
            return jsonify({'success': False, 'message': 'Failed to stop scheduler'})
    except Exception as e:
        logger.error(f"Error stopping scheduler: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/scheduler/restart', methods=['POST'])
def api_scheduler_restart():
    """Restart the scheduler"""
    try:
        success = scheduler_service.restart()
        if success:
            return jsonify({'success': True, 'message': 'Scheduler restarted successfully'})
        else:
            return jsonify({'success': False, 'message': 'Failed to restart scheduler'})
    except Exception as e:
        logger.error(f"Error restarting scheduler: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/remove-participant/<ticket_id>', methods=['DELETE'])
def api_remove_participant(ticket_id):
    """Remove a participant (admin function)"""
    try:
        success = raffle_manager.remove_participant(ticket_id)
        if success:
            return jsonify({'success': True, 'message': 'Participant removed successfully'})
        else:
            return jsonify({'success': False, 'message': 'Participant not found'})
    except Exception as e:
        logger.error(f"Error removing participant: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/download/<path:filename>')
def download_file(filename):
    """Download export files or QR codes"""
    try:
        # Check if it's an export file
        export_path = os.path.join(config.EXPORTS_DIR, filename)
        if os.path.exists(export_path):
            return send_file(export_path, as_attachment=True)
        
        # Check if it's a QR code
        qr_path = os.path.join(config.STATIC_DIR, 'qr_codes', filename)
        if os.path.exists(qr_path):
            return send_file(qr_path, as_attachment=True)
        
        return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        logger.error(f"Error downloading file: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    try:
        stats = raffle_manager.get_statistics()
        sheets_connected = sheets_service.test_connection() if sheets_service.service else False
        
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'statistics': stats,
            'services': {
                'google_sheets': sheets_connected,
                'raffle_manager': True,
                'email_service': True
            }
        })
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.errorhandler(404)
def not_found_error(error):
    return render_template('error.html', 
                         error="Page not found", 
                         error_code=404), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return render_template('error.html', 
                         error="Internal server error", 
                         error_code=500), 500

def initialize_app():
    """Initialize the application"""
    try:
        # Validate configuration
        config.validate_config()
        logger.info("Configuration validated successfully")
        
        # Create necessary directories
        os.makedirs(config.LOGS_DIR, exist_ok=True)
        os.makedirs(config.EXPORTS_DIR, exist_ok=True)
        os.makedirs(os.path.join(config.STATIC_DIR, 'qr_codes'), exist_ok=True)
        os.makedirs(os.path.dirname(raffle_manager.raffle_data_file), exist_ok=True)
        
        # Start the scheduler for automatic tasks
        logger.info("Starting background scheduler...")
        if scheduler_service.start():
            logger.info("Scheduler started successfully - automatic participant sync enabled")
        else:
            logger.warning("Failed to start scheduler - running in manual mode")
        
        logger.info("Application initialized successfully")
        return True
        
    except Exception as e:
        logger.error(f"Failed to initialize application: {e}")
        return False

if __name__ == '__main__':
    if initialize_app():
        app.run(
            host=config.HOST,
            port=config.PORT,
            debug=config.DEBUG
        )
    else:
        logger.error("Application initialization failed. Exiting.")
        sys.exit(1)