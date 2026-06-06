import xml.etree.ElementTree as ET
import subprocess
import os
import re

base_argos = "lab_activity_3/test-subs.argos"
tree = ET.parse(base_argos)
root = tree.getroot()

# Remove visualization
vis = root.find("visualization")
if vis is not None:
    root.remove(vis)

# Set experiment length
exp = root.find("framework/experiment")
exp.set("length", "2000")

def set_noise(level):
    for node in root.findall(".//actuators/*") + root.findall(".//sensors/*"):
        if "noise_level" in node.attrib:
            node.set("noise_level", str(level))

def set_robots(num):
    for dist in root.findall(".//distribute"):
        if dist.find(".//foot-bot") is not None:
            entity = dist.find("entity")
            entity.set("quantity", str(num))

experiments = [
    ("lab_activity_3/test_no_noise.argos", 0.0, 1),
    ("lab_activity_3/test_noise.argos", 0.02, 1),
    ("lab_activity_3/test_multi.argos", 0.02, 10)
]

with open("lab_activity_3/results.txt", "w") as f_out:
    for filename, noise, robots in experiments:
        set_noise(noise)
        set_robots(robots)
        tree.write(filename)
        
        print(f"Running {filename}...")
        res = subprocess.run(["distrobox", "enter", "argos-env", "--", "argos3", "-c", filename], capture_output=True, text=True)
        
        matches = re.findall(r"\[PERF_METRIC\].*", res.stdout)
        f_out.write(f"--- {filename} ---\n")
        if matches:
            for m in matches:
                f_out.write(m + "\n")
        else:
            f_out.write("No metrics found.\n")
            f_out.write(res.stderr[-500:] + "\n")

print("Done.")
