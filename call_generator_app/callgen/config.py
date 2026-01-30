"""Configuration dataclasses for the call generator."""

from dataclasses import dataclass, field, asdict
from typing import Optional, Literal
import json


@dataclass
class CampaignConfig:
    """Configuration for campaign mode."""
    total_calls: int = 100
    timeframe_sec: int = 3600
    pace: Literal["FAST", "REAL_TIME"] = "FAST"
    arrival_model: Literal["Poisson", "Uniform"] = "Poisson"
    start_time_iso: Optional[str] = None  # If None, use current time


@dataclass
class GeneratorConfig:
    """Configuration for call generation."""
    mode: Literal["Continuous", "Campaign"] = "Continuous"
    seed: Optional[int] = None
    randomize_seed: bool = True
    
    # Continuous mode settings
    rate_per_sec: float = 0.5
    sporadic_enabled: bool = False
    burst_chance: float = 0.1
    burst_min_calls: int = 3
    burst_max_calls: int = 10
    lull_chance: float = 0.1
    lull_min_sec: int = 30
    lull_max_sec: int = 120
    
    # Campaign mode settings
    campaign: CampaignConfig = field(default_factory=CampaignConfig)


@dataclass
class DbConfig:
    """Database configuration."""
    enabled: bool = False
    dialect: str = "postgresql"  # postgresql, mssql, mysql, sqlite, custom-url
    sqlalchemy_url: str = ""
    odbc_string: str = ""
    
    # Connection params (for building URL)
    host: str = "localhost"
    port: str = ""
    username: str = ""
    password: str = ""
    database: str = ""
    
    table_name: str = "staging_calls"
    create_table: bool = True


@dataclass
class FileConfig:
    """File output configuration."""
    enabled: bool = True
    output_dir: str = "./output"
    prefix: str = "calls"
    file_type: Literal["JSONL", "JSON", "CSV"] = "JSONL"
    rotation: Literal["None", "Day", "Week", "Month"] = "Day"


@dataclass
class OutputConfig:
    """Output configuration."""
    batch_size: int = 100
    dry_run: bool = False
    db: DbConfig = field(default_factory=DbConfig)
    files: FileConfig = field(default_factory=FileConfig)


@dataclass
class AppConfig:
    """Complete application configuration."""
    generator: GeneratorConfig = field(default_factory=GeneratorConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> "AppConfig":
        """Create from dictionary."""
        generator_data = data.get("generator", {})
        campaign_data = generator_data.get("campaign", {})
        
        output_data = data.get("output", {})
        db_data = output_data.get("db", {})
        files_data = output_data.get("files", {})
        
        return cls(
            generator=GeneratorConfig(
                **{k: v for k, v in generator_data.items() if k != "campaign"},
                campaign=CampaignConfig(**campaign_data)
            ),
            output=OutputConfig(
                **{k: v for k, v in output_data.items() if k not in ("db", "files")},
                db=DbConfig(**db_data),
                files=FileConfig(**files_data)
            )
        )
    
    def save(self, filepath: str):
        """Save configuration to JSON file."""
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    @classmethod
    def load(cls, filepath: str) -> "AppConfig":
        """Load configuration from JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return cls.from_dict(data)

