import os
import shutil
import random
import subprocess

target = "./FileOpener"

def generate_test_cases(seed_path="../simple.txt", out_dir="testcases"):
    os.makedirs(out_dir, exist_ok=True)

    with open(seed_path, "rb") as fh:
        seed = fh.read()

    cases = {
        "tc1_invalid_utf8.txt": seed + b"\xff\xfe\xfd" * 100,   # not valid UTF-8
        "tc2_empty.txt":        b"",                            # empty file
        "tc3_huge.txt":         seed * 5000,                    # 13 MB
        "tc4_nulls.txt":        seed + b"\x00" * 1000,          # NULL bytes
        "tc5_binary.txt":       bytes(range(256)) * 100,        # all byte values
    }
    
    paths = []
    for name, data in cases.items():
        path = os.path.join(out_dir, name)
        with open(path, "wb") as fh:
            fh.write(data)
        paths.append(path)
        print(f"[+] wrote {path} ({len(data)} bytes)")
    return paths

def run_and_test(input_path):
    try:
        result = subprocess.run([target, input_path], capture_output=True, timeout=15)
    except subprocess.TimeoutExpired:
        return ("Hang", "no exit within 15s")

    stderr = result.stderr.decode("utf-8", errors="replace")

    if result.returncode < 0:
        return ("Crash", f"Killed by signal {-result.returncode}")
    if "Traceback (most recent call last)" in stderr:
        return ("Crash", stderr.strip().splitlines()[-1])
    return ("Ok", f"exit {result.returncode}")    

def main():
    paths = generate_test_cases()        
    paths.append("/dev/zero")            

    os.makedirs("crashes", exist_ok=True)
    print("\nfuzzing...")
    with open("crashes/report.txt", "w") as log:
        for path in paths:
            verdict, reason = run_and_test(path)
            line = f"{verdict:6} {path}  ->  {reason}"
            print(line)
            log.write(line + "\n")
            if verdict == "Crash" and os.path.isfile(path):
                shutil.copy(path, "crashes/")

if __name__ == "__main__":
    main()
