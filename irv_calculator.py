"""
IRV Calculator - Main calculation logic
"""
import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Tuple, Any, Optional
from geocoding_service import GeocodingService
from data_processor import DataProcessor
import os
from datetime import datetime

class IRVCalculator:
    """
    Main IRV calculation engine
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize services
        self.geocoding_service = GeocodingService(config)
        self.data_processor = DataProcessor(config)
        
        # Data storage
        self.insured_homes = None
        self.comparable_sales = None
        self.results = None
    
    def calculate_irv(self, insured_homes_file: str, comp_files: List[str], 
                     progress_callback: Optional[callable] = None) -> pd.DataFrame:
        """
        Main method to calculate IRV for all insured homes
        
        Args:
            insured_homes_file: Path to insured homes file
            comp_files: List of paths to comparable sales files
            progress_callback: Optional callback for progress updates
            
        Returns:
            DataFrame with IRV calculations
        """
        try:
            self.logger.info("Starting IRV calculation process")
            
            # Step 1: Load and process data
            if progress_callback:
                progress_callback(10, "Loading insured homes data...")
            
            self.insured_homes = self.data_processor.read_insured_homes(insured_homes_file)
            self.logger.info(f"Loaded {len(self.insured_homes)} insured homes")
            
            if progress_callback:
                progress_callback(20, "Loading comparable sales data...")
            
            self.comparable_sales = self.data_processor.read_comparable_sales(comp_files)
            self.logger.info(f"Loaded {len(self.comparable_sales)} comparable sales")
            
            # Step 2: Geocode addresses
            if progress_callback:
                progress_callback(30, "Geocoding insured homes...")
            
            self.insured_homes = self.geocoding_service.geocode_dataframe(
                self.insured_homes, 'address'
            )
            
            if progress_callback:
                progress_callback(50, "Geocoding comparable sales...")
            
            self.comparable_sales = self.geocoding_service.geocode_dataframe(
                self.comparable_sales, 'address'
            )
            
            # Step 3: Calculate IRV for each insured home
            if progress_callback:
                progress_callback(60, "Calculating IRV values...")
            
            results = []
            total_homes = len(self.insured_homes)
            
            for idx, home in self.insured_homes.iterrows():
                if progress_callback:
                    progress = 60 + (idx / total_homes) * 30
                    progress_callback(progress, f"Processing home {idx + 1}/{total_homes}")
                
                result = self._calculate_home_irv(home)
                results.append(result)
            
            # Step 4: Create results DataFrame
            self.results = pd.DataFrame(results)
            
            if progress_callback:
                progress_callback(100, "IRV calculation complete")
            
            self.logger.info(f"IRV calculation completed for {len(self.results)} homes")
            return self.results
            
        except Exception as e:
            self.logger.error(f"Error in IRV calculation: {e}")
            raise
    
    def _calculate_home_irv(self, home: pd.Series) -> Dict[str, Any]:
        """
        Calculate IRV for a single home
        
        Args:
            home: Series containing home data
            
        Returns:
            Dictionary with IRV calculation results
        """
        try:
            # Initialize result with original home data
            result = home.to_dict()
            
            # Check if home has valid coordinates
            if pd.isna(home.get('latitude')) or pd.isna(home.get('longitude')):
                result.update({
                    'irv_value': 0,
                    'irv_per_sqft': 0,
                    'comps_used': 0,
                    'comps_available': 0,
                    'calculation_status': 'Failed - No coordinates',
                    'percentage_difference': 0,
                    'adjustment_factors_applied': {}
                })
                return result
            
            # Find comparable sales within radius
            comps = self._find_comparable_sales(home)
            result['comps_available'] = len(comps)
            
            if len(comps) < self.config.get('min_comps_required', 1):
                result.update({
                    'irv_value': 0,
                    'irv_per_sqft': 0,
                    'comps_used': 0,
                    'calculation_status': f'Failed - Insufficient comps ({len(comps)} < {self.config.get("min_comps_required", 1)})',
                    'percentage_difference': 0,
                    'adjustment_factors_applied': {}
                })
                return result
            
            # Apply adjustments and calculate IRV
            adjusted_comps = self._apply_adjustments(home, comps)
            
            # Limit number of comps used
            max_comps = self.config.get('max_comps_used', 10)
            if len(adjusted_comps) > max_comps:
                # Sort by distance and take closest
                adjusted_comps = adjusted_comps.sort_values('distance').head(max_comps)
            
            result['comps_used'] = len(adjusted_comps)
            
            # Calculate weighted average IRV
            irv_per_sqft = self._calculate_weighted_irv(adjusted_comps)
            irv_value = irv_per_sqft * home.get('square_feet', 0)
            
            result.update({
                'irv_value': irv_value,
                'irv_per_sqft': irv_per_sqft,
                'calculation_status': 'Success',
                'percentage_difference': self._calculate_percentage_difference(
                    home.get('insured_value', 0), irv_value
                ),
                'adjustment_factors_applied': self._get_applied_adjustments(home)
            })
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error calculating IRV for home: {e}")
            return {
                **home.to_dict(),
                'irv_value': 0,
                'irv_per_sqft': 0,
                'comps_used': 0,
                'comps_available': 0,
                'calculation_status': f'Error - {str(e)}',
                'percentage_difference': 0,
                'adjustment_factors_applied': {}
            }
    
    def _find_comparable_sales(self, home: pd.Series) -> pd.DataFrame:
        """
        Find comparable sales within the specified radius
        
        Args:
            home: Series containing home data
            
        Returns:
            DataFrame of comparable sales within radius
        """
        try:
            home_lat = home.get('latitude')
            home_lon = home.get('longitude')
            
            if pd.isna(home_lat) or pd.isna(home_lon):
                return pd.DataFrame()
            
            # Calculate distances to all comps
            distances = []
            for idx, comp in self.comparable_sales.iterrows():
                if pd.isna(comp.get('latitude')) or pd.isna(comp.get('longitude')):
                    continue
                
                distance = self.geocoding_service.calculate_distance(
                    home_lat, home_lon, comp.get('latitude'), comp.get('longitude')
                )
                distances.append((idx, distance))
            
            # Filter by radius
            radius = self.config.get('search_radius_miles', 1.0)
            valid_comps = [
                (idx, dist) for idx, dist in distances 
                if dist <= radius
            ]
            
            if not valid_comps:
                return pd.DataFrame()
            
            # Create DataFrame with distances
            comp_indices = [idx for idx, _ in valid_comps]
            comps_with_distance = self.comparable_sales.loc[comp_indices].copy()
            comps_with_distance['distance'] = [dist for _, dist in valid_comps]
            
            return comps_with_distance
            
        except Exception as e:
            self.logger.error(f"Error finding comparable sales: {e}")
            return pd.DataFrame()
    
    def _apply_adjustments(self, home: pd.Series, comps: pd.DataFrame) -> pd.DataFrame:
        """
        Apply adjustment factors to comparable sales
        
        Args:
            home: Series containing home data
            comps: DataFrame of comparable sales
            
        Returns:
            DataFrame with adjusted prices
        """
        try:
            adjusted_comps = comps.copy()
            
            # Get adjustment factors
            adjustments = self.config.get('adjustments', {})
            
            # Apply construction type adjustments
            home_construction = home.get('construction_type', 'frame')
            construction_adjustments = adjustments.get('construction_type', {})
            
            for idx, comp in adjusted_comps.iterrows():
                comp_construction = comp.get('construction_type', 'frame')
                
                # Calculate construction type adjustment
                home_adj = construction_adjustments.get(home_construction, 0.0)
                comp_adj = construction_adjustments.get(comp_construction, 0.0)
                construction_factor = (1 + home_adj) / (1 + comp_adj)
                
                # Apply feature adjustments
                feature_adjustments = 0
                for feature, adjustment_value in adjustments.items():
                    if feature == 'construction_type':
                        continue
                    
                    home_has_feature = home.get(feature, False)
                    comp_has_feature = comp.get(feature, False)
                    
                    if home_has_feature and not comp_has_feature:
                        feature_adjustments += adjustment_value
                    elif not home_has_feature and comp_has_feature:
                        feature_adjustments -= adjustment_value
                
                # Calculate adjusted price
                original_price = comp.get('sale_price', 0)
                adjusted_price = (original_price * construction_factor) + feature_adjustments
                
                # Calculate adjusted price per square foot
                sqft = comp.get('square_feet', 1)
                adjusted_comps.at[idx, 'adjusted_price'] = adjusted_price
                adjusted_comps.at[idx, 'adjusted_price_per_sqft'] = adjusted_price / sqft if sqft > 0 else 0
                adjusted_comps.at[idx, 'construction_factor'] = construction_factor
                adjusted_comps.at[idx, 'feature_adjustments'] = feature_adjustments
            
            return adjusted_comps
            
        except Exception as e:
            self.logger.error(f"Error applying adjustments: {e}")
            return comps
    
    def _calculate_weighted_irv(self, adjusted_comps: pd.DataFrame) -> float:
        """
        Calculate weighted average IRV per square foot
        
        Args:
            adjusted_comps: DataFrame of adjusted comparable sales
            
        Returns:
            Weighted average IRV per square foot
        """
        try:
            if len(adjusted_comps) == 0:
                return 0.0
            
            # Use inverse distance weighting
            weights = 1.0 / (adjusted_comps['distance'] + 0.1)  # Add small value to avoid division by zero
            weights = weights / weights.sum()  # Normalize weights
            
            # Calculate weighted average
            weighted_irv = (adjusted_comps['adjusted_price_per_sqft'] * weights).sum()
            
            return weighted_irv
            
        except Exception as e:
            self.logger.error(f"Error calculating weighted IRV: {e}")
            return 0.0
    
    def _calculate_percentage_difference(self, current_value: float, irv_value: float) -> float:
        """
        Calculate percentage difference between current and IRV values
        
        Args:
            current_value: Current insured value
            irv_value: Calculated IRV value
            
        Returns:
            Percentage difference
        """
        try:
            if current_value == 0:
                return 0.0
            
            return ((irv_value - current_value) / current_value) * 100
            
        except Exception as e:
            self.logger.error(f"Error calculating percentage difference: {e}")
            return 0.0
    
    def _get_applied_adjustments(self, home: pd.Series) -> Dict[str, Any]:
        """
        Get the adjustment factors that would be applied to this home
        
        Args:
            home: Series containing home data
            
        Returns:
            Dictionary of applied adjustments
        """
        try:
            adjustments = self.config.get('adjustments', {})
            applied = {}
            
            # Construction type adjustment
            construction_type = home.get('construction_type', 'frame')
            construction_adjustments = adjustments.get('construction_type', {})
            applied['construction_type'] = {
                'type': construction_type,
                'adjustment': construction_adjustments.get(construction_type, 0.0)
            }
            
            # Feature adjustments
            for feature, adjustment_value in adjustments.items():
                if feature == 'construction_type':
                    continue
                
                has_feature = home.get(feature, False)
                if has_feature:
                    applied[feature] = adjustment_value
            
            return applied
            
        except Exception as e:
            self.logger.error(f"Error getting applied adjustments: {e}")
            return {}
    
    def export_results(self, output_file: str) -> str:
        """
        Export results to Excel file with summary sheet
        
        Args:
            output_file: Path for output file
            
        Returns:
            Path to created file
        """
        try:
            if self.results is None:
                raise ValueError("No results to export. Run calculation first.")
            
            # Create output directory if it doesn't exist
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            
            with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                # Main results sheet
                self.results.to_excel(writer, sheet_name='IRV_Results', index=False)
                
                # Summary sheet
                self._create_summary_sheet(writer)
                
                # Configuration sheet
                self._create_configuration_sheet(writer)
                
                # Data quality sheet
                self._create_data_quality_sheet(writer)
            
            self.logger.info(f"Results exported to: {output_file}")
            return output_file
            
        except Exception as e:
            self.logger.error(f"Error exporting results: {e}")
            raise
    
    def _create_summary_sheet(self, writer):
        """Create summary statistics sheet"""
        try:
            summary_data = []
            
            # Basic statistics
            summary_data.append(['Total Homes Processed', len(self.results)])
            summary_data.append(['Successful Calculations', len(self.results[self.results['calculation_status'] == 'Success'])])
            summary_data.append(['Failed Calculations', len(self.results[self.results['calculation_status'] != 'Success'])])
            
            # IRV statistics
            successful_results = self.results[self.results['calculation_status'] == 'Success']
            if len(successful_results) > 0:
                summary_data.append(['Average IRV Value', f"${successful_results['irv_value'].mean():,.2f}"])
                summary_data.append(['Median IRV Value', f"${successful_results['irv_value'].median():,.2f}"])
                summary_data.append(['Average IRV per Sq Ft', f"${successful_results['irv_per_sqft'].mean():,.2f}"])
                summary_data.append(['Average Comps Used', f"{successful_results['comps_used'].mean():.1f}"])
                summary_data.append(['Average Percentage Difference', f"{successful_results['percentage_difference'].mean():.1f}%"])
            
            # Create DataFrame and write to Excel
            summary_df = pd.DataFrame(summary_data, columns=['Metric', 'Value'])
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
        except Exception as e:
            self.logger.error(f"Error creating summary sheet: {e}")
    
    def _create_configuration_sheet(self, writer):
        """Create configuration parameters sheet"""
        try:
            config_data = []
            
            # Add configuration parameters
            for key, value in self.config.items():
                if isinstance(value, dict):
                    for sub_key, sub_value in value.items():
                        config_data.append([f"{key}.{sub_key}", str(sub_value)])
                else:
                    config_data.append([key, str(value)])
            
            # Add calculation parameters
            config_data.append(['Search Radius (miles)', self.config.get('search_radius_miles', 1.0)])
            config_data.append(['Min Comps Required', self.config.get('min_comps_required', 1)])
            config_data.append(['Max Comps Used', self.config.get('max_comps_used', 10)])
            
            # Create DataFrame and write to Excel
            config_df = pd.DataFrame(config_data, columns=['Parameter', 'Value'])
            config_df.to_excel(writer, sheet_name='Configuration', index=False)
            
        except Exception as e:
            self.logger.error(f"Error creating configuration sheet: {e}")
    
    def _create_data_quality_sheet(self, writer):
        """Create data quality analysis sheet"""
        try:
            quality_data = []
            
            # Geocoding success rates
            if 'geocoding_method' in self.results.columns:
                geocoding_success = self.results['geocoding_method'].notna().sum()
                quality_data.append(['Geocoding Success Rate', f"{geocoding_success}/{len(self.results)} ({geocoding_success/len(self.results)*100:.1f}%)"])
            
            # Comps availability
            avg_comps = self.results['comps_available'].mean()
            quality_data.append(['Average Comps Available', f"{avg_comps:.1f}"])
            
            # Calculation success rate
            success_rate = (self.results['calculation_status'] == 'Success').mean() * 100
            quality_data.append(['Calculation Success Rate', f"{success_rate:.1f}%"])
            
            # Create DataFrame and write to Excel
            quality_df = pd.DataFrame(quality_data, columns=['Metric', 'Value'])
            quality_df.to_excel(writer, sheet_name='Data_Quality', index=False)
            
        except Exception as e:
            self.logger.error(f"Error creating data quality sheet: {e}")



