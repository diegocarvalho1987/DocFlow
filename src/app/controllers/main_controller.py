"""
Main controller for DocFlow GUI
Manages processing threads and log consumption
"""
import threading
import queue
import time
from ..core.service import CoreService
from ..utils.logger import get_logger


class MainController:
    """Controller that manages the processing workflow and threading"""
    
    def __init__(self, settings):
        self.settings = settings
        self.logger = get_logger(__name__)
        self.log_queue = queue.Queue()
        self._worker_thread = None
        self._stop_event = threading.Event()
        self.core_service = None

    def start_job(self, param=None):
        """
        Start processing job in background thread
        
        Args:
            param: Optional parameter for processing
        """
        if self._worker_thread and self._worker_thread.is_alive():
            self.logger.warning("Processing is already in progress.")
            return
        self._stop_event.clear()
        self.core_service = CoreService(self.settings, self._stop_event, self.log_queue)
        self._worker_thread = threading.Thread(target=self.core_service.run, args=(param,), daemon=True)
        self._worker_thread.start()
        self.logger.info("Processing started by user.")

    def stop_job(self):
        """Stop current processing job"""
        if self._worker_thread and self._worker_thread.is_alive():
            self.logger.info("Stopping processing...")
            self._stop_event.set()
        else:
            self.logger.info("No processing in progress.")

    def consume_logs(self):
        """
        Consume logs from queue for interface display
        Called by views to drain the queue
        
        Returns:
            List of log messages
        """
        logs = []
        while not self.log_queue.empty():
            logs.append(self.log_queue.get())
        return logs

    def shutdown(self):
        """Shutdown controller and cleanup threads"""
        self.stop_job()
        if self._worker_thread:
            self._worker_thread.join(timeout=2)
        self.logger.info("System shutdown by user.")


