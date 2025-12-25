from django.shortcuts import render
from django.http import JsonResponse
from django.http import HttpResponse
from .models import SensorReading, HighLowData
from django.utils import timezone
from datetime import timedelta

# Create your views here.
def index(request):
    current_reading = SensorReading.objects.last()
    
    if current_reading is None:
        return HttpResponse("No sensor readings available.", status=404)
    else:
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        wants_json = 'application/json' in request.META.get('HTTP_ACCEPT', '')
        
        if not (is_ajax or wants_json):
            stale = current_reading.timestamp < (timezone.now() - timedelta(seconds=15))
            context = {
                'reading': current_reading,
                'is_stale': stale
            }
            return render(request, 'sensor/index.html', context)
        else:
            stale = current_reading.timestamp < (timezone.now() - timedelta(seconds=15))
            local_timestamp = timezone.localtime(current_reading.timestamp) # using UTC, so convert to local time
            data = {
                'timestamp': local_timestamp.strftime("%d %B, %Y %I:%M:%S %p"),
                'temperature': f"{current_reading.temperature:.1f}",
                'humidity': int(current_reading.humidity),
                'co2': int(current_reading.co2),
                'pm1_0': int(current_reading.pm1_0),
                'pm2_5': int(current_reading.pm2_5),
                'pm10': int(current_reading.pm10),
                'aqi_india': current_reading.aqi_india,
                'aqi_usa': current_reading.aqi_usa,
                'aqi_china': current_reading.aqi_china,
                'is_stale': stale
            }
            return JsonResponse(data)
    
def analysis(request):
    return render(request, 'sensor/analysis.html')

def system_overview(request):
    return render(request, 'sensor/system_overview.html')