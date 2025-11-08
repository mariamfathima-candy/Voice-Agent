import logging
import os
from datetime import datetime
from typing import Optional, Dict, Any
import csv
import asyncio
from concurrent.futures import ThreadPoolExecutor

class PerformanceLogger:
    def __init__(self):
        self.start_times: Dict[str, float] = {}
        
    def start(self, operation: str) -> None:
        self.start_times[operation] = datetime.now().timestamp()
        
    def end(self, operation: str) -> float:
        if operation in self.start_times:
            end_time = datetime.now().timestamp()
            duration = (end_time - self.start_times[operation]) * 1000  # Convert to ms
            del self.start_times[operation]
            return duration
        return 0.0

class CallLogger:
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = log_dir
        self.performance = PerformanceLogger()
        self.executor = ThreadPoolExecutor(max_workers=2)
        self._setup_logging()
        
    def _setup_logging(self) -> None:
        """Setup logging configuration"""
        os.makedirs(self.log_dir, exist_ok=True)
        
        # Create new log file for each day
        log_file = os.path.join(
            self.log_dir,
            f"calls_{datetime.now().strftime('%Y%m%d')}.log"
        )
        
        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s | %(levelname)s | %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
    
    async def log_call(
        self,
        user_id: str,
        message: str,
        response: str,
        metrics: Optional[Dict[str, float]] = None
    ) -> None:
        """Log call details asynchronously"""
        try:
            # Use thread pool for file I/O
            await asyncio.get_event_loop().run_in_executor(
                self.executor,
                self._write_log,
                user_id,
                message,
                response,
                metrics
            )
        except Exception as e:
            logging.error(f"Failed to log call: {e}")
    
    def _write_log(
        self,
        user_id: str,
        message: str,
        response: str,
        metrics: Optional[Dict[str, float]]
    ) -> None:
        """Write log entry to file"""
        now = datetime.now()
        
        # Log to main log file
        log_entry = (
            f"\nUSER ({user_id}): {message}\n"
            f"AGENT: {response}\n"
        )
        if metrics:
            log_entry += f"METRICS: {metrics}\n"
        
        logging.info(log_entry)
        
        # Also append to CSV for analysis
        csv_path = os.path.join(self.log_dir, "call_logs.csv")
        csv_exists = os.path.exists(csv_path)
        
        with open(csv_path, mode='a', newline='') as f:
            writer = csv.writer(f)
            if not csv_exists:
                writer.writerow([
                    'timestamp', 'user_id', 'message',
                    'response', 'latency_ms'
                ])
            writer.writerow([
                now.isoformat(),
                user_id,
                message,
                response,
                metrics.get('total_latency', 0) if metrics else 0
            ])
    
    async def log_error(self, error: str, context: Optional[Dict[str, Any]] = None) -> None:
        """Log error details"""
        error_msg = f"ERROR: {error}"
        if context:
            error_msg += f"\nContext: {context}"
        logging.error(error_msg)

# Create global logger instance
call_logger = CallLogger()