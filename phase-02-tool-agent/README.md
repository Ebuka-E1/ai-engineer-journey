# Boiler B13 Agent - Phase 2 Tool Calling

Autonomous agent that checks boiler temp and triggers cooldown if >170°C.

Built with plain Python + Groq API, no framework.

## How it works
User: "Check B13, if over 170C trigger cooldown"
- calls 'get_boiler_temp(B13)' - 182°C
- reasons 182 > 170 - calls 'trigger_cooldown(B13)'
- completes chain

## Run
'''bash
pip install groq python-dotenv
echo "GROQ_API_KEY=gsk_xxx" > .env
python boiler.py