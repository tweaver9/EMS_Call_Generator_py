"""Call generation engine."""

import threading
import time
import random
from datetime import datetime, timedelta, timezone
from typing import List, Optional
from .config import AppConfig
from .generator import CallGenerator
from .logging_utils import LogQueue
from .sinks.base import Sink
from .sinks.file_sink import FileSink
from .sinks.db_sink import DbSink, build_sqlalchemy_url, build_url_from_odbc
from .time_utils import parse_iso_or_now


class EngineStats:
    """Thread-safe statistics."""
    
    def __init__(self):
        self.lock = threading.Lock()
        self.generated = 0
        self.written = 0
        self.errors = 0
        self.last_error = ""
        self.progress = 0.0  # For campaign mode (0.0 to 1.0)
    
    def increment_generated(self):
        with self.lock:
            self.generated += 1
    
    def increment_written(self, count: int = 1):
        with self.lock:
            self.written += count
    
    def increment_errors(self):
        with self.lock:
            self.errors += 1
    
    def set_last_error(self, error: str):
        with self.lock:
            self.last_error = error
    
    def set_progress(self, progress: float):
        with self.lock:
            self.progress = max(0.0, min(1.0, progress))
    
    def get_snapshot(self) -> dict:
        with self.lock:
            return {
                'generated': self.generated,
                'written': self.written,
                'errors': self.errors,
                'last_error': self.last_error,
                'progress': self.progress
            }
    
    def reset(self):
        with self.lock:
            self.generated = 0
            self.written = 0
            self.errors = 0
            self.last_error = ""
            self.progress = 0.0


class CallGeneratorEngine:
    """Main engine for call generation."""
    
    def __init__(self, config: AppConfig, log_queue: LogQueue):
        """Initialize engine.
        
        Args:
            config: Application configuration
            log_queue: Log queue for messages
        """
        self.config = config
        self.log = log_queue
        self.stats = EngineStats()
        
        self.stop_event = threading.Event()
        self.thread: Optional[threading.Thread] = None
        self.running = False
    
    def start(self):
        """Start the generation engine in a background thread."""
        if self.running:
            self.log.warning("Engine already running")
            return
        
        self.stop_event.clear()
        self.stats.reset()
        self.running = True
        
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        
        self.log.info("Engine started")
    
    def stop(self):
        """Stop the generation engine."""
        if not self.running:
            return
        
        self.log.info("Stopping engine...")
        self.stop_event.set()
        
        if self.thread:
            self.thread.join(timeout=5.0)
        
        self.running = False
        self.log.info("Engine stopped")
    
    def is_running(self) -> bool:
        """Check if engine is running."""
        return self.running
    
    def _run(self):
        """Main engine loop (runs in background thread)."""
        try:
            if self.config.generator.mode == "Continuous":
                self._run_continuous()
            else:
                self._run_campaign()
        except Exception as e:
            self.log.error(f"Engine error: {str(e)}")
            self.stats.set_last_error(str(e))
            self.stats.increment_errors()
        finally:
            self.running = False
    
    def _run_continuous(self):
        """Run in continuous mode."""
        self.log.info("Running in Continuous mode")
        
        # Initialize generator
        seed = self._get_seed()
        generator = CallGenerator(seed)
        self.log.info(f"Generator seed: {seed}")
        
        # Initialize sinks
        sinks = self._create_sinks()
        if not sinks:
            self.log.error("No output sinks configured")
            return
        
        for sink in sinks:
            sink.open()
        
        try:
            batch = []
            current_time = datetime.now(timezone.utc)
            
            while not self.stop_event.is_set():
                # Generate next call time
                if self.config.generator.sporadic_enabled:
                    current_time = self._next_time_sporadic(current_time, generator.rng)
                else:
                    # Poisson process
                    rate = self.config.generator.rate_per_sec
                    if rate > 0:
                        delay = random.expovariate(rate)
                        current_time += timedelta(seconds=delay)
                    else:
                        time.sleep(0.1)
                        continue
                
                # Generate call
                call = generator.generate_call(current_time)
                self.stats.increment_generated()
                
                if not self.config.output.dry_run:
                    batch.append(call)
                else:
                    self.log.info(f"[DRY RUN] Generated: {call['call_number']}")
                
                # Write batch if full
                if len(batch) >= self.config.output.batch_size:
                    self._write_batch(sinks, batch)
                    batch = []
                
                # Small sleep to keep UI responsive
                time.sleep(0.01)
            
            # Write remaining batch
            if batch and not self.config.output.dry_run:
                self._write_batch(sinks, batch)
        
        finally:
            for sink in sinks:
                sink.close()

    def _run_campaign(self):
        """Run in campaign mode."""
        campaign = self.config.generator.campaign
        self.log.info(f"Running Campaign: {campaign.total_calls} calls in {campaign.timeframe_sec}s")
        self.log.info(f"Pace: {campaign.pace}, Arrival: {campaign.arrival_model}")

        # Initialize generator
        seed = self._get_seed()
        generator = CallGenerator(seed)
        self.log.info(f"Generator seed: {seed}")

        # Initialize sinks
        sinks = self._create_sinks()
        if not sinks:
            self.log.error("No output sinks configured")
            return

        for sink in sinks:
            sink.open()

        try:
            # Generate call timestamps
            start_time = parse_iso_or_now(campaign.start_time_iso)
            call_times = self._generate_campaign_times(
                start_time,
                campaign.total_calls,
                campaign.timeframe_sec,
                campaign.arrival_model,
                generator.rng
            )

            batch = []

            if campaign.pace == "FAST":
                # Generate as fast as possible
                for i, call_time in enumerate(call_times):
                    if self.stop_event.is_set():
                        break

                    call = generator.generate_call(call_time)
                    self.stats.increment_generated()

                    if not self.config.output.dry_run:
                        batch.append(call)
                    else:
                        self.log.info(f"[DRY RUN] Generated: {call['call_number']}")

                    # Write batch if full
                    if len(batch) >= self.config.output.batch_size:
                        self._write_batch(sinks, batch)
                        batch = []

                    # Update progress
                    self.stats.set_progress((i + 1) / campaign.total_calls)

                    # Small sleep to keep UI responsive
                    if i % 10 == 0:
                        time.sleep(0.001)

            else:  # REAL_TIME
                # Align wall clock to simulated time
                wall_start = time.time()

                for i, call_time in enumerate(call_times):
                    if self.stop_event.is_set():
                        break

                    # Calculate when this call should be generated (wall clock)
                    sim_offset = (call_time - start_time).total_seconds()
                    target_wall_time = wall_start + sim_offset

                    # Wait until target time
                    while time.time() < target_wall_time:
                        if self.stop_event.is_set():
                            break
                        time.sleep(0.01)

                    if self.stop_event.is_set():
                        break

                    call = generator.generate_call(call_time)
                    self.stats.increment_generated()

                    if not self.config.output.dry_run:
                        batch.append(call)
                    else:
                        self.log.info(f"[DRY RUN] Generated: {call['call_number']}")

                    # Write batch if full
                    if len(batch) >= self.config.output.batch_size:
                        self._write_batch(sinks, batch)
                        batch = []

                    # Update progress
                    self.stats.set_progress((i + 1) / campaign.total_calls)

            # Write remaining batch
            if batch and not self.config.output.dry_run:
                self._write_batch(sinks, batch)

            self.stats.set_progress(1.0)
            self.log.info("Campaign complete!")

        finally:
            for sink in sinks:
                sink.close()

    def _generate_campaign_times(self, start_time: datetime, total_calls: int,
                                 timeframe_sec: int, arrival_model: str,
                                 rng: random.Random) -> List[datetime]:
        """Generate call timestamps for campaign.

        Args:
            start_time: Campaign start time
            total_calls: Number of calls to generate
            timeframe_sec: Timeframe in seconds
            arrival_model: "Poisson" or "Uniform"
            rng: Random number generator

        Returns:
            List of datetime objects (sorted)
        """
        times = []

        if arrival_model == "Uniform":
            # Uniformly distributed
            for i in range(total_calls):
                offset = (i / total_calls) * timeframe_sec
                times.append(start_time + timedelta(seconds=offset))
        else:  # Poisson
            # Poisson process
            current_offset = 0.0
            rate = total_calls / timeframe_sec

            for _ in range(total_calls):
                if rate > 0:
                    inter_arrival = rng.expovariate(rate)
                    current_offset += inter_arrival
                else:
                    current_offset += timeframe_sec / total_calls

                times.append(start_time + timedelta(seconds=current_offset))

        # Sort and ensure within timeframe
        times.sort()
        return times

    def _next_time_sporadic(self, current_time: datetime, rng: random.Random) -> datetime:
        """Calculate next call time with sporadic bursts/lulls.

        Args:
            current_time: Current simulated time
            rng: Random number generator

        Returns:
            Next call time
        """
        cfg = self.config.generator

        # Check for lull
        if rng.random() < cfg.lull_chance:
            lull_sec = rng.uniform(cfg.lull_min_sec, cfg.lull_max_sec)
            self.log.info(f"Lull: {lull_sec:.1f}s")
            time.sleep(min(lull_sec, 5.0))  # Cap real sleep at 5s
            return current_time + timedelta(seconds=lull_sec)

        # Check for burst
        if rng.random() < cfg.burst_chance:
            burst_calls = rng.randint(cfg.burst_min_calls, cfg.burst_max_calls)
            self.log.info(f"Burst: {burst_calls} calls")
            # Burst means very short inter-arrival
            delay = rng.uniform(0.1, 2.0)
            return current_time + timedelta(seconds=delay)

        # Normal Poisson arrival
        rate = cfg.rate_per_sec
        if rate > 0:
            delay = rng.expovariate(rate)
        else:
            delay = 1.0

        return current_time + timedelta(seconds=delay)

    def _get_seed(self) -> int:
        """Get seed for random number generator."""
        if self.config.generator.randomize_seed or self.config.generator.seed is None:
            return random.randint(0, 2**31 - 1)
        return self.config.generator.seed

    def _create_sinks(self) -> List[Sink]:
        """Create output sinks based on configuration."""
        sinks = []

        # File sink
        if self.config.output.files.enabled:
            file_sink = FileSink(
                self.config.output.files.output_dir,
                self.config.output.files.prefix,
                self.config.output.files.rotation,
                self.config.output.files.file_type
            )
            sinks.append(file_sink)
            self.log.info(f"File output enabled: {self.config.output.files.output_dir} ({self.config.output.files.file_type})")

        # Database sink
        if self.config.output.db.enabled:
            url = self._get_db_url()
            if url:
                db_sink = DbSink(
                    url,
                    self.config.output.db.table_name,
                    self.config.output.db.create_table
                )
                sinks.append(db_sink)
                self.log.info(f"Database output enabled: {self.config.output.db.table_name}")
            else:
                self.log.error("Database enabled but no valid URL")

        return sinks

    def _get_db_url(self) -> Optional[str]:
        """Get database URL from configuration."""
        db_cfg = self.config.output.db

        # Priority 1: Direct SQLAlchemy URL
        if db_cfg.sqlalchemy_url:
            return db_cfg.sqlalchemy_url

        # Priority 2: ODBC connection string
        if db_cfg.odbc_string:
            return build_url_from_odbc(db_cfg.odbc_string)

        # Priority 3: Build from parameters
        if db_cfg.host or db_cfg.database:
            return build_sqlalchemy_url(
                db_cfg.dialect,
                db_cfg.host,
                db_cfg.port,
                db_cfg.username,
                db_cfg.password,
                db_cfg.database
            )

        return None

    def _write_batch(self, sinks: List[Sink], batch: List[dict]):
        """Write batch to all sinks."""
        for sink in sinks:
            try:
                sink.write_batch(batch)
                self.stats.increment_written(len(batch))
            except Exception as e:
                error_msg = f"Sink error: {str(e)}"
                self.log.error(error_msg)
                self.stats.set_last_error(error_msg)
                self.stats.increment_errors()

