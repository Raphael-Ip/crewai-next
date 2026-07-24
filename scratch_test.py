from crewai import LLM
import os
os.environ["OPENAI_API_KEY"] = open(r"C:\Users\slig_ma\AppData\Local\hermes\auth.json").read().split("agent_key\": \"")[1].split("\"")[0]
m = "stepfun/step-3.7-flash:free"
llm = LLM(model=m, api_base="https://inference-api.nousresearch.com/v1", api_key=os.environ["OPENAI_API_KEY"])
print("LLM created")
