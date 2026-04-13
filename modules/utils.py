"""
Utility Functions Module
Helper functions for the voice AI agent
"""

import os
import json
from datetime import datetime
from pathlib import Path


def format_timestamp(timestamp=None):
    """Format timestamp for display"""
    if timestamp is None:
        timestamp = datetime.now()
    return timestamp.strftime("%Y-%m-%d %H:%M:%S")


def format_file_size(size_bytes):
    """Format file size in human-readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def save_session_log(session_data, log_dir="logs"):
    """Save session data to log file"""
    try:
        log_path = Path(log_dir)
        log_path.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = log_path / f"session_{timestamp}.json"
        
        with open(log_file, 'w') as f:
            json.dump(session_data, f, indent=2)
        
        return str(log_file)
    except Exception as e:
        print(f"Error saving session log: {str(e)}")
        return None


def load_session_log(log_file):
    """Load session data from log file"""
    try:
        with open(log_file, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading session log: {str(e)}")
        return None


def validate_audio_file(file_path):
    """Validate audio file format and existence"""
    if not os.path.exists(file_path):
        return False, "File does not exist"
    
    valid_extensions = ['.wav', '.mp3', '.m4a', '.flac', '.ogg']
    file_ext = Path(file_path).suffix.lower()
    
    if file_ext not in valid_extensions:
        return False, f"Invalid file format. Supported: {', '.join(valid_extensions)}"
    
    return True, "Valid audio file"


def get_system_info():
    """Get system information for diagnostics"""
    import platform
    import torch
    
    info = {
        'platform': platform.system(),
        'platform_version': platform.version(),
        'python_version': platform.python_version(),
        'cuda_available': torch.cuda.is_available(),
    }
    
    if torch.cuda.is_available():
        info['cuda_version'] = torch.version.cuda
        info['gpu_name'] = torch.cuda.get_device_name(0)
    
    return info


def create_status_message(status, message, details=None):
    """Create standardized status message"""
    return {
        'status': status,  # 'success', 'error', 'warning', 'info'
        'message': message,
        'details': details or {},
        'timestamp': format_timestamp()
    }


def sanitize_filename(filename):
    """Sanitize filename to remove invalid characters"""
    # Remove invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Remove leading/trailing spaces and dots
    filename = filename.strip('. ')
    
    # Ensure filename is not empty
    if not filename:
        filename = "untitled"
    
    return filename


def estimate_audio_duration(file_path):
    """Estimate audio duration from file"""
    try:
        import soundfile as sf
        data, samplerate = sf.read(file_path)
        duration = len(data) / samplerate
        return duration
    except Exception as e:
        print(f"Error estimating duration: {str(e)}")
        return 0


def get_intent_emoji(intent):
    """Get emoji representation for intent"""
    emojis = {
        'create_file': '📄',
        'write_code': '💻',
        'summarize': '📝',
        'general_chat': '💬'
    }
    return emojis.get(intent, '❓')


def format_intent_display(intent_data):
    """Format intent data for display"""
    intent = intent_data.get('intent', 'unknown')
    confidence = intent_data.get('confidence', 0)
    
    emoji = get_intent_emoji(intent)
    confidence_bar = '█' * int(confidence * 10) + '░' * (10 - int(confidence * 10))
    
    return f"{emoji} **{intent.upper().replace('_', ' ')}** ({confidence:.0%})\n{confidence_bar}"


def check_dependencies():
    """Check if all required dependencies are installed"""
    required_modules = [
        'streamlit',
        'torch',
        'transformers',
        'sounddevice',
        'soundfile',
        'requests',
        'numpy'
    ]
    
    missing = []
    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing.append(module)
    
    return len(missing) == 0, missing