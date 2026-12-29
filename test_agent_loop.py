#!/usr/bin/env python
import os, sys, time, json
sys.path.insert(0, r'D:\Generalist_Gaming_Agent_data')
sys.path.insert(0, r'D:\Generalist Gaming Agent')
import signal
if not hasattr(signal, 'SIGHUP'):
    signal.SIGHUP = signal.SIGTERM

os.environ['GGA_HEADLESS'] = '1'

from gga.protocol import Observation, Action, ToolSpec, tools
from agent import Agent

a = Agent()

# Simulate game loop at 20 fps with decision points every 200 ms (4 frames)
fps = 20
grid_frames = 4

print('=== Agent Logging Baseline ===')
print('Game: off_line')
print('FPS:', fps, 'Grid frames:', grid_frames)
print()

# Simulate a game episode
elapsed_s = 0.0
max_elapsed = 60.0  # run for ~60 seconds
step_count = 0
last_print_elapsed = 0.0

while elapsed_s < max_elapsed:
    # Create observation with current elapsed_s
    info = {
        'description': 'Stay on the green line to preserve health, collect blue healing squares, and avoid orange squares. Score is time spent on the line.',
        'controls': 'Press Space to start, and again after dying; use the arrow keys to steer.',
        'fps': fps,
        'grid_frames': grid_frames,
        'width': 640,
        'height': 480,
        'remaining_s': max_elapsed - elapsed_s,
        'game_id': 'off_line',
        'title': 'Off Line',
        'genre': 'Racing'
    }
    
    obs = Observation(
        image=b'',
        elapsed_s=round(elapsed_s, 2),
        info=info,
        frames=[],
        held={'keys': [], 'buttons': [], 'pointer': None},
        program_left_s=0.0,
        last_action={},
        frame=None,
        program=[],
        history=[]
    )
    
    # Call step - this will print brief on first game (elapsed_s < 0.1)
    action = a.step(obs, tools(fps, 480))
    
    step_count += 1
    elapsed_s += 0.2  # 200ms per grid point
    
    # Print every few steps
    if step_count % 5 == 0 or abs(elapsed_s - last_print_elapsed - 1.0) < 0.1:
        pkey = list(action.params.keys()) if action.params else "empty"
        print('Step %d: elapsed_s=%.2f, action=%s, last_action keys=%s' % (step_count, obs.elapsed_s, action.tool, pkey))
        last_print_elapsed = obs.elapsed_s
    
    # If elapsed_s wraps near 0 (new game), reset the printed flag
    if obs.elapsed_s < 0.1:
        a._printed = False  # reset for new game

print()
print('Total steps:', step_count)
print('Done')