"""
Unified LLM Configuration Module (llm_config.py)
Author: DeepThought v1.0
Purpose: Single source of truth for all system modules to select, authenticate, and connect to an LLM provider.

Design Principles:
- Provider priority order defined in PROVIDER_PRIORITY list
- Auto-detection checks availability before selection
- Auth tokens sourced from shared token file (tokens.txt) or environment variables
- Returns a ready-to-use OpenAI-compatible client object
"""

import os
import socket
from typing import Optional, List


# --- CONFIGURATION CONSTANTS ---
PROVIDER_PRIORITY = ["lm_studio", "openai"]  # Try in this order; first available wins

LM_STUDIO_PORTS = [1234, 8090, 42069]        # Known LM Studio HTTP API ports
DEFAULT_LM_MODEL = "qwen/qwen3.1-8b"          # Default local model when using LM Studio
OPENAI_DEFAULT_MODEL = "gpt-4o-mini"           # Default cloud model when using OpenAI

TOKEN_FILE_PATH = r"C:\Users\Rob\.lmstudio\tokens.txt"  # Shared token file


# --- TOKEN MANAGEMENT (shared with Alarm Bell & UMP) ---
def get_token_for_provider(provider: str) -> Optional[str]:
    """Get auth token for a given provider. Priority: tokens.txt > env var."""
    
    if provider == "lm_studio":
        # Read from shared tokens file
        if os.path.exists(TOKEN_FILE_PATH):
            try:
                with open(TOKEN_FILE_PATH, 'r') as f:
                    content = f.read()
                    lines = content.splitlines()
                    for i, line in enumerate(lines):
                        if line.strip().upper() == "DEEP":
                            # Next non-empty line is the token
                            for j in range(i + 1, len(lines)):
                                tok = lines[j].strip()
                                if tok and tok.startswith('sk-'):
                                    return tok
            except IOError:
                pass
        
        # Fallback to env var
        return os.environ.get("LM_STUDIO_API_KEY") or os.environ.get("DEEP_TOKEN")
    
    elif provider == "openai":
        return os.environ.get("OPENAI_API_KEY")
    
    return None


# --- AVAILABILITY DETECTION ---
def is_lm_studio_available() -> bool:
    """Check if LM Studio HTTP API server is running on any known port."""
    # First try reading http-server.json as a hint
    config_file = r"C:\Users\Rob\.lmstudio\.internal\http-server.json"
    hinted_port = 1234
    
    try:
        import json
        with open(config_file, 'r') as f:
            config = json.load(f)
            hinted_port = config.get('port', 1234)
    except (IOError, KeyError):
        pass
    
    # Scan ports in priority order: hint first, then candidates
    for port in [hinted_port] + LM_STUDIO_PORTS:
        if port == hinted_port and port not in LM_STUDIO_PORTS:
            continue  # Already handled above
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex(('127.0.0.1', port))
            
            if result == 0:
                # Quick HTTP probe to verify it's the API server (not just any TCP listener)
                try:
                    import requests
                    resp = requests.get(f'http://localhost:{port}/v1/models', timeout=5)
                    if resp.status_code == 200 and 'data' in str(resp.json()):
                        sock.close()
                        return True
                except Exception:
                    pass
            
            sock.close()
        except Exception:
            continue
    
    return False


def is_openai_available() -> bool:
    """Check if OpenAI API key is configured."""
    return bool(os.environ.get("OPENAI_API_KEY"))


# --- CLIENT FACTORY (main entry point) ---
def get_llm_client(provider_hint: Optional[str] = None):
    """
    Get an LLM client based on provider availability and optional hint.
    
    Args:
        provider_hint: Preferred provider ("lm_studio" or "openai"). 
                       If None, auto-selects by PROVIDER_PRIORITY order.
    
    Returns:
        OpenAI-compatible client object (ready to use)
        
    Raises:
        RuntimeError if no available providers found
    """
    from openai import OpenAI
    
    # Determine which provider to try first
    candidates = []
    if provider_hint:
        candidates.append(provider_hint)
    
    for p in PROVIDER_PRIORITY:
        if p not in candidates:
            candidates.append(p)
    
    last_error = None
    
    for provider in candidates:
        # Check availability
        available = False
        base_url = None
        
        if provider == "lm_studio":
            available = is_lm_studio_available()
            token = get_token_for_provider("lm_studio")
            
            if not available or not token:
                continue
            
            # Get active port (reuse detection logic)
            config_file = r"C:\Users\Rob\.lmstudio\.internal\http-server.json"
            hinted_port = 1234
            try:
                import json
                with open(config_file, 'r') as f:
                    config = json.load(f)
                    hinted_port = config.get('port', 1234)
            except (IOError, KeyError):
                pass
            
            active_port = hinted_port if is_lm_studio_available() else LM_STUDIO_PORTS[0]
            base_url = f"http://localhost:{active_port}/v1"
        
        elif provider == "openai":
            available = is_openai_available()
            token = get_token_for_provider("openai")
            
            if not available or not token:
                continue
            
            base_url = None  # OpenAI uses default endpoint
        
        if available and base_url is not None:
            try:
                client_kwargs = {
                    "api_key": token,
                    "timeout": 30.0
                }
                
                if provider == "lm_studio" and base_url:
                    client_kwargs["base_url"] = base_url
                
                return OpenAI(**client_kwargs)
            except Exception as e:
                last_error = f"{provider}: {e}"
                continue
    
    raise RuntimeError(
        f"No available LLM providers. Tried: {candidates}. "
        f"Last error: {last_error or 'none'}.\n\n"
        f"To fix:\n"
        f"- Start LM Studio and enable HTTP API, OR\n"
        f'- Set OPENAI_API_KEY environment variable'
    )


# --- MODEL SELECTION HELPER ---
def get_model_for_provider(provider: str) -> str:
    """Get the default model name for a given provider."""
    if provider == "lm_studio":
        return DEFAULT_LM_MODEL
    elif provider == "openai":
        return OPENAI_DEFAULT_MODEL
    raise ValueError(f"Unknown provider: {provider}")


# --- AUTO-SELECT HELPER (convenience wrapper) ---
def auto_select_provider() -> str:
    """Auto-select the best available provider based on priority."""
    for p in PROVIDER_PRIORITY:
        if is_lm_studio_available():  # LM Studio always preferred when available
            return "lm_studio"
    
    if is_openai_available():
        return "openai"
    
    raise RuntimeError("No LLM providers available. Start LM Studio or set OPENAI_API_KEY.")


# --- USAGE EXAMPLES (for documentation) ---
"""
# In any module (Alarm Bell, UMP, etc.):

from config.llm_config import get_llm_client, auto_select_provider

# Auto-select best provider:
client = get_llm_client()  # Uses first available from PROVIDER_PRIORITY

# Force specific provider:
client = get_llm_client("lm_studio")  # Only LM Studio (raises if unavailable)
client = get_llm_client("openai")      # Only OpenAI (raises if no API key set)

# Get model name for selected provider:
provider = auto_select_provider()
model_name = get_model_for_provider(provider)

# Use the client:
response = client.chat.completions.create(
    model=model_name,
    messages=[{"role": "user", "content": prompt}],
    temperature=0.3
)
"""
