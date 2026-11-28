import sys, io, requests, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
B = 'http://127.0.0.1:8000'

r = requests.post(B + '/api/preferences/submit', json={'answers': [
    {'question_id': 'travel_style', 'answer': 'NATURE'},
    {'question_id': 'pace', 'answer': 'RELAXED'},
    {'question_id': 'food_style', 'answer': 'STREET'},
    {'question_id': 'activity_prefs', 'answer': ['CULTURAL', 'FOOD']},
    {'question_id': 'accommodation', 'answer': 'BNB'},
]})
pid = r.json()['id']

r = requests.post(B + '/api/trips', json={
    'preference_id': pid, 'destination': '成都', 'departure_city': '北京',
    'start_date': '2026-08-01', 'end_date': '2026-08-04', 'total_days': 4,
    'num_adults': 2, 'total_budget': 10000, 'transport_preference': 'SMART',
})
tid = r.json()['id']
print(f'Trip: {tid}')

requests.post(B + '/api/plan/generate/' + tid, json={'use_real_data': True})

for i in range(20):
    time.sleep(2)
    r = requests.get(B + '/api/plan/status/' + tid)
    s = r.json()
    if s['status'] in ('COMPLETED', 'FAILED'):
        break

r = requests.get(B + '/api/trips/' + tid + '/full')
d = r.json()

print('\n=== Transport (round-trip) ===')
for t in d['transport_recommendations']:
    print(f"  {t.get('direction', '?'):8s} | {t['transport_type']:6s} | {t['departure_city']} -> {t['arrival_city']} | CNY {t['price']:.0f}")
    print(f"           URL: {t['booking_url']}")

print('\n=== Hotel ===')
h = d['hotel_recommendations'][0]
hotel_pct = h['total_price'] / d['trip']['total_budget'] * 100
print(f"  {h['hotel_name']} | CNY {h['total_price']:.0f} ({hotel_pct:.0f}% of budget)")
print(f"  Booking: {h['booking_url']}")

print(f'\n=== Budget ===')
print(f"  Total estimated: CNY {d['total_estimated_cost']:.0f}")
print(f"  Budget:          CNY {d['trip']['total_budget']:.0f}")
print(f"  Remaining:       CNY {d['budget_remaining']:.0f} ({d['budget_remaining']/d['trip']['total_budget']*100:.0f}%)")
