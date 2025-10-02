"""
Scheduler Service for Raffle Platform

This module handles background scheduling tasks including:
- Automatic participant syncing from Google Sheets
- Winner selection scheduling
- Other periodic tasks

Author: Assistant
"""

import logging
from datetime import datetime, timezone
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
from apscheduler.events import EVENT_JOB_EXECUTED, EVENT_JOB_ERROR
import atexit


class SchedulerService:
    """Background scheduler service for automated tasks"""
    
    def __init__(self, raffle_service, config):
        self.raffle_service = raffle_service
        self.config = config
        self.scheduler = BackgroundScheduler()
        self.logger = logging.getLogger(__name__)
        self.is_running = False
        
        # Set up event listeners
        self.scheduler.add_listener(self._job_executed, EVENT_JOB_EXECUTED)
        self.scheduler.add_listener(self._job_error, EVENT_JOB_ERROR)
        
        # Register cleanup on exit
        atexit.register(self.shutdown)
    
    def start(self):
        """Start the scheduler"""
        try:
            if not self.is_running:
                # Add participant sync job - every minute
                self.scheduler.add_job(
                    func=self._sync_participants_job,
                    trigger=IntervalTrigger(minutes=1),
                    id='sync_participants',
                    name='Sync Participants from Google Sheets',
                    replace_existing=True
                )
                
                # Note: Winner selection is manual only - no automatic scheduling
                
                self.scheduler.start()
                self.is_running = True
                self.logger.info("Scheduler started successfully")
                return True
            else:
                self.logger.warning("Scheduler is already running")
                return True
        except Exception as e:
            self.logger.error(f"Failed to start scheduler: {e}")
            return False
    
    def stop(self):
        """Stop the scheduler"""
        try:
            if self.is_running:
                self.scheduler.shutdown(wait=False)
                self.is_running = False
                self.logger.info("Scheduler stopped successfully")
                return True
            else:
                self.logger.warning("Scheduler is not running")
                return True
        except Exception as e:
            self.logger.error(f"Failed to stop scheduler: {e}")
            return False
    
    def restart(self):
        """Restart the scheduler"""
        self.logger.info("Restarting scheduler...")
        self.stop()
        return self.start()
    
    def shutdown(self):
        """Shutdown the scheduler (called on exit)"""
        if self.is_running:
            self.logger.info("Shutting down scheduler...")
            self.scheduler.shutdown(wait=True)
            self.is_running = False
    
    def get_status(self):
        """Get scheduler status and job information"""
        if not self.is_running:
            return {
                'running': False,
                'jobs': []
            }
        
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                'id': job.id,
                'name': job.name,
                'next_run_time': job.next_run_time.isoformat() if job.next_run_time else None,
                'trigger': str(job.trigger)
            })
        
        return {
            'running': self.is_running,
            'jobs': jobs
        }
    
    def _sync_participants_job(self):
        """Background job to sync participants from Google Sheets"""
        try:
            self.logger.info("Starting automatic participant sync...")
            result = self.raffle_service.sync_participants()
            
            if result.get('success'):
                added_count = result.get('added_count', 0)
                if added_count > 0:
                    self.logger.info(f"Automatic sync completed: {added_count} new participants added")
                else:
                    self.logger.debug("Automatic sync completed: no new participants")
            else:
                self.logger.warning(f"Automatic sync failed: {result.get('message', 'Unknown error')}")
                
        except Exception as e:
            self.logger.error(f"Error in automatic participant sync: {e}")
    
    def _job_executed(self, event):
        """Handle job execution events"""
        self.logger.debug(f"Job '{event.job_id}' executed successfully")
    
    def _job_error(self, event):
        """Handle job error events"""
        self.logger.error(f"Job '{event.job_id}' failed with exception: {event.exception}")
    
    def add_custom_job(self, func, trigger, job_id, name=None, **kwargs):
        """Add a custom job to the scheduler"""
        try:
            self.scheduler.add_job(
                func=func,
                trigger=trigger,
                id=job_id,
                name=name or job_id,
                replace_existing=True,
                **kwargs
            )
            self.logger.info(f"Added custom job '{job_id}' to scheduler")
            return True
        except Exception as e:
            self.logger.error(f"Failed to add custom job '{job_id}': {e}")
            return False
    
    def remove_job(self, job_id):
        """Remove a job from the scheduler"""
        try:
            self.scheduler.remove_job(job_id)
            self.logger.info(f"Removed job '{job_id}' from scheduler")
            return True
        except Exception as e:
            self.logger.error(f"Failed to remove job '{job_id}': {e}")
            return False
