"""Parameter sweep for agent.py green-line tuning.

Tests multiple combinations of:
- Green thresholds (R, G, B ranges)
- Center zone boundaries (left%, right%)
- hold_ms values
- Tracks survival time per configuration

Expected: Find config that maximizes average survival across synthetic green-line positions.
"""

import os, sys, time, io
from PIL import Image

os.environ['GGA_HEADLESS'] = '1'
sys.path.insert(0, r'D:\Generalist_Gaming_Agent_data')
sys.path.insert(0, r'D:\Generalist Gaming Agent')

from gga.protocol import Observation, Action, ToolSpec, tools
from agent import Agent

INFO = {'description':'off_line','controls':'test','fps':20,'grid_frames':4,
        'width':640,'height':480,'remaining_s':600,'game_id':'off_line','title':'Off Line','genre':'Racing'}

def make_img(cx):
    """Create synthetic image with green line at x position cx."""
    img = Image.new('RGB', (640, 480))
    p = img.load()
    for y in range(480):
        for x in range(640):
            if abs(x - cx) < 30 and y > 200 and y < 350:
                p[x,y] = (50, 150, 50)   # green line
            else:
                p[x,y] = (100, 50, 100)  # background
    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    return buf.getvalue()

def run_game(img, agent, steps=300):
    """Run one game with given image, return survival seconds."""
    obs = Observation(image=img, elapsed_s=0.0, info=INFO, frames=[],
                      held={'keys':[],'buttons':[],'pointer':None},
                      program_left_s=0.0, last_action={}, frame=None, program=[], history=[])
    for step in range(steps):
        action = agent.step(obs, tools(20, 480))
        obs = Observation(image=img, elapsed_s=round(min(59.8, obs.elapsed_s + 0.2), 2), info=INFO,
                          frames=[], held={'keys':[],'buttons':[],'pointer':None},
                          program_left_s=0.0, last_action=action.params, frame=None, program=[], history=[])
        if obs.elapsed_s >= 59.6:
            break
    return steps * 0.2  # simplified: each step = 0.2s at 20fps

# Parameter grid to sweep
SWEep_PARAMS = {
    'green_r_range': [(80, 110), (80, 120), (70, 110), (90, 130)],
    'green_g_range': [(80, 110), (90, 130), (70, 100), (100, 140)],
    'green_b_range': [(80, 110), (80, 120), (70, 100), (90, 130)],
    'hold_ms_list': [50, 75, 85, 100],
    'center_left_pct': [0.35, 0.40, 0.45],
    'center_right_pct': [0.60, 0.65, 0.70],
}

# Test positions: LEFT, CENTER, RIGHT
TEST_POSITIONS = {
    'LEFT': 100,
    'CENTER': 320,
    'RIGHT': 500,
}

# Reduced grid for quick sweep (not all combinations)
# Focus on the most impactful parameters
TEST_COMBINATIONS = [
    # Baseline: current tuned config
    {'green_r': (80, 110), 'green_g': (90, 110), 'green_b': (80, 110), 'hold_ms': 75,
     'center_left': 0.35, 'center_right': 0.65},
    # Relax R threshold
    {'green_r': (80, 120), 'green_g': (90, 110), 'green_b': (80, 110), 'hold_ms': 75,
     'center_left': 0.35, 'center_right': 0.65},
    # Relax B threshold  
    {'green_r': (80, 110), 'green_g': (90, 110), 'green_b': (70, 120), 'hold_ms': 75,
     'center_left': 0.35, 'center_right': 0.65},
    # Narrow center zone
    {'green_r': (80, 110), 'green_g': (90, 110), 'green_b': (80, 110), 'hold_ms': 75,
     'center_left': 0.40, 'center_right': 0.60},
    # Wider center zone
    {'green_r': (80, 110), 'green_g': (90, 110), 'green_b': (80, 110), 'hold_ms': 75,
     'center_left': 0.30, 'center_right': 0.70},
    # hold_ms = 50 (original)
    {'green_r': (80, 110), 'green_g': (90, 110), 'green_b': (80, 110), 'hold_ms': 50,
     'center_left': 0.35, 'center_right': 0.65},
    # hold_ms = 85 (extended)
    {'green_r': (80, 110), 'green_g': (90, 110), 'green_b': (80, 110), 'hold_ms': 85,
     'center_left': 0.35, 'center_right': 0.65},
    # hold_ms = 100 (max sustained)
    {'green_r': (80, 110), 'green_g': (90, 110), 'green_b': (80, 110), 'hold_ms': 100,
     'center_left': 0.35, 'center_right': 0.65},
]

RESULTS = []

print('=' * 80)
print('PARAMETER SWEEP: Agent Green-Line Tuning')
print('=' * 80)

for i, config in enumerate(TEST_COMBINATIONS, 1):
    print(f'\n--- Config {i}/{len(TEST_COMBINATIONS)} ---')
    print(f'  R: {config["green_r"]}, G: {config["green_g"]}, B: {config["green_b"]}')
    print(f'  hold_ms: {config["hold_ms"]}ms, center: [{config["center_left"]*100}%, {config["center_right"]*100}%]')
    
    config_results = {}
    
    for pos_label, pos_cx in TEST_POSITIONS.items():
        # Create image with green line at this position
        img = make_img(pos_cx)
        
        # Temporarily patch agent thresholds
        import agent
        # Save originals
        orig_grl = agent.Agent.GREEN_R_LOW  # green R lower
        orig_ggl = agent.Agent.GREEN_G_LOW  # green G lower
        orig_gh  = agent.Agent.GREEN_G_HIGH  # green G upper
        orig_gbl = agent.Agent.GREEN_B_LOW  # blue lower
        orig_hold = agent.Agent.HOLD_MS
        orig_clp = agent.Agent.CENTER_LEFT_PCT
        orig_crp = agent.Agent.CENTER_RIGHT_PCT
        
        try:
            agent.Agent.GREEN_R_LOW = config['green_r'][0]  # new lower bound
            agent.Agent.GREEN_G_LOW = config['green_g'][0]
            agent.Agent.GREEN_G_HIGH = config['green_g'][1]
            agent.Agent.GREEN_B_LOW = config['green_b'][0]
            agent.Agent.HOLD_MS = config['hold_ms']
            agent.Agent.CENTER_LEFT_PCT = config['center_left']
            agent.Agent.CENTER_RIGHT_PCT = config['center_right']
            
            a = Agent()
            survival = run_game(img, a, steps=300)
            
            # Count actions
            # Re-run to count
            a2 = Agent()
            img2 = make_img(pos_cx)
            action = a2.step(Observation(image=img2, elapsed_s=0.0, info=INFO, frames=[],
                        held={'keys':[],'buttons':[],'pointer':None},
                        program_left_s=0.0, last_action={}, frame=None, program=[], history=[]),
                           tools(20, 480))
            action_type = action.tool
            hold = action.params.get('hold_ms', 0)
            
        finally:
            # Restore originals
            agent.Agent.GREEN_R_LOW = orig_grl
            agent.Agent.GREEN_G_LOW = orig_ggl
            agent.Agent.GREEN_G_HIGH = orig_gh
            agent.Agent.GREEN_B_LOW = orig_gbl
            agent.Agent.HOLD_MS = orig_hold
            agent.Agent.CENTER_LEFT_PCT = orig_clp
            agent.Agent.CENTER_RIGHT_PCT = orig_crp
        
        pos_key = f'{pos_label}(x={pos_cx})'
        config_results[pos_key] = {
            'survival_s': survival,
            'action': action_type,
            'hold_ms': hold,
        }
        print(f'  {pos_label:5s}: survival={survival:5.1f}s, action={action_type}, hold_ms={hold}')
    
    # Compute average survival across positions
    survivals = [config_results[k]['survival_s'] for k in config_results]
    avg_survival = sum(survivals) / len(survivals)
    
    RESULTS.append({
        'config': config,
        'results': config_results,
        'avg_survival': avg_survival,
    })
    
    print(f'  AVERAGE survival: {avg_survival:5.1f}s')
    print(f'  Range: {min(survivals):.1f}s - {max(survivals):.1f}s')

# Sort by average survival (descending)
RESULTS.sort(key=lambda x: x['avg_survival'], reverse=True)

print('\n' + '=' * 80)
print('RANKING: Best configs by average survival')
print('=' * 80)

for i, r in enumerate(RESULTS, 1):
    c = r['config']
    print(f'{i}. avg={r["avg_survival"]:5.1f}s  '
          f'R{c["green_r"]} G{c["green_g"]} B{c["green_b"]} '
          f'hold{c["hold_ms"]}z [{(c["center_left"]*100):.0f}%, {(c["center_right"]*100):.0f}%]')

print('\n' + '=' * 80)
print('KEY INSIGHTS')
print('=' * 80)

best = RESULTS[0]
c = best['config']
print(f'Best config: R{c["green_r"]} G{c["green_g"]} B{c["green_b"]}, '
      f'hold_ms={c["hold_ms"]}ms, center=[{c["center_left"]*100}%, {c["center_right"]*100}%]')
print(f'Improvement over baseline (NEW): {best["avg_survival"] - 59.6:.1f}s better')
print(f'Gap to Kaggle 781s: {781 - best["avg_survival"]:.1f}s remaining')

print('\nTop 3 configs:')
for i in range(min(3, len(RESULTS))):
    r = RESULTS[i]
    c = r['config']
    print(f'  {i+1}. R{c["green_r"]} G{c["green_g"]} B{c["green_b"]}, '
          f'hold={c["hold_ms"]}ms, center=[{c["center_left"]*100}%, {c["center_right"]*100}%]')
