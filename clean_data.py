import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from sqlalchemy import create_engine
import logging
from datetime import datetime
import traceback

# Configure logging
log_dir = 'logs'
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

log_file = os.path.join(log_dir, f"cleaning_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - [%(funcName)s:%(lineno)d] - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def load_data(file_path):
    """Load the raw data from CSV."""
    try:
        logger.info(f"Loading data from {file_path}...")
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            raise FileNotFoundError(f"Data file not found at {file_path}")
        
        df = pd.read_csv(file_path)
        logger.info(f"✓ Data loaded successfully. Shape: {df.shape}")
        return df
    except Exception as e:
        logger.error(f"✗ Failed to load data: {str(e)}", exc_info=True)
        raise

def explore_data(df):
    """Display basic information about the data."""
    try:
        logger.info("Exploring data...")
        logger.debug(f"Columns: {df.columns.tolist()}")
        logger.debug(f"Data types:\n{df.dtypes}")
        logger.debug(f"First 2 rows:\n{df.head(2)}")
        null_counts = df.isnull().sum()
        logger.debug(f"Null value counts:\n{null_counts[null_counts > 0]}")
        logger.info("✓ Data exploration complete")
    except Exception as e:
        logger.error(f"✗ Error exploring data: {str(e)}", exc_info=True)
        raise

def convert_date(df):
    """Convert Date column to datetime."""
    try:
        logger.info("[1] Converting Date to datetime...")
        if 'Date' not in df.columns:
            logger.error("Column 'Date' not found in dataframe")
            raise KeyError("'Date' column not found")
        
        df['Date'] = pd.to_datetime(df['Date'], format="%m-%d-%y", errors='coerce')
        invalid_count = df['Date'].isnull().sum()
        logger.info(f"✓ Date conversion complete. Invalid dates: {invalid_count}")
        return df
    except Exception as e:
        logger.error(f"✗ Error converting Date column: {str(e)}", exc_info=True)
        raise

def convert_postal_code(df):
    """Convert ship-postal-code from float to string."""
    try:
        logger.info("[2] Converting ship-postal-code to string...")
        if 'ship-postal-code' not in df.columns:
            logger.error("Column 'ship-postal-code' not found in dataframe")
            raise KeyError("'ship-postal-code' column not found")
        
        df['ship-postal-code'] = df['ship-postal-code'].astype('Int64').astype('str')
        logger.info("✓ Postal code conversion complete")
        return df
    except Exception as e:
        logger.error(f"✗ Error converting ship-postal-code: {str(e)}", exc_info=True)
        raise

def drop_unnecessary_columns(df):
    """Drop columns with no business value."""
    try:
        logger.info("[3] Dropping unnecessary columns...")
        if 'Unnamed: 22' in df.columns:
            df.drop(columns=['Unnamed: 22'], inplace=True)
            logger.info("✓ Dropped 'Unnamed: 22' column")
        else:
            logger.debug("'Unnamed: 22' column not found - skipping")
        return df
    except Exception as e:
        logger.error(f"✗ Error dropping columns: {str(e)}", exc_info=True)
        raise

def fill_courier_status(df):
    """Fill null values in Courier Status."""
    try:
        logger.info("[4] Filling Courier Status nulls...")
        if 'Courier Status' not in df.columns:
            logger.error("Column 'Courier Status' not found in dataframe")
            raise KeyError("'Courier Status' column not found")
        
        null_count = df['Courier Status'].isnull().sum()
        df['Courier Status'].fillna('Unknown', inplace=True)
        logger.info(f"✓ Filled {null_count} null values in Courier Status")
        return df
    except Exception as e:
        logger.error(f"✗ Error filling Courier Status: {str(e)}", exc_info=True)
        raise

def handle_amount_and_currency(df):
    """Drop rows with null Amount and fill currency."""
    try:
        logger.info("[5] Handling Amount and Currency nulls...")
        if 'Amount' not in df.columns or 'currency' not in df.columns:
            missing = [c for c in ['Amount', 'currency'] if c not in df.columns]
            logger.error(f"Missing required columns: {missing}")
            raise KeyError(f"Required columns not found: {missing}")
        
        initial_rows = len(df)
        df = df[df['Amount'].notna()]
        dropped_rows = initial_rows - len(df)
        logger.info(f"✓ Dropped {dropped_rows} rows with null Amount")
        
        null_currency = df["currency"].isnull().sum()
        df["currency"].fillna("INR", inplace=True)
        logger.info(f"✓ Filled {null_currency} null values in Currency")
        return df
    except Exception as e:
        logger.error(f"✗ Error handling Amount and Currency: {str(e)}", exc_info=True)
        raise

def drop_shipping_nulls(df):
    """Drop rows with null shipping information."""
    try:
        logger.info("[6] Dropping shipping information nulls...")
        required_cols = ['ship-city', 'ship-state', 'ship-postal-code']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            logger.error(f"Missing shipping columns: {missing_cols}")
            raise KeyError(f"Required columns not found: {missing_cols}")
        
        initial_rows = len(df)
        df.dropna(subset=required_cols, inplace=True)
        dropped_rows = initial_rows - len(df)
        logger.info(f"✓ Dropped {dropped_rows} rows with null shipping info")
        return df
    except Exception as e:
        logger.error(f"✗ Error dropping shipping nulls: {str(e)}", exc_info=True)
        raise

def fill_promotion_ids(df):
    """Fill null values in promotion-ids."""
    try:
        logger.info("[7] Filling promotion-ids nulls...")
        if 'promotion-ids' not in df.columns:
            logger.error("Column 'promotion-ids' not found in dataframe")
            raise KeyError("'promotion-ids' column not found")
        
        null_count = df['promotion-ids'].isnull().sum()
        df['promotion-ids'].fillna('No Promotion', inplace=True)
        logger.info(f"✓ Filled {null_count} null values in promotion-ids")
        return df
    except Exception as e:
        logger.error(f"✗ Error filling promotion-ids: {str(e)}", exc_info=True)
        raise

def fill_fulfilled_by(df):
    """Fill null values in fulfilled-by."""
    try:
        logger.info("[8] Filling fulfilled-by nulls...")
        if 'fulfilled-by' not in df.columns:
            logger.error("Column 'fulfilled-by' not found in dataframe")
            raise KeyError("'fulfilled-by' column not found")
        
        null_count = df['fulfilled-by'].isnull().sum()
        df['fulfilled-by'].fillna('Unknown', inplace=True)
        logger.info(f"✓ Filled {null_count} null values in fulfilled-by")
        return df
    except Exception as e:
        logger.error(f"✗ Error filling fulfilled-by: {str(e)}", exc_info=True)
        raise

def remove_duplicates(df):
    """Remove duplicate orders."""
    try:
        logger.info("[9] Removing duplicates...")
        required_cols = ["Order ID", "SKU"]
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            logger.error(f"Missing required columns for duplicate detection: {missing_cols}")
            raise KeyError(f"Required columns not found: {missing_cols}")
        
        initial_rows = len(df)
        df.drop_duplicates(subset=required_cols, inplace=True)
        dropped_rows = initial_rows - len(df)
        logger.info(f"✓ Removed {dropped_rows} duplicate rows")
        return df
    except Exception as e:
        logger.error(f"✗ Error removing duplicates: {str(e)}", exc_info=True)
        raise

def standardize_status(df):
    """Standardize Status column values."""
    try:
        logger.info("[10] Standardizing Status values...")
        if "Status" not in df.columns:
            logger.error("Column 'Status' not found in dataframe")
            raise KeyError("'Status' column not found")
        
        df["Status"] = df["Status"].str.lower()
        df["Status"] = df["Status"].replace({
            "shipped - delivered to buyer": "shipped",
            "shipped": "shipped",
            "cancelled": "cancelled",
            "returned": "returned"
        })
        unique_status = df['Status'].unique().tolist()
        logger.info(f"✓ Status standardization complete. Unique values: {unique_status}")
        return df
    except Exception as e:
        logger.error(f"✗ Error standardizing Status: {str(e)}", exc_info=True)
        raise

def drop_index_column(df):
    """Drop index column if it exists."""
    try:
        logger.info("[11] Dropping index column if exists...")
        if "index" in df.columns:
            df.drop(columns=["index"], inplace=True)
            logger.info("✓ Dropped 'index' column")
        else:
            logger.debug("✓ No 'index' column found - skipping")
        return df
    except Exception as e:
        logger.error(f"✗ Error dropping index column: {str(e)}", exc_info=True)
        raise

def plot_b2b_distribution(df, output_dir):
    """Plot B2B distribution and save."""
    try:
        logger.info("[12] Creating B2B distribution plot...")
        if 'B2B' not in df.columns:
            logger.error("Column 'B2B' not found in dataframe")
            raise KeyError("'B2B' column not found")
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            logger.debug(f"Created output directory: {output_dir}")
        
        plt.figure(figsize=(8, 6))
        df['B2B'].value_counts().plot(kind='bar')
        plt.title('Distribution of B2B')
        plt.xlabel('B2B')
        plt.ylabel('Count')
        plt.tight_layout()
        
        plot_path = os.path.join(output_dir, 'b2b_distribution.png')
        plt.savefig(plot_path)
        plt.close()
        logger.info(f"✓ Plot saved to {plot_path}")
    except Exception as e:
        logger.error(f"✗ Error creating B2B distribution plot: {str(e)}", exc_info=True)
        raise

def save_cleaned_data(df, output_path):
    """Save cleaned data to CSV."""
    try:
        logger.info("[13] Saving cleaned data...")
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
            logger.debug(f"Created output directory: {output_dir}")
        
        df.to_csv(output_path, index=False)
        logger.info(f"✓ Cleaned data saved to {output_path}")
        logger.info(f"✓ Final dataset shape: {df.shape}")
    except Exception as e:
        logger.error(f"✗ Error saving cleaned data to {output_path}: {str(e)}", exc_info=True)
        raise

def load_to_database(df, db_url="postgresql://postgres:0101@localhost:5432/amazon_sales_db"):
    """Load cleaned data into PostgreSQL database."""
    logger.info("[14] Loading data into PostgreSQL database...")
    try:
        logger.debug(f"Database URL: {db_url.split('@')[0]}@[credentials]")
        engine = create_engine(db_url)
        logger.debug("Creating database connection...")
        
        df.to_sql(
            "sales_data",
            engine,
            if_exists="replace",
            index=False
        )
        logger.info("✓ Data successfully loaded to database")
        logger.info(f"✓ Table 'sales_data' created/updated with {len(df)} rows")
    except Exception as e:
        logger.error(f"✗ Error loading data to database: {str(e)}", exc_info=True)
        logger.error("Troubleshooting tips:")
        logger.error("  - Verify PostgreSQL is running and accessible")
        logger.error("  - Check database credentials in the connection string")
        logger.error("  - Ensure the database 'amazon_sales_db' exists")
        logger.error("  - Check network connectivity to the database server")
        raise

def main():
    """Main function to orchestrate the cleaning process."""
    try:
        # File paths
        raw_data_path = os.path.join('data', 'Amazon Sale Report.csv')
        output_data_path = os.path.join('data', 'clean_orders.csv')
        output_dir = 'data'
        
        logger.info("=" * 60)
        logger.info("AMAZON SALES DATA CLEANING PIPELINE STARTED")
        logger.info(f"Log file: {log_file}")
        logger.info("=" * 60)
        
        # Check if input file exists
        if not os.path.exists(raw_data_path):
            logger.error(f"Input file not found: {raw_data_path}")
            raise FileNotFoundError(f"{raw_data_path} not found!")
        
        # Load and explore
        df = load_data(raw_data_path)
        explore_data(df)
        
        # Apply cleaning steps
        df = convert_date(df)
        df = convert_postal_code(df)
        df = drop_unnecessary_columns(df)
        df = fill_courier_status(df)
        df = handle_amount_and_currency(df)
        df = drop_shipping_nulls(df)
        df = fill_promotion_ids(df)
        df = fill_fulfilled_by(df)
        df = remove_duplicates(df)
        df = standardize_status(df)
        df = drop_index_column(df)
        
        # Create visualization
        plot_b2b_distribution(df, output_dir)
        
        # Save cleaned data
        save_cleaned_data(df, output_data_path)
        
        # Load to database
        load_to_database(df)
        
        logger.info("\n" + "=" * 60)
        logger.info("✓ CLEANING AND DATABASE LOAD COMPLETE!")
        logger.info("=" * 60)
    except Exception as e:
        logger.critical(f"✗ PIPELINE FAILED: {str(e)}", exc_info=True)
        logger.critical(f"Check log file for details: {log_file}")
        raise

if __name__ == "__main__":
    main()
