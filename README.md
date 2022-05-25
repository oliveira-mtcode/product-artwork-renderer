# Automated Insurance Replacement Value (IRV) Calculator

A comprehensive Python application that calculates Insurance Replacement Values for homes using comparable sales data with advanced geocoding and adjustment capabilities.

## 🏠 Overview

The IRV Calculator is a sophisticated tool designed for insurance professionals, real estate appraisers, and property analysts. It automates the complex process of determining accurate replacement values for insured properties by analyzing recent comparable sales within specified geographic areas.

### Key Features

- **Intelligent Geocoding**: Advanced address geocoding with multiple fallback mechanisms
- **Flexible Data Input**: Supports Excel and CSV files with automatic column mapping
- **Smart Adjustments**: Configurable adjustment factors for construction type, amenities, and features
- **Distance-Based Analysis**: Finds comparable sales within user-defined radius (0.5-2.0 miles)
- **Comprehensive Reporting**: Detailed Excel output with multiple analysis sheets
- **User-Friendly GUI**: Intuitive Tkinter interface for easy operation
- **Robust Error Handling**: Graceful handling of data issues and geocoding failures

## 🚀 Quick Start

### Prerequisites

- Python 3.7 or higher
- Internet connection for geocoding services

### Installation

1. **Clone or download the repository**
   ```bash
   git clone <repository-url>
   cd automated-IRV-calculator-Geocoded-Comps
   ```

2. **Install required dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python main.py
   ```

## 📊 Data Requirements

### Insured Homes File
Your insured homes file should contain the following columns (flexible naming):

| Required Column | Alternative Names | Description |
|----------------|------------------|-------------|
| Address | property_address, location, street_address | Full property address |
| Square Feet | sq_ft, square_feet, sqft, size, area | Property square footage |
| Insured Value | coverage, policy_value, replacement_value | Current insured value |
| Construction Type | construction, build_type, material | Building material type |

| Optional Column | Alternative Names | Description |
|----------------|------------------|-------------|
| Year Built | built_year, construction_year | Year property was built |
| Bedrooms | beds, bed_count | Number of bedrooms |
| Bathrooms | baths, bath_count | Number of bathrooms |
| Pool | has_pool, swimming_pool | Pool presence (Yes/No) |
| Garage | has_garage, garage_spaces | Garage presence (Yes/No) |
| Outbuildings | shed, barn, workshop | Additional structures |
| Fireplace | has_fireplace | Fireplace presence |
| Central Air | ac, air_conditioning | HVAC system |
| Hardwood Floors | hardwood, wood_floors | Flooring type |

### Comparable Sales Files
Your comparable sales files should contain:

| Required Column | Alternative Names | Description |
|----------------|------------------|-------------|
| Address | property_address, location, street_address | Full property address |
| Square Feet | sq_ft, square_feet, sqft, size, area | Property square footage |
| Sale Price | price, sold_price, purchase_price | Recent sale price |
| Sale Date | date_sold, closing_date, transaction_date | Date of sale |

| Optional Column | Alternative Names | Description |
|----------------|------------------|-------------|
| Construction Type | construction, build_type, material | Building material type |
| Year Built | built_year, construction_year | Year property was built |
| Bedrooms | beds, bed_count | Number of bedrooms |
| Bathrooms | baths, bath_count | Number of bathrooms |
| Pool | has_pool, swimming_pool | Pool presence (Yes/No) |
| Garage | has_garage, garage_spaces | Garage presence (Yes/No) |
| Outbuildings | shed, barn, workshop | Additional structures |
| Fireplace | has_fireplace | Fireplace presence |
| Central Air | ac, air_conditioning | HVAC system |
| Hardwood Floors | hardwood, wood_floors | Flooring type |

## 🔧 Configuration

### Search Parameters
- **Search Radius**: 0.5 to 2.0 miles (default: 1.0 mile)
- **Minimum Comps Required**: 1-10 (default: 1)
- **Maximum Comps Used**: 1-50 (default: 10)

### Adjustment Factors

#### Construction Type Adjustments
| Construction Type | Default Adjustment | Description |
|------------------|-------------------|-------------|
| Frame | 0% (base) | Standard wood frame construction |
| Brick | +15% | Brick construction premium |
| Stucco | +10% | Stucco construction premium |
| Concrete | +20% | Concrete construction premium |
| Steel | +25% | Steel construction premium |

#### Feature Adjustments
| Feature | Default Value | Description |
|---------|---------------|-------------|
| Pool | $50,000 | Swimming pool value |
| Outbuildings | $25,000 | Additional structures |
| Garage | $15,000 | Garage value |
| Fireplace | $5,000 | Fireplace value |
| Central Air | $8,000 | HVAC system value |
| Hardwood Floors | $10,000 | Premium flooring value |

## 📈 Workflow

```mermaid
graph TD
    A[Start Application] --> B[Select Insured Homes File]
    B --> C[Select Comparable Sales Files]
    C --> D[Configure Parameters]
    D --> E[Start IRV Calculation]
    E --> F[Load and Validate Data]
    F --> G[Geocode Addresses]
    G --> H[Find Comparable Sales]
    H --> I[Apply Adjustments]
    I --> J[Calculate IRV Values]
    J --> K[Export Results]
    K --> L[Complete]
```

### Detailed Process

1. **Data Loading**: Application reads and validates input files
2. **Geocoding**: Addresses are geocoded using multiple services with fallback
3. **Comps Filtering**: Finds comparable sales within specified radius
4. **Adjustment Application**: Applies construction type and feature adjustments
5. **IRV Calculation**: Computes weighted average replacement values
6. **Results Export**: Generates comprehensive Excel report

## 📋 Output Files

The application generates a detailed Excel file with multiple sheets:

### IRV_Results Sheet
Contains the main calculation results:
- Original property data
- Calculated IRV value and per-square-foot rate
- Number of comparable sales used
- Percentage difference from current insured value
- Calculation status and any errors

### Summary Sheet
Provides overview statistics:
- Total homes processed
- Success/failure rates
- Average IRV values
- Key performance metrics

### Configuration Sheet
Documents all parameters used:
- Search radius and comp requirements
- Adjustment factors applied
- Processing settings

### Data_Quality Sheet
Analyzes data quality:
- Geocoding success rates
- Comparable sales availability
- Calculation success rates

## 🛠️ Advanced Usage

### Custom Adjustment Factors

You can modify adjustment factors through the GUI or by editing the `config.py` file:

```python
# Example: Increase pool value to $75,000
DEFAULT_CONFIG['adjustments']['pool'] = 75000

# Example: Add premium for luxury features
DEFAULT_CONFIG['adjustments']['luxury_kitchen'] = 25000
```

### Batch Processing

For large datasets, consider processing in batches:

1. Split your insured homes into smaller files
2. Process each batch separately
3. Combine results using Excel or pandas

### Geocoding Optimization

The application uses multiple geocoding strategies:

1. **Primary**: Nominatim (free, no API key required)
2. **Fallback**: ZIP code geocoding for failed addresses
3. **Future**: Google Geocoding API (requires API key)

## 🔍 Troubleshooting

### Common Issues

#### Geocoding Failures
- **Symptom**: Many addresses fail to geocode
- **Solution**: Ensure addresses are complete and properly formatted
- **Fallback**: Application automatically tries ZIP code geocoding

#### Insufficient Comparable Sales
- **Symptom**: "Failed - Insufficient comps" in results
- **Solution**: Increase search radius or add more comparable sales data
- **Minimum**: At least 1 comparable sale within radius required

#### Data Quality Issues
- **Symptom**: Warnings about missing or invalid data
- **Solution**: Review and clean input data before processing
- **Check**: Ensure numeric fields contain valid numbers

### Performance Optimization

#### Large Datasets
- Process in batches of 100-200 homes
- Use SSD storage for faster file I/O
- Ensure stable internet connection for geocoding

#### Geocoding Rate Limits
- Application includes built-in rate limiting
- Be patient with large datasets
- Consider upgrading to paid geocoding services for production use

## 📊 Sample Data Format

### Insured Homes Example (CSV)
```csv
address,sq_ft,construction_type,insured_value,pool,garage
"123 Main St, Anytown, ST 12345",2500,brick,450000,Yes,Yes
"456 Oak Ave, Anytown, ST 12345",1800,frame,320000,No,Yes
```

### Comparable Sales Example (CSV)
```csv
address,sq_ft,sale_price,sale_date,construction_type,pool,garage
"789 Pine St, Anytown, ST 12345",2400,425000,2023-06-15,brick,Yes,Yes
"321 Elm St, Anytown, ST 12345",1900,340000,2023-05-20,frame,No,Yes
```

## 🤝 Contributing

We welcome contributions to improve the IRV Calculator:

1. **Bug Reports**: Use the issue tracker for bug reports
2. **Feature Requests**: Suggest new features via issues
3. **Code Contributions**: Submit pull requests for improvements
4. **Documentation**: Help improve documentation and examples

### Development Setup

```bash
# Clone repository
git clone <repository-url>
cd automated-IRV-calculator-Geocoded-Comps

# Install development dependencies
pip install -r requirements.txt

# Run tests (when available)
python -m pytest tests/

# Run application
python main.py
```

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:

1. **Documentation**: Check this README and inline code comments
2. **Issues**: Use the GitHub issue tracker
3. **Logs**: Check the `logs/` directory for detailed error information

## 🔄 Version History

### Version 1.0.0
- Initial release with core IRV calculation functionality
- Tkinter GUI interface
- Excel/CSV data import
- Geocoding with fallback mechanisms
- Configurable adjustment factors
- Comprehensive Excel output

## 🎯 Future Enhancements

- **Google Maps Integration**: Enhanced geocoding with Google Maps API
- **Machine Learning**: AI-powered comparable sales selection
- **Web Interface**: Browser-based application
- **API Integration**: REST API for programmatic access
- **Advanced Analytics**: Statistical analysis and reporting
- **Multi-Property Types**: Support for commercial and rental properties

---

**Note**: This application is designed for professional use in insurance and real estate analysis. Always verify results with manual review and consider local market conditions when making insurance decisions.


