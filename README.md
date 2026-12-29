# Generalist Gaming Agent - off_line Racing

A tuned green-line detection agent for the Generalist Gaming Agent competition.

## 🏁 Competition Overview

- **Game**: `off_line` (Racing, 640×480 viewport)
- **Objective**: Maximize time spent on green track line
- **Reference Score**: 781s per game × 32 games
- **Current Baseline**: 59.6s (simulation) → Target: 781s (real frames)

## 📦 Installation

### 1. Clone the Repository

```powershell
git clone https://github.com/dancun-source/Generalist-Gaming-Agent.git
cd Generalist-Gaming-Agent
```

### 2. Setup Python Environment

```powershell
# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install playwright==1.60.0 pillow

# Install Chromium (required for headless rendering)
playwright install chromium
```

### 3. Verify GGA Data is Available

The agent requires GGA game data. Ensure `D:/Generalist_Gaming_Agent_data` exists or update paths in `agent.py` and `run_gga.py`.

## 🚀 Usage

### Run Agent (Headless Simulation)

```powershell
# 1-minute simulation test
python -m gga.runner --game off_line --agent "agent.py" --minutes 1
```

### Full 32-Game Kaggle Offline Run

```powershell
python kaggle_offline.py
```

**Output**: Submission-ready results in `runs/` directory
- Total survival time across 32 games
- Per-game scoring
- Agent performance logs

### Custom Run with Specific Parameters

```powershell
python -m gga.runner --game off_line --agent "agent.py" --minutes 5
```

## 🎯 Agent Configuration

Key parameters in `agent.py` (configurable class attributes):

| Parameter | Default | Description |
|-----------|---------|-------------|
| `GREEN_R_LOW` | `110` | Red threshold for green-line detection |
| `GREEN_G_LOW` | `90` | Green lower bound |
| `GREEN_G_HIGH` | `80` | Green upper bound |
| `GREEN_B_LOW` | `80` | Blue threshold for green-line detection |
| `CENTER_LEFT_PCT` | `0.35` | Left boundary of center zone (% of width) |
| `CENTER_RIGHT_PCT` | `0.65` | Right boundary of center zone (% of width) |
| `HOLD_MS` | `75` | Sustained steering duration (ms) |

### Adjust Parameters

```python
from agent import Agent

# Override defaults
Agent.GREEN_R_LOW = 100
Agent.GREEN_G_LOW = 85
Agent.GREEN_G_HIGH = 75
Agent.GREEN_B_LOW = 75
Agent.CENTER_LEFT_PCT = 0.30
Agent.CENTER_RIGHT_PCT = 0.70
Agent.HOLD_MS = 85
```

## 📊 Project Structure

```
Generalist-Gaming-Agent/
├── agent.py              # Tuned green-line detection agent
├── kaggle_offline.py     # 32-game competition runner
├── parameter_sweep.py    # Parameter optimization framework
├── quick_compare.py      # Old vs New config comparison
├── test_agent_loop.py    # 300-step simulation validation
├── benchmark_configs.py  # Parameter optimization framework
├── tsne_visualization.py # Parameter space structure analysis
├── run_gga.py            # Runner launch script (patched Windows)
├── .gitignore           # Git exclusions
└── README.md            # This file
```

## ⚠️ Known Limitations

- **Simulation cap**: All agent configs capped at 59.6s in simulation
- **Real frames needed**: WSL2 + VcXsrv required for actual game frames
- **Windows display**: Requires GGA_HEADLESS=1 environment variable
- **32-game time limit**: Each game has 60s decision points

## 🚧 Next Steps Toward 781s

1. **Setup WSL2 + VcXsrv** - Enable real JPEG frames from GGA game runner
2. **Run agent with real frames** - Measure actual survival times
3. **Iterate parameters** - Tune green thresholds, center zone, hold_ms
4. **Full Kaggle offline** - Generate submission-ready output

## 🛠️ Development

### Add New Parameter Sweep

```python
from parameter_sweep import run_sweep
results = run_sweep(configs, games=5)
```

### Run t-SNE Visualization

```powershell
python tsne_visualization.py
# Output: d:/tmp/agent_performance_tsne.png
```

## 📄 License

This project is for the Generalist Gaming Agent competition. 
See individual files for specific licensing.

## 🙏 Acknowledgments

- GGA competition framework
- PIL for image processing
- Playwright for Chromium control
- Kaggle offline competition format