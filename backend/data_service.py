import pandas as pd
import numpy as np
import requests
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class DataService:
    """Service for fetching and processing solar data."""
    
    def __init__(self):
        self.plasma_url = "https://services.swpc.noaa.gov/products/solar-wind/plasma-5-minute.json"
        self.mag_url = "https://services.swpc.noaa.gov/products/solar-wind/mag-5-minute.json"
        self.xray_url = "https://services.swpc.noaa.gov/json/goes/primary/xrays-1-day.json"
    
    def fetch_json_to_df(self, url):
        try:
            r = requests.get(url)
            if r.status_code != 200:
                logger.error(f"Error fetching data from {url}: Status code {r.status_code}")
                return pd.DataFrame()
            data = r.json()
            if isinstance(data, list) and len(data) > 0 and isinstance(data[0], list):
                return pd.DataFrame(data[1:], columns=data[0])
            return pd.DataFrame(data)
        except Exception as e:
            logger.error(f"Error fetching data from {url}: {e}")
            return pd.DataFrame()
    
    def get_latest_data(self):
        logger.info("Fetching real-time solar data from NOAA...")
        try:
            plasma = self.fetch_json_to_df(self.plasma_url)
            mag = self.fetch_json_to_df(self.mag_url)
            xray = self.fetch_json_to_df(self.xray_url)
            if plasma.empty or mag.empty or xray.empty:
                logger.warning("One or more data sources returned empty data")
                return pd.DataFrame()
            plasma["time_tag"] = pd.to_datetime(plasma["time_tag"], errors="coerce", utc=True)
            mag["time_tag"] = pd.to_datetime(mag["time_tag"], errors="coerce", utc=True)
            xray["time_tag"] = pd.to_datetime(xray["time_tag"], errors="coerce", utc=True)
            plasma = plasma.dropna(subset=["time_tag"]).sort_values("time_tag")
            mag = mag.dropna(subset=["time_tag"]).sort_values("time_tag")
            xray = xray.dropna(subset=["time_tag"]).sort_values("time_tag")
            for col in plasma.columns:
                if col != "time_tag":
                    plasma[col] = pd.to_numeric(plasma[col], errors='coerce')
            for col in mag.columns:
                if col != "time_tag":
                    mag[col] = pd.to_numeric(mag[col], errors='coerce')
            for col in xray.columns:
                if col != "time_tag":
                    xray[col] = pd.to_numeric(xray[col], errors='coerce')
            df = pd.merge_asof(plasma, mag, on="time_tag", direction="nearest")
            df = pd.merge_asof(df, xray, on="time_tag", direction="nearest")
            processed_df = self._process_data(df)
            logger.info(f"Processed {len(processed_df)} records of solar data")
            return processed_df
        except Exception as e:
            logger.error(f"Error fetching dataset: {e}")
            return pd.DataFrame()
    
    def _process_data(self, raw_data):
        if raw_data.empty:
            return pd.DataFrame()
        processed_df = pd.DataFrame()
        processed_df['time'] = raw_data['time_tag']
        field_mapping = {
            'bx_gsm': 'bx_gse_1',
            'by_gsm': 'by_gse_1',
            'bz_gsm': 'bz_gse_1',
            'bt': 'bt_total_1'
        }
        for raw_col, model_col in field_mapping.items():
            if raw_col in raw_data.columns:
                processed_df[model_col] = raw_data[raw_col]
            else:
                logger.warning(f"Column {raw_col} not found in raw data, using zeros")
                processed_df[model_col] = 0
        if 'flux' in raw_data.columns:
            processed_df['xray_flux_long'] = raw_data['flux']
            processed_df['xray_flux_short'] = raw_data['flux']
        else:
            processed_df['xray_flux_long'] = 0
            processed_df['xray_flux_short'] = 0
        for i in range(1, 6):
            col_name = f'epead_proton_flux_p{i}'
            if 'density' in raw_data.columns:
                processed_df[col_name] = raw_data['density'] * (0.5 ** (i-1))
            else:
                processed_df[col_name] = 10 ** (5 - i)
        processed_df['proton_flux_ratio_p1_p2'] = processed_df['epead_proton_flux_p1'] / (processed_df['epead_proton_flux_p2'] + 1e-10)
        processed_df['proton_flux_ratio_p2_p3'] = processed_df['epead_proton_flux_p2'] / (processed_df['epead_proton_flux_p3'] + 1e-10)
        processed_df = processed_df.sort_values('time')
        processed_df['xray_flux_long_diff'] = processed_df['xray_flux_long'].diff().fillna(0)
        processed_df['xray_flux_short_diff'] = processed_df['xray_flux_short'].diff().fillna(0)
        processed_df['xray_flux_long_5min_avg'] = processed_df['xray_flux_long'].rolling(window=5, min_periods=1).mean()
        processed_df['xray_flux_short_5min_avg'] = processed_df['xray_flux_short'].rolling(window=5, min_periods=1).mean()
        processed_df = processed_df.fillna(0)
        return processed_df
