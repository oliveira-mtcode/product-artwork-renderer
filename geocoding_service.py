"""
Geocoding service with fallback mechanisms
"""
import logging
import time
from typing import Tuple, Optional, Dict, Any
from geopy.geocoders import Nominatim, GoogleV3
from geopy.exc import GeocoderTimedOut, GeocoderServiceError, GeocoderQuotaExceeded
from geopy.distance import geodesic
import pandas as pd
import re

class GeocodingService:
    """
    Handles geocoding of addresses with multiple fallback strategies
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.geocoders = []
        self._setup_geocoders()
        self.logger = logging.getLogger(__name__)
        
    def _setup_geocoders(self):
        """Initialize multiple geocoding services for fallback"""
        try:
            # Primary: Nominatim (free, no API key required)
            self.geocoders.append(Nominatim(
                user_agent="IRV_Calculator",
                timeout=self.config['geocoding']['timeout']
            ))
        except Exception as e:
            self.logger.warning(f"Failed to initialize Nominatim: {e}")
            
        # Note: GoogleV3 requires API key - uncomment if you have one
        # try:
        #     self.geocoders.append(GoogleV3(api_key="YOUR_API_KEY"))
        # except Exception as e:
        #     self.logger.warning(f"Failed to initialize GoogleV3: {e}")
    
    def _clean_address(self, address: str) -> str:
        """Clean and normalize address string"""
        if pd.isna(address) or not address:
            return ""
        
        # Remove extra whitespace and normalize
        address = str(address).strip()
        
        # Basic cleaning
        address = re.sub(r'\s+', ' ', address)  # Multiple spaces to single
        address = re.sub(r'[^\w\s,.-]', '', address)  # Remove special chars except basic punctuation
        
        return address
    
    def _extract_zip_code(self, address: str) -> Optional[str]:
        """Extract ZIP code from address for fallback geocoding"""
        if not address:
            return None
            
        # Look for 5-digit ZIP code
        zip_match = re.search(r'\b(\d{5})\b', address)
        if zip_match:
            return zip_match.group(1)
        return None
    
    def geocode_address(self, address: str) -> Tuple[Optional[float], Optional[float], Dict[str, Any]]:
        """
        Geocode an address and return (lat, lon, metadata)
        
        Returns:
            Tuple of (latitude, longitude, metadata_dict)
            Returns (None, None, {}) if geocoding fails
        """
        if not address:
            return None, None, {"error": "Empty address"}
        
        cleaned_address = self._clean_address(address)
        if not cleaned_address:
            return None, None, {"error": "Address could not be cleaned"}
        
        metadata = {
            "original_address": address,
            "cleaned_address": cleaned_address,
            "geocoding_method": None,
            "attempts": 0
        }
        
        # Try each geocoder
        for i, geocoder in enumerate(self.geocoders):
            for attempt in range(self.config['geocoding']['retry_attempts']):
                try:
                    metadata["attempts"] += 1
                    self.logger.debug(f"Geocoding attempt {attempt + 1} with geocoder {i}: {cleaned_address}")
                    
                    location = geocoder.geocode(cleaned_address, timeout=self.config['geocoding']['timeout'])
                    
                    if location:
                        metadata["geocoding_method"] = f"geocoder_{i}"
                        metadata["confidence"] = getattr(location, 'confidence', None)
                        metadata["raw_response"] = str(location)
                        
                        self.logger.info(f"Successfully geocoded: {cleaned_address} -> ({location.latitude}, {location.longitude})")
                        return location.latitude, location.longitude, metadata
                    
                except (GeocoderTimedOut, GeocoderServiceError, GeocoderQuotaExceeded) as e:
                    self.logger.warning(f"Geocoding attempt {attempt + 1} failed: {e}")
                    if attempt < self.config['geocoding']['retry_attempts'] - 1:
                        time.sleep(1)  # Brief delay before retry
                    continue
                except Exception as e:
                    self.logger.error(f"Unexpected geocoding error: {e}")
                    break
        
        # Fallback to ZIP code geocoding if enabled
        if self.config['geocoding']['fallback_to_zip']:
            zip_code = self._extract_zip_code(cleaned_address)
            if zip_code:
                self.logger.info(f"Attempting ZIP code fallback for: {zip_code}")
                lat, lon, zip_metadata = self._geocode_zip_code(zip_code)
                if lat and lon:
                    metadata.update(zip_metadata)
                    metadata["geocoding_method"] = "zip_fallback"
                    return lat, lon, metadata
        
        metadata["error"] = "All geocoding methods failed"
        self.logger.error(f"Failed to geocode address: {cleaned_address}")
        return None, None, metadata
    
    def _geocode_zip_code(self, zip_code: str) -> Tuple[Optional[float], Optional[float], Dict[str, Any]]:
        """Fallback geocoding using ZIP code only"""
        try:
            # Try to geocode just the ZIP code
            for geocoder in self.geocoders:
                try:
                    location = geocoder.geocode(zip_code, timeout=self.config['geocoding']['timeout'])
                    if location:
                        return location.latitude, location.longitude, {
                            "zip_code": zip_code,
                            "fallback_method": "zip_code_geocoding"
                        }
                except Exception as e:
                    self.logger.warning(f"ZIP code geocoding failed: {e}")
                    continue
        except Exception as e:
            self.logger.error(f"ZIP code fallback failed: {e}")
        
        return None, None, {"error": "ZIP code geocoding failed"}
    
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points in miles"""
        if None in [lat1, lon1, lat2, lon2]:
            return float('inf')
        
        try:
            point1 = (lat1, lon1)
            point2 = (lat2, lon2)
            distance_km = geodesic(point1, point2).kilometers
            distance_miles = distance_km * 0.621371
            return distance_miles
        except Exception as e:
            self.logger.error(f"Distance calculation failed: {e}")
            return float('inf')
    
    def geocode_dataframe(self, df: pd.DataFrame, address_column: str) -> pd.DataFrame:
        """
        Geocode all addresses in a DataFrame
        
        Args:
            df: DataFrame containing addresses
            address_column: Name of the column containing addresses
            
        Returns:
            DataFrame with added latitude, longitude, and geocoding metadata columns
        """
        self.logger.info(f"Starting geocoding for {len(df)} addresses")
        
        # Initialize new columns
        df['latitude'] = None
        df['longitude'] = None
        df['geocoding_method'] = None
        df['geocoding_confidence'] = None
        df['geocoding_error'] = None
        
        successful_geocodes = 0
        failed_geocodes = 0
        
        for idx, row in df.iterrows():
            address = row[address_column]
            
            self.logger.info(f"Geocoding {idx + 1}/{len(df)}: {address}")
            
            lat, lon, metadata = self.geocode_address(address)
            
            if lat and lon:
                df.at[idx, 'latitude'] = lat
                df.at[idx, 'longitude'] = lon
                df.at[idx, 'geocoding_method'] = metadata.get('geocoding_method', 'unknown')
                df.at[idx, 'geocoding_confidence'] = metadata.get('confidence')
                successful_geocodes += 1
            else:
                df.at[idx, 'geocoding_error'] = metadata.get('error', 'Unknown error')
                failed_geocodes += 1
            
            # Rate limiting - be respectful to geocoding services
            time.sleep(0.1)
        
        self.logger.info(f"Geocoding complete: {successful_geocodes} successful, {failed_geocodes} failed")
        return df



