"""
Simple test script to verify IRV Calculator functionality
"""
import os
import sys
import pandas as pd
from config import DEFAULT_CONFIG
from data_processor import DataProcessor
from geocoding_service import GeocodingService
from irv_calculator import IRVCalculator

def test_data_processing():
    """Test data processing functionality"""
    print("Testing data processing...")
    
    try:
        processor = DataProcessor(DEFAULT_CONFIG)
        
        # Test reading insured homes
        insured_homes = processor.read_insured_homes('sample_data/insured_homes_sample.csv')
        print(f"[OK] Loaded {len(insured_homes)} insured homes")
        
        # Test reading comparable sales
        comps = processor.read_comparable_sales(['sample_data/comparable_sales_sample.csv'])
        print(f"[OK] Loaded {len(comps)} comparable sales")
        
        # Test data validation
        insured_validation = processor.validate_data(insured_homes, 'insured_homes')
        print(f"[OK] Insured homes validation: {insured_validation['total_records']} records")
        
        comps_validation = processor.validate_data(comps, 'comparable_sales')
        print(f"[OK] Comparable sales validation: {comps_validation['total_records']} records")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Data processing test failed: {e}")
        return False

def test_geocoding():
    """Test geocoding functionality"""
    print("\nTesting geocoding...")
    
    try:
        geocoding_service = GeocodingService(DEFAULT_CONFIG)
        
        # Test geocoding a sample address
        test_address = "123 Main Street, Anytown, ST 12345"
        lat, lon, metadata = geocoding_service.geocode_address(test_address)
        
        if lat and lon:
            print(f"[OK] Geocoding successful: {test_address} -> ({lat}, {lon})")
            return True
        else:
            print(f"[ERROR] Geocoding failed for: {test_address}")
            return False
            
    except Exception as e:
        print(f"[ERROR] Geocoding test failed: {e}")
        return False

def test_irv_calculation():
    """Test IRV calculation functionality"""
    print("\nTesting IRV calculation...")
    
    try:
        calculator = IRVCalculator(DEFAULT_CONFIG)
        
        # Test with sample data
        results = calculator.calculate_irv(
            'sample_data/insured_homes_sample.csv',
            ['sample_data/comparable_sales_sample.csv']
        )
        
        print(f"[OK] IRV calculation completed: {len(results)} results")
        
        # Check if we have successful calculations
        successful = results[results['calculation_status'] == 'Success']
        print(f"[OK] Successful calculations: {len(successful)}")
        
        if len(successful) > 0:
            print(f"[OK] Average IRV value: ${successful['irv_value'].mean():,.2f}")
            print(f"[OK] Average IRV per sq ft: ${successful['irv_per_sqft'].mean():,.2f}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] IRV calculation test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("IRV Calculator - Test Suite")
    print("=" * 40)
    
    tests = [
        test_data_processing,
        test_geocoding,
        test_irv_calculation
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 40)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("[SUCCESS] All tests passed! Application is ready to use.")
    else:
        print("[FAILURE] Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

