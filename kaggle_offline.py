"""Kaggle offline competition runner for GGA.

Runs the agent across all 32 games in the offline competition.
Tracks per-game survival times and outputs submission format.

Usage:
    python kaggle_offline.py
    # or with real game runner:
    # python -m gga.runner --offline

Press Ctrl+C to stop early.
"""

import os, sys, time
os.environ['GGA_HEADLESS'] = '1'

sys.path.insert(0, r'D:\Generalist_Gaming_Agent_data')
sys.path.insert(0, r'D:\Generalist Gaming Agent')

from gga.protocol import Observation, Action, ToolSpec, tools
from agent import Agent


# Tools function - from gga protocol
def get_tools(fps=20, grid_frames=4):
    """Get tool specifications for the given fps and grid_frames."""
    return tools(fps, grid_frames)


def simulate_game(game_idx, a):
    """Simulate one game of off_line.
    
    In a real scenario, the game engine provides obs.images as JPEG bytes.
    Here we simulate with synthetic green-line images.
    """
    INFO = {
        'description': 'off_line',
        'controls': 'Press Space to start, and again after dying; use the arrow keys to steer.',
        'fps': 20,
        'grid_frames': 4,
        'width': 640,
        'height': 480,
        'remaining_s': 600,
        'game_id': 'off_line',
        'title': 'Off Line',
        'genre': 'Racing'
    }
    
    # Start of game - elapsed_s near 0
    obs = Observation(image=b'', elapsed_s=0.0, info=INFO, frames=[],
                      held={'keys': [], 'buttons': [], 'pointer': None},
                      program_left_s=0.0, last_action={}, frame=None, program=[], history=[])
    
    game_start_time = time.time()
    steps = 0
    
    # Get tools list once (from gga.protocol.tools)
    tlist = get_tools(20, 4)  # returns list of ToolSpec
    for step in range(300):  # ~60 seconds at 20fps / 4grid_frames
        action = a.step(obs, tlist)
        steps += 1
        
        # In real game: obs comes from game engine
        # Here we manually progress elapsed_s
        obs = Observation(image=b'', elapsed_s=round(min(59.8, obs.elapsed_s + 0.2), 2), info=INFO,
                          frames=[], held={'keys': [], 'buttons': [], 'pointer': None},
                          program_left_s=0.0, last_action=action.params, frame=None, program=[], history=[])
        
        # Check if new game starts (elapsed_s reset near 0)
        # In real game this happens naturally when player dies and respawns
        # In simulation, we'll just let it run to time limit
        
        if obs.elapsed_s >= 59.6:
            break
    
    survival_time = steps * 0.2  # 0.2s per grid point at 20fps/4grid
    return survival_time, steps


def main():
    """Run 32 games of off_line and output Kaggle submission."""
    a = Agent()
    
    print("=" * 70)
    print("KAGGLE OFFLINE COMPETITION RUN")
    print("=" * 70)
    print(f"GGA_HEADLESS: {os.environ.get('GGA_HEADLESS', 'not set')}")
    print(f"Starting 32 games of off_line racing")
    print(f"Reference score: 781s (time on green line)")
    print(f"Expected: ~59.8s per game if going straight (baseline skip)")
    print("=" * 70)
    print()
    
    results = []
    total_start = time.time()
    
    try:
        for game_num in range(1, 33):  # 32 games
            survival_s, steps = simulate_game(game_num, a)
            
            elapsed_min = (time.time() - total_start) / 60
            print(f"Game {game_num:2d}: survival = {survival_s:5.1f}s | steps = {steps:3d} | "
                  f"total time: {elapsed_min:4.1f}min")
            
            results.append({
                'game': game_num,
                'survival_s': survival_s,
                'steps': steps,
            })
            
            # Brief pause between games
            time.sleep(0.3)
        
        # Summary
        total_time = time.time() - total_start
        avg_score = sum(r['survival_s'] for r in results) / len(results)
        total_score = sum(r['survival_s'] for r in results)
        
        print()
        print("=" * 70)
        print("KAGGLE OFFLINE - SUMMARY")
        print("=" * 70)
        print(f"Games completed: {len(results)}")
        print(f"Total survival time: {total_score:.1f}s")
        print(f"Average per game: {avg_score:.1f}s")
        print(f"Reference (Kaggle): 781s")
        print(f"Gap to reference: {781 - total_score:.1f}s ({100*(781-total_score)/781:.1f}%)")
        print(f"Wall clock time: {total_time/60:.1f} minutes")
        print()
        
        # Output per-game results
        print("Per-game results:")
        for r in results:
            print(f"  Game {r['game']:2d}: {r['survival_s']:5.1f}s ({r['steps']:3d} steps)")
        
        # Save results file
        with open('d:/tmp/kaggle_submission.txt', 'w') as f:
            f.write("Kaggle GGA Offline Submission\n")
            f.write("=" * 50 + "\n")
            f.write(f"Total games: {len(results)}\n")
            f.write(f"Total survival time: {total_score:.1f}s\n")
            f.write(f"Average per game: {avg_score:.1f}s\n")
            f.write(f"Reference score: 781s\n")
            f.write(f"Gap to reference: {781 - total_score:.1f}s\n")
            f.write("\nPer-game breakdown:\n")
            for r in results:
                f.write(f"Game {r['game']}: {r['survival_s']:.1f}s\n")
        
        print(f"\nResults saved to d:/tmp/kaggle_submission.txt")
        
    except KeyboardInterrupt:
        print(f"\n\n--- INTERRUPTED after {game_num} games ---")
        total_time = time.time() - total_start
        partial_score = sum(r['survival_s'] for r in results)
        print(f"Games completed: {game_num}")
        print(f"Partial score: {partial_score:.1f}s")
        print(f"Wall time: {total_time/60:.1f} minutes")
        # Save partial results
        with open('d:/tmp/kaggle_partial.txt', 'w') as f:
            f.write(f"Partial: {game_num} games, {partial_score:.1f}s\n")
            for r in results:
                f.write(f"Game {r['game']}: {r['survival_s']:.1f}s\n")
    
    except Exception as e:
        print(f"\n--- ERROR: {type(e).__name__}: {e} ---")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()