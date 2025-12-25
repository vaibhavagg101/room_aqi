import math

def calculate_aqi_score(concentration, breakpoints):
    """
    Generic linear interpolation function used by all standards.
    
    Args:
        concentration (float): The pollutant concentration (PM2.5 or PM10).
        breakpoints (list of tuples): List of ((conc_low, conc_high), (aqi_low, aqi_high)).
    
    Returns:
        int: The calculated AQI score.
    """
    if concentration is None:
        return None
        
    for (conc_low, conc_high), (aqi_low, aqi_high) in breakpoints:
        if conc_low <= concentration <= conc_high:
            # Linear Interpolation Formula
            aqi = ((aqi_high - aqi_low) / (conc_high - conc_low)) * (concentration - conc_low) + aqi_low
            return round(aqi)
            
    # Handle out of bounds (extreme pollution) by capping at max AQI or extrapolating
    # For this script, we return the max AQI in the last bucket if exceeded
    return breakpoints[-1][1][1]

class AQICalculator:
    def __init__(self):
        # Define Breakpoints: ((Conc_Low, Conc_High), (AQI_Low, AQI_High))
        
        # --- INDIA (CPCB) STANDARDS ---
        self.india_pm25 = [
            ((0, 30), (0, 50)),
            ((30, 60), (51, 100)),
            ((60, 90), (101, 200)),
            ((90, 120), (201, 300)),
            ((120, 250), (301, 400)),
            ((250, 1000), (401, 500)) # Upper limit extrapolation
        ]
        self.india_pm10 = [
            ((0, 50), (0, 50)),
            ((50, 100), (51, 100)),
            ((100, 250), (101, 200)),
            ((250, 350), (201, 300)),
            ((350, 430), (301, 400)),
            ((430, 1000), (401, 500))
        ]

        # --- USA (EPA 2024 Updated) STANDARDS ---
        # Note: EPA uses "truncated" concentrations (integer for PM10, 1 decimal for PM2.5)
        self.us_pm25 = [
            ((0.0, 9.0), (0, 50)),
            ((9.1, 35.4), (51, 100)),
            ((35.5, 55.4), (101, 150)),
            ((55.5, 125.4), (151, 200)),
            ((125.5, 225.4), (201, 300)),
            ((225.5, 325.4), (301, 500)) 
        ]
        self.us_pm10 = [
            ((0, 54), (0, 50)),
            ((55, 154), (51, 100)),
            ((155, 254), (101, 150)),
            ((255, 354), (151, 200)),
            ((355, 424), (201, 300)),
            ((425, 504), (301, 400)),
            ((505, 604), (401, 500))
        ]

        # --- CHINA (HJ 633-2012) STANDARDS ---
        self.china_pm25 = [
            ((0, 35), (0, 50)),
            ((35, 75), (51, 100)),
            ((75, 115), (101, 150)),
            ((115, 150), (151, 200)),
            ((150, 250), (201, 300)),
            ((250, 350), (301, 400)),
            ((350, 500), (401, 500))
        ]
        self.china_pm10 = [
            ((0, 50), (0, 50)),
            ((50, 150), (51, 100)),
            ((150, 250), (101, 150)),
            ((250, 350), (151, 200)),
            ((350, 420), (201, 300)),
            ((420, 500), (301, 400)),
            ((500, 600), (401, 500))
        ]

    def get_aqi(self, pm25, pm10, country="india"):
        country = country.lower()
        aqi_pm25 = 0
        aqi_pm10 = 0

        if country == "india":
            aqi_pm25 = calculate_aqi_score(pm25, self.india_pm25)
            aqi_pm10 = calculate_aqi_score(pm10, self.india_pm10)
        
        elif country == "usa":
            aqi_pm25 = calculate_aqi_score(pm25, self.us_pm25)
            aqi_pm10 = calculate_aqi_score(pm10, self.us_pm10)
            
        elif country == "china":
            aqi_pm25 = calculate_aqi_score(pm25, self.china_pm25)
            aqi_pm10 = calculate_aqi_score(pm10, self.china_pm10)
            
        else:
            return "Error: Country not supported. Use 'india', 'usa', or 'china'."

        # The final AQI is the maximum of the individual pollutant sub-indices
        final_aqi = max(filter(None, [aqi_pm25, aqi_pm10]))
        return final_aqi if final_aqi is not None else None