"""
Configuration settings for the IRV Calculator
"""
import os

# Default configuration parameters
DEFAULT_CONFIG = {
    'search_radius_miles': 1.0,
    'min_radius_miles': 0.5,
    'max_radius_miles': 2.0,
    'min_comps_required': 1,
    'max_comps_used': 10,
    
    # Adjustment factors (can be modified by user)
    'adjustments': {
        'construction_type': {
            'frame': 0.0,      # Base reference
            'brick': 0.15,     # 15% premium for brick
            'stucco': 0.10,    # 10% premium for stucco
            'concrete': 0.20,  # 20% premium for concrete
            'steel': 0.25,     # 25% premium for steel
        },
        'pool': 50000,         # $50,000 for pool
        'outbuildings': 25000, # $25,000 for outbuildings
        'garage': 15000,       # $15,000 for garage
        'fireplace': 5000,     # $5,000 for fireplace
        'central_air': 8000,   # $8,000 for central air
        'hardwood_floors': 10000, # $10,000 for hardwood floors
    },
    
    # Geocoding settings
    'geocoding': {
        'timeout': 10,
        'retry_attempts': 3,
        'fallback_to_zip': True,
    },
    
    # Output settings
    'output': {
        'include_original_data': True,
        'include_comp_details': True,
        'include_geocoding_info': True,
    }
}

# File paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')
LOG_DIR = os.path.join(BASE_DIR, 'logs')

# Create directories if they don't exist
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)



