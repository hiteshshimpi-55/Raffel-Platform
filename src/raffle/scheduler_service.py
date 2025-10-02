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
import threading

# Global registry to track scheduler instances
_scheduler_instances = {}
_scheduler_lock = threading.Lock()


class SchedulerService:
    """Background scheduler service for automated tasks"""
    
    def __init__(self, raffle_service, config):
        self.raffle_service = raffle_service
        self.config = config
        self.scheduler = BackgroundScheduler()
        self.logger = logging.getLogger(__name__)
        self.is_running = False
        self._instance_id = id(self)  # Unique instance identifier
        
        # Set up event listeners
        self.scheduler.add_listener(self._job_executed, EVENT_JOB_EXECUTED)
        self.scheduler.add_listener(self._job_error, EVENT_JOB_ERROR)
        
        # Register cleanup on exit
        atexit.register(self.shutdown)
        
        self.logger.info(f"SchedulerService instance created: {self._instance_id}")
    
    def start(self):
        """Start the scheduler"""
        try:
            with _scheduler_lock:
                # Check if there's already a running scheduler instance
                for instance_id, instance in _scheduler_instances.items():
                    if instance.is_running:
                        self.logger.warning(f"Another scheduler instance ({instance_id}) is already running. Skipping start.")
                        return True
                
                if not self.is_running:
                    # Clean up any existing jobs first
                    self._cleanup_existing_jobs()
                    
                    # Add participant sync job - every 2 minutes
                    self.scheduler.add_job(
                        func=self._sync_participants_job,
                        trigger=IntervalTrigger(minutes=2),
                        id='sync_participants',
                        name='Sync Participants from Google Sheets',
                        replace_existing=True
                    )
                    
                    # Note: Winner selection is manual only - no automatic scheduling
                    
                    self.scheduler.start()
                    self.is_running = True
                    
                    # Register this instance
                    _scheduler_instances[self._instance_id] = self
                    
                    self.logger.info(f"Scheduler started successfully (instance: {self._instance_id})")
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
                
                # Remove from registry
                with _scheduler_lock:
                    if self._instance_id in _scheduler_instances:
                        del _scheduler_instances[self._instance_id]
                
                self.logger.info(f"Scheduler stopped successfully (instance: {self._instance_id})")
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
            self.logger.info(f"Shutting down scheduler (instance: {self._instance_id})...")
            self.scheduler.shutdown(wait=True)
            self.is_running = False
            
            # Remove from registry
            with _scheduler_lock:
                if self._instance_id in _scheduler_instances:
                    del _scheduler_instances[self._instance_id]
    
    def get_status(self):
        """Get scheduler status and job information"""
        if not self.is_running:
            return {
                'running': False,
                'jobs': []
            }
        
        jobs = []
        sync_job_count = 0
        for job in self.scheduler.get_jobs():
            if job.id == 'sync_participants':
                sync_job_count += 1
            jobs.append({
                'id': job.id,
                'name': job.name,
                'next_run_time': job.next_run_time.isoformat() if job.next_run_time else None,
                'trigger': str(job.trigger)
            })
        
        # Log warning if duplicate sync jobs are detected
        if sync_job_count > 1:
            self.logger.warning(f"WARNING: Found {sync_job_count} duplicate sync jobs! This may cause duplicate emails.")
        
        return {
            'running': self.is_running,
            'jobs': jobs,
            'sync_job_count': sync_job_count,
            'instance_id': self._instance_id
        }
    
    @staticmethod
    def get_global_status():
        """Get status of all scheduler instances"""
        with _scheduler_lock:
            instances = []
            for instance_id, instance in _scheduler_instances.items():
                instances.append({
                    'instance_id': instance_id,
                    'running': instance.is_running,
                    'jobs_count': len(instance.scheduler.get_jobs()) if instance.is_running else 0
                })
            
            return {
                'total_instances': len(_scheduler_instances),
                'running_instances': len([i for i in instances if i['running']]),
                'instances': instances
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
    
    def _cleanup_existing_jobs(self):
        """Clean up any existing jobs before starting"""
        try:
            # Remove any existing sync jobs to prevent duplicates
            existing_jobs = self.scheduler.get_jobs()
            for job in existing_jobs:
                if job.id == 'sync_participants':
                    self.scheduler.remove_job(job.id)
                    self.logger.info(f"Removed existing job: {job.id}")
        except Exception as e:
            self.logger.warning(f"Error cleaning up existing jobs: {e}")
    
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
    
    def cleanup_duplicate_jobs(self):
        """Remove duplicate sync jobs to prevent duplicate emails"""
        try:
            jobs = self.scheduler.get_jobs()
            sync_jobs = [job for job in jobs if job.id == 'sync_participants']
            
            if len(sync_jobs) > 1:
                self.logger.warning(f"Found {len(sync_jobs)} duplicate sync jobs, removing extras...")
                # Keep the first one, remove the rest
                for job in sync_jobs[1:]:
                    self.scheduler.remove_job(job.id)
                    self.logger.info(f"Removed duplicate job: {job.id}")
                return True
            else:
                self.logger.info("No duplicate sync jobs found")
                return True
        except Exception as e:
            self.logger.error(f"Error cleaning up duplicate jobs: {e}")
            return False
