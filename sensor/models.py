from django.db import models

class SensorReading(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True)
    
    # SCD41
    co2 = models.FloatField(help_text="CO2 in ppm")
    temperature = models.FloatField(help_text="Temperature in Celsius")
    humidity = models.FloatField(help_text="Relative Humidity %")
    
    # SPS30
    pm1_0 = models.FloatField(default=0.0)
    pm2_5 = models.FloatField(default=0.0)
    pm4_0 = models.FloatField(default=0.0)
    pm10 = models.FloatField(default=0.0)
    
    # AQI Fields
    aqi_india = models.IntegerField(null=True, blank=True)
    aqi_usa = models.IntegerField(null=True, blank=True)
    aqi_china = models.IntegerField(null=True, blank=True)

class HighLowData(models.Model):
    date = models.DateField()

    high_co2 = models.FloatField(help_text="Highest CO2 in ppm")
    low_co2 = models.FloatField(help_text="Lowest CO2 in ppm")
    high_temp = models.FloatField(help_text="Highest Temperature in Celsius")
    low_temp = models.FloatField(help_text="Lowest Temperature in Celsius")
    high_humidity = models.FloatField(help_text="Highest Relative Humidity %")
    low_humidity = models.FloatField(help_text="Lowest Relative Humidity %")

    high_pm1_0 = models.FloatField()
    low_pm1_0 = models.FloatField()
    high_pm2_5 = models.FloatField()
    low_pm2_5 = models.FloatField()
    high_pm4_0 = models.FloatField()
    low_pm4_0 = models.FloatField()
    high_pm10 = models.FloatField()
    low_pm10 = models.FloatField()
    
    high_aqi_india = models.IntegerField(null=True, blank=True)
    low_aqi_india = models.IntegerField(null=True, blank=True)
    high_aqi_usa = models.IntegerField(null=True, blank=True)
    low_aqi_usa = models.IntegerField(null=True, blank=True)
    high_aqi_china = models.IntegerField(null=True, blank=True)
    low_aqi_china = models.IntegerField(null=True, blank=True)
    
class TwoMinuteAverages(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True)
    
    co2 = models.FloatField(help_text="2-minute average CO2 in ppm")
    temperature = models.FloatField(help_text="2-minute average Temperature in Celsius")
    humidity = models.FloatField(help_text="2-minute average Relative Humidity %")
    
    pm1_0 = models.FloatField(default=0.0)
    pm2_5 = models.FloatField(default=0.0)
    pm4_0 = models.FloatField(default=0.0)
    pm10 = models.FloatField(default=0.0)
    
    aqi_india = models.IntegerField(null=True, blank=True)
    aqi_usa = models.IntegerField(null=True, blank=True)
    aqi_china = models.IntegerField(null=True, blank=True)
    
class HourlyAverages(models.Model):
    co2 = models.FloatField()
    temperature = models.FloatField()
    humidity = models.FloatField()
    
    pm1_0 = models.FloatField(default=0.0)
    pm2_5 = models.FloatField(default=0.0)
    pm4_0 = models.FloatField(default=0.0)
    pm10 = models.FloatField(default=0.0)
    
    aqi_india = models.IntegerField(null=True, blank=True)
    aqi_usa = models.IntegerField(null=True, blank=True)
    aqi_china = models.IntegerField(null=True, blank=True)
    
    hour = models.IntegerField()
    date = models.DateField()