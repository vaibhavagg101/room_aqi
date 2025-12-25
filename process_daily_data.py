import os
import django
import sys

from django.utils import timezone
from datetime import timedelta, time, datetime 

PROJECT_PATH = '/home/pi/room_aqi/' 
PROJECT_SETTINGS = 'room_aqi.settings' 

sys.path.append(PROJECT_PATH)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', PROJECT_SETTINGS)
django.setup()

from sensor.models import SensorReading, HighLowData, TwoMinuteAverages, HourlyAverages

from django.db.models import Max, Min, Avg
from django.db import transaction

def hourly_avg_data_entry():
    yesterday = timezone.localtime(timezone.now()).date() - timedelta(days=1)
    start_of_day = timezone.make_aware(datetime.combine(yesterday, time.min))
    end_of_day = timezone.make_aware(datetime.combine(yesterday, time.max))
    two_min_data = TwoMinuteAverages.objects.filter(timestamp__range=(start_of_day, end_of_day))
    
    for i in range(0,24):
        hour_data = two_min_data.filter(timestamp__hour=i)
        if hour_data.exists():
            stats = hour_data.aggregate(
                avg_co2=Avg('co2'),
                avg_temp=Avg('temperature'),
                avg_hum=Avg('humidity'),
                avg_pm1=Avg('pm1_0'),
                avg_pm25=Avg('pm2_5'),
                avg_pm4=Avg('pm4_0'),
                avg_pm10=Avg('pm10'),
                avg_aqi_india=Avg('aqi_india'),
                avg_aqi_usa=Avg('aqi_usa'),
                avg_aqi_china=Avg('aqi_china')
            )
            try:
                with transaction.atomic():
                    hourly_avg = HourlyAverages(
                        hour=i,
                        date=yesterday,
                        co2=stats['avg_co2'],
                        temperature=stats['avg_temp'],
                        humidity=stats['avg_hum'],
                        pm1_0=stats['avg_pm1'],
                        pm2_5=stats['avg_pm25'],
                        pm4_0=stats['avg_pm4'],
                        pm10=stats['avg_pm10'],
                        aqi_india=stats['avg_aqi_india'],
                        aqi_usa=stats['avg_aqi_usa'],
                        aqi_china=stats['avg_aqi_china']
                    )
                hourly_avg.save()
                
                # debug
                # print(f"Save hour {i}: {hourly_avg.__dict__}\n")
                
                print(f"Saved hourly average for hour {i} to DB.\n")
            except Exception as e:
                print(f"Error saving hourly average for hour {i}: {e}")
        
    two_min_data.delete()

def main():
    yesterday = timezone.localtime(timezone.now()).date() - timedelta(days=1)
    start_of_day = timezone.make_aware(datetime.combine(yesterday, time.min))
    end_of_day = timezone.make_aware(datetime.combine(yesterday, time.max))

    readings = TwoMinuteAverages.objects.filter(timestamp__range=(start_of_day, end_of_day))

    if not readings.exists():
        sys.exit(0)
    else:
        stats = readings.aggregate(
            max_co2=Max('co2'), min_co2=Min('co2'),
            max_temp=Max('temperature'), min_temp=Min('temperature'),
            max_hum=Max('humidity'), min_hum=Min('humidity'),
            max_pm1=Max('pm1_0'), min_pm1=Min('pm1_0'),
            max_pm25=Max('pm2_5'), min_pm25=Min('pm2_5'),
            max_pm4=Max('pm4_0'), min_pm4=Min('pm4_0'),
            max_pm10=Max('pm10'), min_pm10=Min('pm10'),
            max_aqi_india=Max('aqi_india'), min_aqi_india=Min('aqi_india'),
            max_aqi_usa=Max('aqi_usa'), min_aqi_usa=Min('aqi_usa'),
            max_aqi_china=Max('aqi_china'), min_aqi_china=Min('aqi_china')
        )
        
        try:
            with transaction.atomic():
                highlow = HighLowData(
                    date=yesterday,
                    
                    high_co2=stats['max_co2'],
                    low_co2=stats['min_co2'],
                    
                    high_temp=stats['max_temp'],
                    low_temp=stats['min_temp'],
                    
                    high_humidity=stats['max_hum'],
                    low_humidity=stats['min_hum'],
                    
                    high_pm1_0=stats['max_pm1'],
                    low_pm1_0=stats['min_pm1'],
                    
                    high_pm2_5=stats['max_pm25'],
                    low_pm2_5=stats['min_pm25'],
                    
                    high_pm4_0=stats['max_pm4'],
                    low_pm4_0=stats['min_pm4'],
                    
                    high_pm10=stats['max_pm10'],
                    low_pm10=stats['min_pm10'],
                    
                    high_aqi_india=stats['max_aqi_india'],
                    low_aqi_india=stats['min_aqi_india'],
                    
                    high_aqi_usa=stats['max_aqi_usa'],
                    low_aqi_usa=stats['min_aqi_usa'],
                    
                    high_aqi_china=stats['max_aqi_china'],
                    low_aqi_china=stats['min_aqi_china']
                )
            highlow.save()
            count, _ = SensorReading.objects.filter(timestamp__range=(start_of_day, end_of_day)).delete()
            
            # debug
            # print(f"Save highlow data: {highlow.__dict__}\n")
            
            print(f"Successfully archived {yesterday}: Saved HighLowData and deleted {count} raw readings.\n")
            
        except Exception as e:
            print(f"Error saving HighLowData: {e}")
            sys.exit(1)

if __name__ == "__main__":
    main()
    hourly_avg_data_entry()