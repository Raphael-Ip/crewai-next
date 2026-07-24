from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent / "src"))

from crews.pipelines import coding_crew

crew = coding_crew("Write EXACTLY the string PIPELINE_OK to C:/Users/slig_ma/crewai-next/test_pipeline.txt")
print("kickoff...")
result = crew.kickoff(inputs={"task": "Write EXACTLY the string PIPELINE_OK to C:/Users/slig_ma/crewai-next/test_pipeline.txt"})
print("RESULT:", str(result)[:200])
