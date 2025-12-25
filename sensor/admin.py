from django.contrib import admin
from .models import SensorReading, HighLowData, TwoMinuteAverages, HourlyAverages

# Basic registration
admin.site.register(SensorReading)
admin.site.register(HighLowData)
admin.site.register(TwoMinuteAverages)
admin.site.register(HourlyAverages)