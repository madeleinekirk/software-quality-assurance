import os
import subprocess
from itertools import combinations
from allpairspy import AllPairs

target = "detr-main"

# modeling: each bandit flag is a factor with its values
factors = {
    "-a": ["file", "vuln"],
    "-l": ["-l", "-ll", "-lll"],
    "-i": ["-i", "-ii", "-iii"],
    "-f": ["csv", "custom", "html", "json", "screen", "txt", "xml", "yaml"],
}
values = list(factors.values())

total = 1
for v in values:
    total = total * len(v)

# sampling: allpairspy makes the t = 2 covering array
test_cases = [list(case) for case in AllPairs(values)]

print("Total configurations:", total)
print("Pairwise test cases:", len(test_cases))

# testing: run bandit once for every test case
os.makedirs("results", exist_ok=True)
summary = open("results/summary.txt", "w")
summary.write(f"Total configurations: {total}\n")
summary.write(f"Pairwise test cases: {len(test_cases)}\n")

for i, case in enumerate(test_cases, start=1):
    agg, sev, conf, fmt = case
    command = ["bandit", "-r", target, "-a", agg, sev, conf, "-f", fmt]
    result = subprocess.run(command, capture_output=True, text=True)

    # exit code 0 = no issues, 1 = issues found
    if result.returncode == 0:
        status = "no issues"
    elif result.returncode == 1:
        status = "issues found"
    else:
        status = "error"

    line = f"Test case {i}: {' '.join(command)} | exit code {result.returncode} ({status})"
    print(line)
    summary.write(line + "\n")

    # save the full bandit output for this test case
    ext = fmt if fmt in ["csv", "html", "json", "xml", "yaml"] else "txt"
    with open(f"results/test_case_{i}.{ext}", "w") as f:
        f.write(result.stdout + result.stderr)

# analyzing: check every pair of values shows up at least once
needed = 0
covered = 0
for x, y in combinations(range(len(values)), 2):
    for vx in values[x]:
        for vy in values[y]:
            needed += 1
            if any(case[x] == vx and case[y] == vy for case in test_cases):
                covered += 1

print(f"Pairs covered: {covered} of {needed}")
summary.write(f"Pairs covered: {covered} of {needed}\n")
summary.close()
