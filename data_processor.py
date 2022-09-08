"""
Data processing and normalization for IRV Calculator
"""
import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Tuple, Any, Optional
import re

class DataProcessor:
    """
    Handles data reading, cleaning, and normalization
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Expected column mappings for insured homes
        self.insured_homes_columns = {
            'address': ['address', 'property_address', 'location', 'street_address'],
            'square_feet': ['sq_ft', 'square_feet', 'sqft', 'size', 'area'],
            'construction_type': ['construction', 'construction_type', 'build_type', 'material'],
            'insured_value': ['insured_value', 'coverage', 'policy_value', 'replacement_value'],
            'year_built': ['year_built', 'built_year', 'construction_year'],
            'bedrooms': ['bedrooms', 'beds', 'bed_count'],
            'bathrooms': ['bathrooms', 'baths', 'bath_count'],
            'pool': ['pool', 'has_pool', 'swimming_pool'],
            'garage': ['garage', 'has_garage', 'garage_spaces'],
            'outbuildings': ['outbuildings', 'shed', 'barn', 'workshop'],
            'fireplace': ['fireplace', 'has_fireplace'],
            'central_air': ['central_air', 'ac', 'air_conditioning'],
            'hardwood_floors': ['hardwood', 'hardwood_floors', 'wood_floors']
        }
        
        # Expected column mappings for comparable sales
        self.comps_columns = {
            'address': ['address', 'property_address', 'location', 'street_address'],
            'square_feet': ['sq_ft', 'square_feet', 'sqft', 'size', 'area'],
            'construction_type': ['construction', 'construction_type', 'build_type', 'material'],
            'sale_price': ['price', 'sale_price', 'sold_price', 'purchase_price'],
            'sale_date': ['sale_date', 'date_sold', 'closing_date', 'transaction_date'],
            'year_built': ['year_built', 'built_year', 'construction_year'],
            'bedrooms': ['bedrooms', 'beds', 'bed_count'],
            'bathrooms': ['bathrooms', 'baths', 'bath_count'],
            'pool': ['pool', 'has_pool', 'swimming_pool'],
            'garage': ['garage', 'has_garage', 'garage_spaces'],
            'outbuildings': ['outbuildings', 'shed', 'barn', 'workshop'],
            'fireplace': ['fireplace', 'has_fireplace'],
            'central_air': ['central_air', 'ac', 'air_conditioning'],
            'hardwood_floors': ['hardwood', 'hardwood_floors', 'wood_floors']
        }
    
    def _find_column(self, df: pd.DataFrame, column_mapping: Dict[str, List[str]]) -> Dict[str, str]:
        """Find the best matching column for each required field"""
        found_columns = {}
        
        for field, possible_names in column_mapping.items():
            found = False
            for possible_name in possible_names:
                # Try exact match first
                if possible_name in df.columns:
                    found_columns[field] = possible_name
                    found = True
                    break
                
                # Try case-insensitive match
                for col in df.columns:
                    if col.lower() == possible_name.lower():
                        found_columns[field] = col
                        found = True
                        break
                
                if found:
                    break
            
            if not found:
                self.logger.warning(f"Could not find column for field: {field}")
        
        return found_columns
    
    def _normalize_construction_type(self, construction_type: str) -> str:
        """Normalize construction type to standard values"""
        if pd.isna(construction_type):
            return 'frame'
        
        construction_type = str(construction_type).lower().strip()
        
        # Mapping to standard types
        if any(x in construction_type for x in ['brick', 'masonry']):
            return 'brick'
        elif any(x in construction_type for x in ['stucco', 'plaster']):
            return 'stucco'
        elif any(x in construction_type for x in ['concrete', 'block', 'cinder']):
            return 'concrete'
        elif any(x in construction_type for x in ['steel', 'metal']):
            return 'steel'
        elif any(x in construction_type for x in ['frame', 'wood', 'timber']):
            return 'frame'
        else:
            return 'frame'  # Default to frame
    
    def _normalize_boolean(self, value: Any) -> bool:
        """Normalize various boolean representations to True/False"""
        if pd.isna(value):
            return False
        
        if isinstance(value, bool):
            return value
        
        value_str = str(value).lower().strip()
        
        if value_str in ['yes', 'y', 'true', '1', 'has', 'present']:
            return True
        elif value_str in ['no', 'n', 'false', '0', 'none', 'absent']:
            return False
        
        # Try to convert to number
        try:
            num_value = float(value_str)
            return num_value > 0
        except (ValueError, TypeError):
            return False
    
    def _clean_numeric(self, value: Any, default: float = 0.0) -> float:
        """Clean and convert numeric values"""
        if pd.isna(value):
            return default
        
        if isinstance(value, (int, float)):
            return float(value)
        
        # Remove common non-numeric characters
        value_str = str(value).replace('$', '').replace(',', '').replace('%', '').strip()
        
        try:
            return float(value_str)
        except (ValueError, TypeError):
            return default
    
    def _clean_square_feet(self, value: Any) -> float:
        """Clean square footage values"""
        if pd.isna(value):
            return 0.0
        
        # Handle common square footage formats
        value_str = str(value).lower().replace('sq', '').replace('ft', '').replace(',', '').strip()
        
        try:
            return float(value_str)
        except (ValueError, TypeError):
            return 0.0
    
    def read_insured_homes(self, file_path: str) -> pd.DataFrame:
        """Read and normalize insured homes data"""
        self.logger.info(f"Reading insured homes from: {file_path}")
        
        try:
            # Try to read the file
            if file_path.endswith('.csv'):
                df = pd.read_csv(file_path)
            elif file_path.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_path}")
            
            self.logger.info(f"Loaded {len(df)} records from insured homes file")
            
            # Find column mappings
            column_mapping = self._find_column(df, self.insured_homes_columns)
            self.logger.info(f"Found column mappings: {column_mapping}")
            
            # Create normalized dataframe
            normalized_df = pd.DataFrame()
            
            # Map required columns
            for field, source_col in column_mapping.items():
                if source_col in df.columns:
                    normalized_df[field] = df[source_col]
                else:
                    self.logger.warning(f"Missing required column: {field}")
                    normalized_df[field] = None
            
            # Add any additional columns from original data
            for col in df.columns:
                if col not in column_mapping.values():
                    normalized_df[f'original_{col}'] = df[col]
            
            # Normalize data
            normalized_df = self._normalize_insured_homes_data(normalized_df)
            
            return normalized_df
            
        except Exception as e:
            self.logger.error(f"Error reading insured homes file: {e}")
            raise
    
    def read_comparable_sales(self, file_paths: List[str]) -> pd.DataFrame:
        """Read and normalize comparable sales data from multiple files"""
        self.logger.info(f"Reading comparable sales from {len(file_paths)} files")
        
        all_comps = []
        
        for file_path in file_paths:
            try:
                self.logger.info(f"Reading comps from: {file_path}")
                
                # Try to read the file
                if file_path.endswith('.csv'):
                    df = pd.read_csv(file_path)
                elif file_path.endswith(('.xlsx', '.xls')):
                    df = pd.read_excel(file_path)
                else:
                    self.logger.warning(f"Unsupported file format: {file_path}")
                    continue
                
                self.logger.info(f"Loaded {len(df)} records from {file_path}")
                
                # Find column mappings
                column_mapping = self._find_column(df, self.comps_columns)
                self.logger.info(f"Found column mappings for {file_path}: {column_mapping}")
                
                # Create normalized dataframe
                normalized_df = pd.DataFrame()
                
                # Map required columns
                for field, source_col in column_mapping.items():
                    if source_col in df.columns:
                        normalized_df[field] = df[source_col]
                    else:
                        self.logger.warning(f"Missing required column: {field} in {file_path}")
                        normalized_df[field] = None
                
                # Add source file information
                normalized_df['source_file'] = file_path
                
                # Add any additional columns from original data
                for col in df.columns:
                    if col not in column_mapping.values():
                        normalized_df[f'original_{col}'] = df[col]
                
                all_comps.append(normalized_df)
                
            except Exception as e:
                self.logger.error(f"Error reading comparable sales file {file_path}: {e}")
                continue
        
        if not all_comps:
            raise ValueError("No comparable sales data could be loaded")
        
        # Combine all comps
        combined_df = pd.concat(all_comps, ignore_index=True)
        self.logger.info(f"Combined {len(combined_df)} comparable sales records")
        
        # Normalize data
        combined_df = self._normalize_comparable_sales_data(combined_df)
        
        return combined_df
    
    def _normalize_insured_homes_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize insured homes data"""
        self.logger.info("Normalizing insured homes data")
        
        # Normalize construction type
        if 'construction_type' in df.columns:
            df['construction_type'] = df['construction_type'].apply(self._normalize_construction_type)
        
        # Clean numeric fields
        numeric_fields = ['square_feet', 'insured_value', 'year_built', 'bedrooms', 'bathrooms']
        for field in numeric_fields:
            if field in df.columns:
                if field == 'square_feet':
                    df[field] = df[field].apply(self._clean_square_feet)
                else:
                    df[field] = df[field].apply(self._clean_numeric)
        
        # Normalize boolean fields
        boolean_fields = ['pool', 'garage', 'outbuildings', 'fireplace', 'central_air', 'hardwood_floors']
        for field in boolean_fields:
            if field in df.columns:
                df[field] = df[field].apply(self._normalize_boolean)
        
        # Ensure required fields have default values
        if 'square_feet' not in df.columns:
            df['square_feet'] = 0.0
        if 'insured_value' not in df.columns:
            df['insured_value'] = 0.0
        if 'construction_type' not in df.columns:
            df['construction_type'] = 'frame'
        
        return df
    
    def _normalize_comparable_sales_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize comparable sales data"""
        self.logger.info("Normalizing comparable sales data")
        
        # Normalize construction type
        if 'construction_type' in df.columns:
            df['construction_type'] = df['construction_type'].apply(self._normalize_construction_type)
        
        # Clean numeric fields
        numeric_fields = ['square_feet', 'sale_price', 'year_built', 'bedrooms', 'bathrooms']
        for field in numeric_fields:
            if field in df.columns:
                if field == 'square_feet':
                    df[field] = df[field].apply(self._clean_square_feet)
                else:
                    df[field] = df[field].apply(self._clean_numeric)
        
        # Normalize boolean fields
        boolean_fields = ['pool', 'garage', 'outbuildings', 'fireplace', 'central_air', 'hardwood_floors']
        for field in boolean_fields:
            if field in df.columns:
                df[field] = df[field].apply(self._normalize_boolean)
        
        # Clean sale date
        if 'sale_date' in df.columns:
            df['sale_date'] = pd.to_datetime(df['sale_date'], errors='coerce')
        
        # Calculate price per square foot
        if 'sale_price' in df.columns and 'square_feet' in df.columns:
            df['price_per_sqft'] = df.apply(
                lambda row: row['sale_price'] / row['square_feet'] if row['square_feet'] > 0 else 0,
                axis=1
            )
        
        # Ensure required fields have default values
        if 'square_feet' not in df.columns:
            df['square_feet'] = 0.0
        if 'sale_price' not in df.columns:
            df['sale_price'] = 0.0
        if 'construction_type' not in df.columns:
            df['construction_type'] = 'frame'
        
        return df
    
    def validate_data(self, df: pd.DataFrame, data_type: str) -> Dict[str, Any]:
        """Validate data quality and return summary statistics"""
        validation_results = {
            'total_records': len(df),
            'missing_data': {},
            'data_quality_issues': [],
            'recommendations': []
        }
        
        # Check for missing data in critical fields
        critical_fields = {
            'insured_homes': ['address', 'square_feet', 'insured_value'],
            'comparable_sales': ['address', 'square_feet', 'sale_price']
        }
        
        for field in critical_fields.get(data_type, []):
            if field in df.columns:
                missing_count = df[field].isna().sum()
                validation_results['missing_data'][field] = missing_count
                
                if missing_count > 0:
                    validation_results['data_quality_issues'].append(
                        f"Missing {missing_count} values in {field}"
                    )
        
        # Check for zero or negative values in numeric fields
        numeric_fields = ['square_feet', 'sale_price', 'insured_value']
        for field in numeric_fields:
            if field in df.columns:
                zero_count = (df[field] <= 0).sum()
                if zero_count > 0:
                    validation_results['data_quality_issues'].append(
                        f"{zero_count} records with zero or negative {field}"
                    )
        
        # Generate recommendations
        if validation_results['data_quality_issues']:
            validation_results['recommendations'].append(
                "Review and clean data before proceeding with IRV calculations"
            )
        
        if validation_results['total_records'] < 10:
            validation_results['recommendations'].append(
                "Consider adding more records for better analysis"
            )
        
        return validation_results


