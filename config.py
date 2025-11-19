"""Configuration module for the scientific article education system."""

from dataclasses import dataclass
from typing import Optional, Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass
class AgentConfig:
    """Configuration for individual agents."""
    model: str = "gemini-2.0-flash-exp"
    temperature: float = 0.7
    max_tokens: int = 4096
    
@dataclass
class SystemConfig:
    """System-wide configuration."""
    google_api_key: str = os.getenv("GOOGLE_API_KEY", "")
    default_target_language: str = "English"
    parallel_execution: bool = True
    verbose: bool = True
    
    def __post_init__(self):
        self.introduction_agent = AgentConfig(temperature=0.7)
        self.team_agent = AgentConfig(temperature=0.5)
        self.result_agent = AgentConfig(temperature=0.6)
        self.translation_agent = AgentConfig(temperature=0.3)
