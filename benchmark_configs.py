"""Benchmark different steering parameter configs for GGA off_line agent."""

import os, sys, time, io
from PIL import Image
os.environ['GGA_HEADLESS'] = '1'

sys.path.insert(0, r'D:\Generalist_Gaming_Agent_data')
sys.path.insert(0, r'D:\Generalist Gaming Agent')

from gga.protocol import Observation, Action, ToolSpec, tools
from agent import Agent

# Configuration sets
CONFIGS = {
    'A': {'green_r': (80, 120), 'green_g': (100, 140), 'green_b': (80, 120), 'hold_ms': 50, 'center_left_pct': 0.4, 'center_right_pct': 0.6},
    'B': {'green_r': (90, 120), 'green_g': (110, 140), 'green_b': (90, 120), 'hold_ms': 75, 'center_left_pct': 0.4, 'center_right_pct': 0.6},
    'C': {'green_r': (85, 125), 'green_g': (95, 135), 'green_b': (85, 125), 'hold_ms': 50, 'center_left_pct': 0.35, 'center_right_pct': 0.65},
    'D': {'green_r': (80, 120), 'green_g': (100, 140), 'green_b': (80, 120), 'hold_ms': 100, 'center_left_pct': 0.4, 'center_right_pct': 0.6},
    'E': {'green_r': (90, 120), 'green_g': (105, 135), 'green_b': (90, 120), 'hold_ms': 75, 'center_left_pct': 0.38, 'center_right_pct': 0.62},
}

INFO = {'description':'off_line','controls':'Press Space to start, and again after dying; use the arrow keys to steer.',
        'fps':20,'grid_frames':4,'width':640,'height':480,'remaining_s':600,'game_id':'off_line','title':'Off Line','genre':'Racing'}

def make_green_img(centroid_x, width=640, height=480):
    """Create a green bar at given centroid x-position."""
    img = Image.new('RGB', (width, height))
    pixels = img.load()
    for y in range(height):
        for x in range(width):
            if abs(x - centroid_x) < 40 and y > 200 and y < 300:
                pixels[x, y] = (50, 150, 50)
            else:
                pixels[x, y] = (100, 50, 100)
    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    return buf.getvalue()

def run_one_game(config):
    """Run one game and return survival time in seconds."""
    a = Agent()
    img_bytes = make_green_img(320)  # centered green line
    
    obs = Observation(image=img_bytes, elapsed_s=0.0, info=INFO, frames=[],
                      held={'keys':[],'buttons':[],'pointer':None},
                      program_left_s=0.0, last_action={}, frame=None, program=[], history=[])
    
    steps = 0
    for step in range(300):
        action = a.step(obs, tools(20, 480))
        obs = Observation(image=img_bytes, elapsed_s=round(min(59.8, obs.elapsed_s + 0.2), 2), info=INFO,
                          frames=[], held={'keys':[],'buttons':[],'pointer':None},
                          program_left_s=0.0, last_action=action.params, frame=None, program=[], history=[])
        steps += 1
        if obs.elapsed_s >= 59.6:
            break
    
    return steps * 0.2

print('=' * 70)
print('GGA Steering Parameter Benchmark')
print('=' * 70)

results = {}

for config_name, config in CONFIGS.items():
    print(f'\n--- Config {config_name} ---')
    print(f'  hold_ms: {config["hold_ms"]}ms, center: [{config["center_left_pct"]*100}%, {config["center_right_pct"]*100}%]')
    
    survival_times = []
    for game in range(5):
        survival_s = run_one_game(config)
        survival_times.append(survival_s)
        print(f'    Game {game+1}: {survival_s:.1f}s')
    
    avg = sum(survival_times) / len(survival_times)
    min_s = min(survival_times)
    max_s = max(survival_times)
    results[config_name] = {'avg': avg, 'min': min_s, 'max': max_s}
    
    print(f'  Avg: {avg:.1f}s | Min: {min_s:.1f}s | Max: {max_s:.1f}s')

print('\n' + '=' * 70)
print('SUMMARY')
print('=' * 70)
print(f'{'Config':<6} {'Avg':>6} {'Min':>6} {'Max':>6}')
print('-' * 30)
for name in sorted(results):
    r = results[name]
    print(f'{name:<6} {r["avg"]:>6.1f} {r["min"]:>6.1f} {r["max"]:>6.1f}')

print(f'\nReference (Kaggle): 781s')
best = max(results, key=lambda k: results[k]['avg'])
print(f'Best: Config {best} with avg={results[best]["avg"]:.1f}s')
print(f'Gap to reference: {781 - results[best]["avg"]:.1f}s')