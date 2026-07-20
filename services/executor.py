import subprocess, tempfile, sys

def run_python_code(code):
    with tempfile.NamedTemporaryFile(suffix=".py", delete=False) as f:
        f.write(code.encode())
        name = f.name

    try:
        result = subprocess.run(
            [sys.executable, name],
            capture_output=True, text=True, timeout=5
        )
        return result.stdout.strip(), result.stderr.strip()
    except Exception as e:
        return "", str(e)
