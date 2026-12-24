"""python3 jobs.py -> jobs.txt for every shot in shots.py"""
import re; s = open("shots.py").read(); exec(re.search(r"^CUTS = .*$", s, re.M).group(0)); exec(re.search(r"^NAMES = .*$", s, re.M).group(0)); assert len(CUTS) == len(NAMES)
open("jobs.txt", "w").write("".join(f"ink {n} 1080 1920 5\nenv {n} 648 1152 8\n" for n in NAMES)); print(len(NAMES), "shots")
