import time, threading, traceback
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent / "src"))

from crews.pipelines import coding_crew, research_crew

def run(name, crew, prompt, out):
    t0 = time.time()
    try:
        print(f"[{name}] kickoff start")
        r = crew.kickoff(inputs={"task": prompt})
        print(f"[{name}] kickoff done in {time.time()-t0:.1f}s result_len={len(str(r))}")
    except Exception as e:
        print(f"[{name}] ERROR after {time.time()-t0:.1f}s: {e}")
        traceback.print_exc()

# NOTE: CrewAI Process.sequential is single-threaded by design.
# True parallel needs Process.parallel or manual threading + separate Crew instances.
# This test exposes the timeout we observed.
r1 = threading.Thread(target=run, args=(
    "coding",
    coding_crew("Write EXACTLY CONCURRENT_A to C:/Users/slig_ma/crewai-next/test_c.txt"),
    "Write EXACTLY CONCURRENT_A to C:/Users/slig_ma/crewai-next/test_c.txt",
    "test_c.txt"
))
r2 = threading.Thread(target=run, args=(
    "research",
    research_crew("Write EXACTLY CONCURRENT_B to C:/Users/slig_ma/crewai-next/test_r.txt"),
    "Write EXACTLY CONCURRENT_B to C:/Users/slig_ma/crewai-next/test_r.txt",
    "test_r.txt"
))

print("Starting both crews in parallel threads...")
r1.start()
r2.start()
r1.join(timeout=90)
r2.join(timeout=90)

# Check files
for p in ["test_c.txt", "test_r.txt"]:
    fp = Path(p)
    print(f"{p}: {'='+fp.read_text() if fp.exists() else 'MISSING'}")
