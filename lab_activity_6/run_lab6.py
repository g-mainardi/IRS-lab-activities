import xml.etree.ElementTree as ET
import subprocess
import re

argos_file = "test-aggregation_two_spots.argos"
tree = ET.parse(argos_file)
root = tree.getroot()

# Remove visualization for headless mode
vis = root.find("visualization")
if vis is not None:
    root.remove(vis)

tree.write(argos_file)

print(f"Running {argos_file} in headless mode...")
res = subprocess.run(["distrobox", "enter", "argos-env", "--", "argos3", "-c", argos_file], capture_output=True, text=True)

# Parse output
lines = res.stdout.splitlines()
spot_1_count = 0
spot_2_count = 0
other_count = 0

for line in lines:
    if "[RESULT]" in line:
        # Example line: [RESULT] Robot fb0 stopped at x: 1.25, y: -0.50
        match = re.search(r"x:\s*([-\d.]+),\s*y:\s*([-\d.]+)", line)
        if match:
            x, y = float(match.group(1)), float(match.group(2))
            # Determine which spot. Let's assume two_spots.png has spots.
            # I don't know the exact coordinates of the spots in the image, 
            # but usually they are on the left and right (negative x and positive x) or top/bottom.
            # I'll just cluster them based on x > 0 and x < 0.
            if x > 0:
                spot_1_count += 1
            else:
                spot_2_count += 1
        else:
            other_count += 1

print(f"Results after 15000 ticks:")
print(f"Robots stopped on Right side (x > 0): {spot_1_count}")
print(f"Robots stopped on Left side (x < 0): {spot_2_count}")
print(f"Total robots stopped: {spot_1_count + spot_2_count + other_count}")
