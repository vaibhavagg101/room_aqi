import argparse
import time
import sys
import aqi_calculator as aqi
from sensirion_i2c_driver import LinuxI2cTransceiver, I2cConnection, CrcCalculator
from sensirion_driver_adapters.i2c_adapter.i2c_channel import I2cChannel

# SPS30
from sensirion_i2c_sps30.device import Sps30Device
from sensirion_i2c_sps30.commands import OutputFormat

# SCD41
from sensirion_i2c_scd4x.device import Scd4xDevice

import os
import django

PROJECT_PATH = '/home/pi/room_aqi/' 
PROJECT_SETTINGS = 'room_aqi.settings' 

sys.path.append(PROJECT_PATH)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', PROJECT_SETTINGS)
django.setup()

from sensor.models import SensorReading, TwoMinuteAverages

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--i2c-port', '-p', default='/dev/i2c-1')
    args = parser.parse_args()

    with LinuxI2cTransceiver(args.i2c_port) as i2c_transceiver:
        
        # --- Setup SPS30 (Address 0x69) ---
        channel_sps30 = I2cChannel(I2cConnection(i2c_transceiver),
                                   slave_address=0x69,
                                   crc=CrcCalculator(8, 0x31, 0xff, 0x0))
        sensor_sps30 = Sps30Device(channel_sps30)

        # --- Setup SCD4x (Address 0x62) ---
        channel_scd4x = I2cChannel(I2cConnection(i2c_transceiver),
                                   slave_address=0x62,
                                   crc=CrcCalculator(8, 0x31, 0xff, 0x0))
        sensor_scd4x = Scd4xDevice(channel_scd4x)

        print("Initializing sensors...")
        
        try:
            sensor_sps30.stop_measurement()
            time.sleep(0.1)
        except BaseException:
            pass
            
        print(f"SPS30 Serial: {sensor_sps30.read_serial_number()}")
        # Start SPS30 (OutputFormat 1280 = Unsigned 16-bit integer)
        sensor_sps30.start_measurement(OutputFormat(1280))
        time.sleep(1)

        sensor_scd4x.wake_up()
        sensor_scd4x.stop_periodic_measurement()
        sensor_scd4x.reinit()
        print(f"SCD4x Serial: {sensor_scd4x.get_serial_number()}")
        sensor_scd4x.start_periodic_measurement()

        time.sleep(60) # Initial warm-up period

        print("\nStarting measurement loop... (Data updates every ~5 seconds)")
        print("-" * 60)

        count_for_two_min_avg = 0
        
        try:
            while True:
                # We collect data from SPS30 for approx 5 seconds while waiting for SCD4x
                sps_sums = [0] * 10
                sps_count = 0
                
                # We target a 5-second window to match SCD41
                end_time = time.time() + 5.0
                
                while time.time() < end_time:
                    try:
                        if sensor_sps30.read_data_ready_flag():
                            values = sensor_sps30.read_measurement_values_uint16()
                            
                            for i, val in enumerate(values):
                                sps_sums[i] += val
                            sps_count += 1
                    except BaseException:
                        pass # Skip bad reads
                    
                    time.sleep(0.1)

                while not sensor_scd4x.get_data_ready_status():
                    time.sleep(0.1)
                
                co2, temp, humidity = sensor_scd4x.read_measurement()

                if sps_count > 0:
                    sps_avgs = [x / sps_count for x in sps_sums]
                else:
                    sps_avgs = [0] * 10

                aqi_calc = aqi.AQICalculator()
                india = aqi_calc.get_aqi(sps_avgs[1], sps_avgs[3], country="india")
                usa = aqi_calc.get_aqi(sps_avgs[1], sps_avgs[3], country="usa")
                china = aqi_calc.get_aqi(sps_avgs[1], sps_avgs[3], country="china")

                try:
                    reading = SensorReading.objects.create(
                        co2=float(co2.value),
                        temperature=float(temp.value),
                        humidity=float(humidity.value),
                        pm1_0=sps_avgs[0],
                        pm2_5=sps_avgs[1],
                        pm4_0=sps_avgs[2],
                        pm10=sps_avgs[3],
                        aqi_india=india,
                        aqi_usa=usa,
                        aqi_china=china
                    )
                    print(f"Saved to DB: ID {reading.id} @ {reading.timestamp}")
                except Exception as db_err:
                    print(f"Database Error: {db_err}")
                
                # TwoMinutesAverages model entry
                if count_for_two_min_avg < 23:
                    count_for_two_min_avg += 1
                else:
                    count_for_two_min_avg = 0
                    try:
                        data_for_avg = SensorReading.objects.order_by('-timestamp')[:24]
                        if data_for_avg.count() == 24:
                            avg_co2 = sum([r.co2 for r in data_for_avg]) / 24.0
                            avg_temp = sum([r.temperature for r in data_for_avg]) / 24.0
                            avg_humidity = sum([r.humidity for r in data_for_avg]) / 24.0
                            avg_pm1_0 = sum([r.pm1_0 for r in data_for_avg]) / 24.0
                            avg_pm2_5 = sum([r.pm2_5 for r in data_for_avg]) / 24.0
                            avg_pm4_0 = sum([r.pm4_0 for r in data_for_avg]) / 24.0
                            avg_pm10 = sum([r.pm10 for r in data_for_avg]) / 24.0
                            
                            avg_aqi_india = aqi_calc.get_aqi(avg_pm2_5, avg_pm10, country="india")
                            avg_aqi_usa = aqi_calc.get_aqi(avg_pm2_5, avg_pm10, country="usa")
                            avg_aqi_china = aqi_calc.get_aqi(avg_pm2_5, avg_pm10, country="china")
                            
                            TwoMinuteAverages.objects.create(
                                co2=avg_co2,
                                temperature=avg_temp,
                                humidity=avg_humidity,
                                pm1_0=avg_pm1_0,
                                pm2_5=avg_pm2_5,
                                pm4_0=avg_pm4_0,
                                pm10=avg_pm10,
                                aqi_india=avg_aqi_india,
                                aqi_usa=avg_aqi_usa,
                                aqi_china=avg_aqi_china
                            )
                            print("Saved 2-minute average to DB.")
                    except Exception as avg_err:
                        print(f"Error computing/saving 2-minute average: {avg_err}")
                
        except KeyboardInterrupt:
            print("\nStopping...")
        except BaseException as e:
            print(f"Error: {e}")
        finally:
            # Clean shutdown
            try:
                sensor_sps30.stop_measurement()
            except:
                pass
            try:
                sensor_scd4x.stop_periodic_measurement()
            except:
                pass

if __name__ == '__main__':
    main()