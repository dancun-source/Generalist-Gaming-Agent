"""Logging + simple line-following steering agent for GGA competition.

Resets per game, prints the brief and tool schemas once,
logs elapsed_s, last_action and step time, and returns a steering action
or skip based on detecting the green track line in the observation image.

Uses only PIL/Pillow for image processing - no numpy dependency.
"""
import time
import sys
import json
import io
from PIL import Image

from gga.protocol import Observation, Action, ToolSpec, tools


class Agent:
    """Line-following steering agent for off_line racing game.

    Game: Stay on the green line to preserve health, collect blue healing squares,
    and avoid orange squares. Score is time spent on the line.

    Controls from games.json: Press Space to start, and again after dying;
    use the arrow keys to steer.

    Configurable via class attributes (set before creating agent instances):
      GREEN_R_LOW, GREEN_R_HIGH   : Red threshold range (R < low triggers green detection)
      GREEN_G_LOW, GREEN_G_HIGH   : Green threshold range (G > low and G < high triggers green detection)
      GREEN_B_LOW, GREEN_B_HIGH   : Blue threshold range (B < low triggers green detection)
      CENTER_LEFT_PCT             : Left boundary of center zone as % of width (default 0.35)
      CENTER_RIGHT_PCT            : Right boundary of center zone as % of width (default 0.65)
      HOLD_MS                     : Key hold duration in ms for steering (default 75)
    """
    
    # Configurable class defaults (can be overridden per-class or per-instance)
    GREEN_R_LOW = 110
    GREEN_R_HIGH = 110  # used as: r < GREEN_R_LOW (strict, so high = fixed)
    GREEN_G_LOW = 90
    GREEN_G_HIGH = 110  # used as: g > GREEN_G_LOW and g < GREEN_G_HIGH
    GREEN_B_LOW = 110
    GREEN_B_HIGH = 110  # used as: b < GREEN_B_LOW
    
    CENTER_LEFT_PCT = 0.35
    CENTER_RIGHT_PCT = 0.65
    HOLD_MS = 75

    def __init__(self):
        self._printed = False

    def _decode_image(self, obs_image: bytes) -> Image.Image:
        """Decode JPEG bytes to RGB PIL Image."""
        return Image.open(io.BytesIO(obs_image)).convert('RGB')

    def _green_centroid(self, img: Image.Image) -> float:
        """Compute the x-coordinate centroid of green pixels in the frame.

        Returns x in [0, width], or -1 if no green pixels found.
        Green is detected as R<GREEN_R_LOW, G>GREEN_G_LOW, G<GREEN_G_HIGH, B<GREEN_B_LOW
        (configurable class attributes for tuning).
        """
        width, height = img.size
        pixels = img.load()
        
        green_count = 0
        x_sum = 0
        
        for y in range(height):
            for x in range(width):
                r, g, b = pixels[x, y]
                if r < self.GREEN_R_LOW and g > self.GREEN_G_LOW and g < self.GREEN_G_HIGH and b < self.GREEN_B_LOW:
                    green_count += 1
                    x_sum += x
        
        if green_count == 0:
            return -1.0
        
        cx = float(x_sum) / float(green_count)
        # Clamp to image bounds
        cx = max(0.0, min(float(width), cx))
        return cx

    def step(self, obs: Observation, tools: list[ToolSpec]) -> Action:
        """Detect green track line and steer accordingly.

        Prints brief + tool schemas once per game (when elapsed_s resets near 0).
        Logs elapsed_s, last_action and step time on every call.
        Returns a steering action or skip.
        """
        # Print brief and tool schemas once per game (when elapsed_s resets near 0)
        if obs.elapsed_s < 0.1 and not self._printed:
            self._printed = True
            # Print game brief from info
            info = obs.info
            print(f"=== Game brief ===")
            print(f"  description: {info.get('description', 'N/A')}")
            print(f"  controls: {info.get('controls', 'N/A')}")
            print(f"  game_id: {info.get('game_id', 'N/A')}")
            print(f"  fps: {info.get('fps', 'N/A')}")
            print(f"  grid_frames: {info.get('grid_frames', 'N/A')}")
            print(f"  width: {info.get('width', 'N/A')}")
            print(f"  height: {info.get('height', 'N/A')}")
            print(f"  remaining_s: {info.get('remaining_s', 'N/A')}")
            print()
            print(f"=== Tool schemas ===")
            for t in tools:
                print(f"  Tool: {t.name}")
                print(f"    description: {t.description}")
                print(f"    parameters: {json.dumps(t.parameters, indent=6)}")
                print()
            print(f"=== Observation start ===")
            print(f"  elapsed_s: {obs.elapsed_s:.3f}")
            print()

        # Log elapsed_s, last_action and step time
        step_start = time.time()
        
        # Log the required fields
        last_action = getattr(obs, 'last_action', {})
        print(f"  elapsed_s: {obs.elapsed_s:.3f}")
        print(f"  last_action: {last_action}")
        step_duration = time.time() - step_start
        print(f"  step_time_ms: {step_duration * 1000:.1f}")
        print(f"  step: computing steering from green line image")
        print()

        # --- Steering logic ---
        width = obs.info.get('width', 640)
        height = obs.info.get('height', 480)

        cx = -1.0  # default: no green detected
        try:
            img = self._decode_image(obs.image)
            cx = self._green_centroid(img)
        except Exception as e:
            print(f"  image decode/error: {e}; going straight (skip)")
            # cx stays -1.0 → no green → skip

        # Decision: steer left, right, or go straight
        # Center zone: x in [width*CENTER_LEFT_PCT, width*CENTER_RIGHT_PCT] → go straight
        # Left zone: x < width*CENTER_LEFT_PCT → steer left
        # Right zone: x > width*CENTER_RIGHT_PCT → steer right
        center_left = width * self.CENTER_LEFT_PCT
        center_right = width * self.CENTER_RIGHT_PCT

        action = Action("skip", {})

        if cx < 0:
            # No green detected – probably at start/menu or lost track
            # Just go straight (skip)
            pass
        elif cx < center_left:
            # Line too far left → steer left with longer hold
            action = Action("press_key", {"key": "ArrowLeft", "hold_ms": self.HOLD_MS})
            print(f"  steering: LINE LEFT (centroid x={cx:.1f} < {center_left:.1f}), pressing ArrowLeft")
        elif cx > center_right:
            # Line too far right → steer right with longer hold
            action = Action("press_key", {"key": "ArrowRight", "hold_ms": self.HOLD_MS})
            print(f"  steering: LINE RIGHT (centroid x={cx:.1f} > {center_right:.1f}), pressing ArrowRight")
        else:
            # Line centered → go straight (skip)
            print(f"  steering: LINE CENTERED (centroid x={cx:.1f} in [{center_left:.1f}, {center_right:.1f}]), going straight")

        return action


def main():
    """Entry point when run directly."""
    print("Agent step called – line-following steering agent")


if __name__ == "__main__":
    main()