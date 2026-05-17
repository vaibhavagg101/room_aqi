from django.shortcuts import render
from django.http import JsonResponse
from django.http import HttpResponse
from .models import SensorReading, HighLowData
from django.utils import timezone
from datetime import timedelta, date
from collections import defaultdict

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
                'temperature': round(current_reading.temperature),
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

def analysis_data(request):
    granularity = request.GET.get('granularity', 'daily')
    range_param = request.GET.get('range', '30')
    end_date = date.today()

    if range_param == 'all':
        start_date = date(2000, 1, 1)
    else:
        try:
            range_days = int(range_param)
        except ValueError:
            range_days = 30
        start_date = end_date - timedelta(days=range_days)

    hl_qs = HighLowData.objects.filter(date__gte=start_date, date__lte=end_date).order_by('date')

    def avg_hl(high, low):
        if high is None or low is None:
            return None
        return round((high + low) / 2, 2)

    daily_points = []
    for r in hl_qs:
        daily_points.append({
            'date': r.date.isoformat(),
            'co2': avg_hl(r.high_co2, r.low_co2),
            'temperature': avg_hl(r.high_temp, r.low_temp),
            'humidity': avg_hl(r.high_humidity, r.low_humidity),
            'pm1_0': avg_hl(r.high_pm1_0, r.low_pm1_0),
            'pm2_5': avg_hl(r.high_pm2_5, r.low_pm2_5),
            'pm4_0': avg_hl(r.high_pm4_0, r.low_pm4_0),
            'pm10': avg_hl(r.high_pm10, r.low_pm10),
            'aqi_india': avg_hl(r.high_aqi_india, r.low_aqi_india),
            'aqi_usa': avg_hl(r.high_aqi_usa, r.low_aqi_usa),
            'aqi_china': avg_hl(r.high_aqi_china, r.low_aqi_china),
        })

    def _avg_bucket(bucket):
        keys = ['co2', 'temperature', 'humidity', 'pm1_0', 'pm2_5', 'pm4_0', 'pm10',
                'aqi_india', 'aqi_usa', 'aqi_china']
        point = {'date': bucket[0]['date']}
        for k in keys:
            vals = [b[k] for b in bucket if b[k] is not None]
            point[k] = round(sum(vals) / len(vals), 2) if vals else None
        return point

    if granularity == 'daily':
        data = daily_points
    elif granularity == 'weekly':
        data = [_avg_bucket(daily_points[i:i+7]) for i in range(0, len(daily_points), 7)]
    elif granularity == 'biweekly':
        data = [_avg_bucket(daily_points[i:i+14]) for i in range(0, len(daily_points), 14)]
    elif granularity == 'monthly':
        buckets = defaultdict(list)
        for p in daily_points:
            buckets[p['date'][:7]].append(p)
        data = [_avg_bucket(v) for k, v in sorted(buckets.items())]
    else:
        data = daily_points

    return JsonResponse({'data': data})