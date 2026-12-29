"""Run GGA off_line game with the tuned agent."""
import sys
sys.path.insert(0, r'D:\Generalist_Gaming_Agent_data')
sys.path.insert(0, r'D:\Generalist Gaming Agent')
import os
os.environ['GGA_HEADLESS'] = '1'

from gga import runner

# Replace sys.argv to pass args to runner.main()
sys.argv = ['runner', '--game', 'off_line', '--agent', 'D:/Generalist Gaming Agent/agent.py']
runner.main()