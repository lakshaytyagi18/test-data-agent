# Test Data Generator Agent

An AI agent that generates realistic test data, checks every record against
strict rules, and feeds errors back to the model so it corrects itself.
Built with Python, the Gemini API (through the OpenAI SDK), Pydantic and Streamlit.

## Problem
Testing needs both valid and invalid data, and LLMs sometimes return records
that break the rules. This agent never trusts the model: it validates every
record and retries with the exact errors until the data is clean.

## How it works
1. The model generates N customer records as JSON.
2. Pydantic validates each record: age 18-90, 10-digit phone starting 6-9,
   valid email, name present, status one of Pending / In Progress / Ready.
3. Any failures are sent back to the model to fix, up to 3 attempts.
4. A second script generates deliberately invalid records and confirms each
   one really fails validation before keeping it.
5. API errors (503, rate limits) are retried with waiting instead of crashing.

## Files
- agent.py: generation, validation and retry loop
- negative.py: negative test data with a self-check
- report.py: summary of both datasets
- app.py: Streamlit demo page

## Run it
    pip install -r requirements.txt
    # create a .env file with GEMINI_API_KEY and GEMINI_MODEL
    python agent.py 10
    python negative.py 8
    python report.py
    python -m streamlit run app.py

## Results (one run)
- Valid records generated and passing validation: 10 of 10
- Invalid records confirmed by the validator: 8 of 8
- Rules covered by negative cases: age range, phone length, phone prefix,
  email format, empty name, invalid status

## What went wrong and what I fixed
- The first model I tried returned repeated 503 errors, so I switched to a
  lighter model and moved the model name into a setting.
- API calls can fail at any time, so I added retry with waiting.
- The model can mislabel a record as invalid, so negative cases are checked by
  the validator before they are kept.

## Known limits
- Generated phone numbers look patterned, so the prompt needs tightening for
  more varied data.
- The schema is fixed to a customer table. Making it configurable is next.

## Next
A RAG assistant over service-centre documents with LangChain.
