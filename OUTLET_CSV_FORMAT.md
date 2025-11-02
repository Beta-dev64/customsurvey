# Outlet CSV Import Format Guide

This document outlines the preferred CSV format for importing outlets into the SurveyTray system.

## Overview

The system now supports automatic URN generation for outlets that don't have valid URNs or are marked as "new outlets". This makes it easier to import large datasets without manually generating URNs.

## CSV Column Structure

### Required Columns
- **outlet_name**: Name of the retail outlet (e.g., "JATTU CEMENT")
- **region**: Region code (e.g., "SW", "LO", "NC", "NE", "NW")

### Optional Columns
- **urn**: Outlet URN (will be auto-generated if missing or invalid)
- **customer_name**: Name of the outlet owner/contact person
- **address**: Full address of the outlet
- **phone**: Contact phone number
- **outlet_type**: Type of outlet (e.g., "Shop", "Container", "Pallet")
- **local_govt**: Local Government Area
- **state**: State name

## Column Header Examples

The system accepts flexible column headers. Here are the accepted variations:

| Standard Field | Accepted Headers |
|---------------|------------------|
| outlet_name | "outlet_name", "Outlet Name", "Shop Name", "Point Name", "Name" |
| customer_name | "customer_name", "Customer", "Owner Name", "Owner" |
| address | "address", "Address", "Location", "Full Address" |
| phone | "phone", "Phone", "Phone Number", "Contact", "Mobile" |
| region | "region", "Region", "Zone" |
| state | "state", "State" |
| local_govt | "local_govt", "LGA", "Local Govt", "Local Government", "Local Government Area" |
| outlet_type | "outlet_type", "Type", "Shop Type" |
| urn | "urn", "URN", "Urn", "URN Code", "Outlet URN" |

## Recommended CSV Format

### Option 1: Complete Format (Recommended)
```csv
region,state,local_govt,urn,customer_name,outlet_name,phone,address,outlet_type
LO,OGUN,SAGAMU,DCP/19/LO/009734,ALHAJA JATTU GANIYAT,JATTU CEMENT,08012345678,ALONG KANISURU SRT. IDIROKO,Shop
SW,LAGOS,IKEJA,New outlet,MR. JOHN DOE,DOE CEMENT STORE,08023456789,123 MAIN STREET,Container
LO,OGUN,ABEOKUTA,,MRS. JANE SMITH,SMITH BLOCK INDUSTRY,08034567890,456 COMMERCE ROAD,Pallet
```

### Option 2: Minimal Format
```csv
outlet_name,region,customer_name,state,urn
SAMPLE OUTLET,SW,JOHN DOE,LAGOS,New outlet
ANOTHER OUTLET,LO,JANE SMITH,OGUN,
EXISTING OUTLET,SW,BOB JOHNSON,EDO,DCP/19/SW/001234
```

## URN Auto-Generation

The system will automatically generate URNs in the following cases:

### When URN Generation is Triggered
- Empty URN field
- URN contains keywords: "new", "new outlet", "pending", "to be assigned", "tba", "tbd", "n/a", "none", "null", "nil"
- Invalid URN format (not matching DCP/YY/REGION/XXXXXX pattern)

### URN Format
Generated URNs follow this format: **DCP/YY/REGION/XXXXXX**

Where:
- **DCP**: Fixed prefix
- **YY**: Current year (last 2 digits, e.g., "25" for 2025)
- **REGION**: Region code (e.g., "SW", "LO")
- **XXXXXX**: 6-digit unique number

### Examples of Generated URNs
- `DCP/25/SW/123456` - Southwest region, 2025
- `DCP/25/LO/654321` - Lagos region, 2025
- `DCP/25/NC/789012` - North Central region, 2025

## Data Processing Behavior

### New Outlets
- If an outlet doesn't exist in the system, it will be created
- URNs are auto-generated if missing or invalid

### Existing Outlets
- If an outlet with the same URN exists, it will be updated
- All fields except URN will be overwritten with new data

### Error Handling
- Missing required fields (outlet_name, region) will cause row to be skipped
- Errors are logged and saved to `uploads/import_errors.txt`
- Generated URNs are saved to `uploads/generated_urns.txt`

## File Format Support

The system accepts:
- CSV files (.csv)
- Excel files (.xlsx, .xls)

## Import Process Summary

1. **File Upload**: Upload CSV/Excel file through admin interface
2. **Validation**: Check for required columns and data
3. **URN Generation**: Auto-generate URNs where needed
4. **Database Update**: Insert new outlets or update existing ones
5. **Reporting**: Generate summary of imports, updates, and errors

## Best Practices

### Data Preparation
1. **Clean Data**: Remove extra spaces, ensure consistent formatting
2. **Region Codes**: Use standard 2-3 letter codes (SW, LO, NC, etc.)
3. **Phone Numbers**: Include country/area codes where applicable
4. **Addresses**: Provide complete addresses for better geolocation

### Column Ordering
While column order doesn't matter, this order is recommended for consistency:
```
outlet_name,region,state,local_govt,customer_name,address,phone,outlet_type,urn
```

### Large Files
- For files with >1000 rows, consider splitting into smaller batches
- Monitor the import process through the admin interface
- Check generated reports for any issues

## Examples from Your Data

Based on your `ouletspey.csv`, here are examples of how the system will process different cases:

### Case 1: Valid Existing URN
```csv
region,state,local_govt,urn,customer_name,outlet_name,phone,address,outlet_type
LO,OGUN,OWODE IDIROKO/4,DCP/19/LO/009734,ALHAJA JATTU GANIYAT,JATTU CEMENT,702521281,ALONG KANISURU SRT. IDIROKO,PALLET
```
**Result**: No URN generation needed, outlet imported/updated as-is

### Case 2: New Outlet Requiring URN
```csv
region,state,local_govt,urn,customer_name,outlet_name,phone,address,outlet_type
LO,OGUN,SAGAMU,New outlet,OLAOLUWA JIMOH,OLA GOD BLOCK INDUSTRY,806441304,ALA-OMU JUNCTION ARAROMI IDOWA,Shop
```
**Result**: New URN generated (e.g., `DCP/25/LO/234567`)

### Case 3: Empty URN
```csv
region,state,local_govt,urn,customer_name,outlet_name,phone,address,outlet_type
SW,LAGOS,IKEJA,,MR. JOHN DOE,JOHNS CEMENT STORE,08012345678,123 MAIN STREET,Container
```
**Result**: New URN generated (e.g., `DCP/25/SW/345678`)

## Support

For technical support or questions about the import process:
1. Check the generated error/success files in the `uploads/` directory
2. Review the application logs in the `logs/` directory
3. Contact the system administrator with specific error messages

The system is designed to be flexible and forgiving with data formats while maintaining data integrity through proper URN management.