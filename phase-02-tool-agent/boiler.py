from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def get_boiler_temp(boiler_id: str):
    db = {"B12": {"temp_c": 145}, "B13": {"temp_c": 182}}
    return db.get(boiler_id, {"temp_c": 0})

def trigger_cooldown(boiler_id: str):
    return {"status": f"Cooling started for {boiler_id}", "temp_will_drop": True}

# Map names to real functions
available_tools = {"get_boiler_temp": get_boiler_temp, "trigger_cooldown": trigger_cooldown}

tools = [
  {"type": "function", "function": {"name": "get_boiler_temp", "description": "Get boiler temperature in C", "parameters": {"type": "object", "properties": {"boiler_id": {"type": "string"}}, "required": ["boiler_id"]}}},
  {"type": "function", "function": {"name": "trigger_cooldown", "description": "Trigger cooling when temp > 170C", "parameters": {"type": "object", "properties": {"boiler_id": {"type": "string"}}, "required": ["boiler_id"]}}}
]

print("Asking Groq AI to check B13...\n")

response = client.chat.completions.create(
  model="openai/gpt-oss-20b",
  messages=[{"role": "user", "content": "Check boiler B13. If temp over 170C, trigger cooldown."}],
  tools=tools,
  tool_choice="auto"
)

msg = response.choices[0].message
print(f"LLM Thought: {msg.content}")
print(f"Tool Calls: {msg.tool_calls}")

# --- AGENT LOOP ---
messages = [
  {"role": "user", "content": "Check boiler B13. If temp over 170C, trigger cooldown."}
]

# First call
response = client.chat.completions.create(
  model="openai/gpt-oss-20b",
  messages=messages,
  tools=tools,
  tool_choice="auto"
)

msg = response.choices[0].message
print(f"LLM Thought: {msg.content}")
print(f"Tool Calls: {msg.tool_calls}")

messages.append(msg)

# Execute tools and loop
if msg.tool_calls:
  for tc in msg.tool_calls:
    func = available_tools[tc.function.name]
    args = __import__('json').loads(tc.function.arguments)
    result = func(**args)
    print(f"\nTool Result: {result}")

    # Send result back to AI
    messages.append({
      "role": "tool",
      "tool_call_id": tc.id,
      "name": tc.function.name,
      "content": str(result)
    })

  # Second thought - AI decides if it needs cooldown
  print("\n--- Asking AI what to do next... ---")
  second_response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=messages,
    tools=tools,
    tool_choice="auto"
  )

  msg2 = second_response.choices[0].message
  print(f"LLM Thought 2: {msg2.content}")
  print(f"Tool Calls 2: {msg2.tool_calls}")

  if msg2.tool_calls:
    for tc in msg2.tool_calls:
      func = available_tools[tc.function.name]
      args = __import__('json').loads(tc.function.arguments)
      result = func(**args)
      print(f"\nFINAL ACTION: {tc.function.name} -> {result}")
      print("\n✅ AGENT COMPLETED FULL CHAIN: Check temp -> Trigger cooldown")

