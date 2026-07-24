from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent / "src"))

from crews.pipelines import coding_crew, research_crew

crew1 = coding_crew("Write EXACTLY CONCURRENT_A to C:/Users/slig_ma/crewai-next/test_c.txt")
crew2 = research_crew("Write EXACTLY CONCURRENT_B to C:/Users/slig_ma/crewai-next/test_r.txt")

print("kickoff coding...")
r1 = crew1.kickoff(inputs={"task": "Write EXACTLY CONCURRENT_A to C:/Users/slig_ma/crewai-next/test_c.txt"})
print("kickoff research...")
r2 = crew2.kickoff(inputs={"task": "Write EXACTLY CONCURRENT_B to C:/Users/slig_ma/crewai-next/test_r.txt"})

print("C:", Path("test_c.txt").read_text() if Path("test_c.txt").exists() else "MISSING")
print("R:", Path("test_r.txt").read_text() if Path("test_r.txt").exists() else "MISSING")
