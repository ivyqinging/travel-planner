import sys, io, requests, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
B = 'http://127.0.0.1:8000'

# Prefs
r = requests.post(f'{B}/api/preferences/submit', json={'answers': [
    {'question_id': 'travel_style', 'answer': 'NATURE'},
    {'question_id': 'pace', 'answer': 'RELAXED'},
    {'question_id': 'food_style', 'answer': 'STREET'},
    {'question_id': 'activity_prefs', 'answer': ['CULTURAL', 'FOOD']},
    {'question_id': 'accommodation', 'answer': 'BNB'},
]})
pid = r.json()['id']
print(f'Pref: {pid}')

# Trip
r = requests.post(f'{B}/api/trips', json={
    'preference_id': pid, 'destination': '西双版纳', 'departure_city': '昆明',
    'start_date': '2026-08-01', 'end_date': '2026-08-04', 'total_days': 4,
    'num_adults': 2, 'total_budget': 8000, 'transport_preference': 'SMART',
})
tid = r.json()['id']
print(f'Trip: {tid}')

# Generate
print('Generating (calling Amap API)...')
requests.post(f'{B}/api/plan/generate/{tid}', json={'use_real_data': True})

# Wait
for i in range(30):
    time.sleep(2)
    r = requests.get(f'{B}/api/plan/status/{tid}')
    s = r.json()
    print(f'  [{s["progress"]}] {s["message"][:50]}')
    if s['status'] in ('COMPLETED', 'FAILED'):
        break

# Check
r = requests.get(f'{B}/api/trips/{tid}/full')
d = r.json()

print(f"\nStatus: {d['trip']['status']} | Days: {len(d['day_plans'])} | Hotels: {len(d['hotel_recommendations'])}")

# Find first real coord
lat = None
for dp in d['day_plans']:
    for a in dp.get('activities', []):
        if a.get('latitude') and a.get('longitude'):
            lat = a['latitude']
            break
    if lat:
        break

if lat and abs(lat - 22.0) < 5:
    print(f'[PASS] Real Xishuangbanna data! lat={lat:.4f}')
else:
    print(f'[FAIL] lat={lat}')

# Show activities
for dp in d['day_plans'][:2]:
    print(f'\nDay {dp["day_number"]} ({dp["date"]}): {len(dp["activities"])} activities')
    for a in dp['activities'][:5]:
        coords = f'({a.get("latitude", 0):.4f}, {a.get("longitude", 0):.4f})' if a.get('latitude') else ''
        print(f'  {str(a["start_time"])[:5]}-{str(a["end_time"])[:5]} | {a["title"][:45]} {coords}')
