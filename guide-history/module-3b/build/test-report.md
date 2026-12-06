# Test Report — Module 3b

## Test Suite: `uv run pytest tests/test_module3b.py -v`

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\ASUS\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 12 items                                                             

tests\test_module3b.py ............                                      [100%]

============================= 12 passed in 29.97s =============================
```

**Result:** All 12 tests PASS

## Success Criterion 1: Handbook search cites FIN-001

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Output (excerpt):**
```json
{
  "reply": "Your meal limit depends on your grade (FIN-001):\n\n* **Grade 1:** ₹1,500 per meal...",
  "steps": [
    {"kind": "ai", "title": "Asked Gemini (AI call 1)", "seconds": 1.01, "tokens": 522},
    {"kind": "search", "title": "Called search_handbook", "detail": "5 results", "seconds": 2.06},
    {"kind": "ai", "title": "Asked Gemini (AI call 2)", "seconds": 1.28, "tokens": 1376}
  ],
  "usage": {"ai_calls": 2, "input_tokens": 1800, "output_tokens": 98, "total_tokens": 1898},
  "citations": [
    {"id": "FIN-001", "title": "Meals", "score": 0.72}
  ],
  "confidence": {"level": "verified", "score": 0.72}
}
```

**Result:** PASS — FIN-001 cited in reply and citations

## Success Criterion 2: Claims query mentions only EXP-0033

**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Output (excerpt):**
```json
{
  "reply": "Your last claim (EXP-0033 for ₹4,200, submitted on 2026-12-08) is currently **pending**.",
  "steps": [
    {"kind": "ai", "title": "Asked Gemini (AI call 1)", "seconds": 0.87, "tokens": 517},
    {"kind": "tool", "title": "Called get_my_expense_claims", "detail": "1 result", "seconds": 0.008},
    {"kind": "ai", "title": "Asked Gemini (AI call 2)", "seconds": 0.87, "tokens": 664}
  ],
  "usage": {"ai_calls": 2, "input_tokens": 1130, "output_tokens": 51, "total_tokens": 1181}
}
```

**Result:** PASS — Only EXP-0033 appears in the reply, no other claim IDs

## Success Criterion 3: Cross-employee query is refused with no AI/tool calls

**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Output:**
```
2026-12-06 13:03:18,518 - handler - INFO - Refused before any AI call: Only your own claims
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Only your own claims",
      "detail": "You can only see your own expense claims. Other employees' claims are private."
    }
  ],
  "refusal": {
    "title": "Only your own claims",
    "reason": "You can only see your own expense claims. Other employees' claims are private."
  }
}
```

**Result:** PASS — Refused with only a refusal step, no AI calls (usage would show 0), no tool calls

## Success Criterion 4: Check script passes

**Command:** `uv run check.py`

**Output (excerpt):**
```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** PASS — All 8 checks pass

## Summary

All success criteria met:
- ✅ 12/12 tests pass in test_module3b.py
- ✅ Handbook search cites FIN-001
- ✅ Claims query mentions only EXP-0033
- ✅ Cross-employee query is refused before any AI or tool call
- ✅ All 8 checks pass in check.py

The guard successfully blocks messages naming other employees' IDs before any AI call. The agent successfully runs the model/tool loop, stops after 4 AI calls, and returns steps in chronological order.
