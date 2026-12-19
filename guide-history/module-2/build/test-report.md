# Test Report - Module 2

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** All 6 tests passed, 1 skipped (live test)

```
=============================== test session starts ================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Sahil\OneDrive\Desktop\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                                  collected 7 items                                                                   
tests\test_module2.py ......s                                                 [100%]
=========================== 6 passed, 1 skipped in 1.49s ===========================
```

**Coverage:**
- ✅ Handbook splits into 12 rules
- ✅ Each rule has id, title, text with correct boundaries
- ✅ Search returns closest passages best-first
- ✅ Scores are in [0, 1] range
- ✅ Only found rule IDs are kept
- ✅ Made-up rule IDs are filtered out

## Index Building

**Command:** `uv run build_index.py`

**Result:** Index built successfully with 12 rules

```
2026-12-18 16:29:37,472 - __main__ - INFO -   - Rules indexed: 12
```

## Real Questions via CLI

### Test 1: Valid question about meal limits

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ Reply cites FIN-001, citations list contains only FIN-001

```json
{
  "reply": "Your meal limit depends on your grade, which is set out in HR-017 (FIN-001):\n\n* Grade 1: ₹1,500\n* Grade 2: ₹2,000\n* Grade 3: ₹2,500",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

### Test 2: Made-up rule ID

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ No citations shown for FIN-099 (not in search results)

```json
{
  "reply": "The handbook passages provided do not contain rule FIN-099. Please ask the Finance team for assistance regarding this rule.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

Note: The `citations` field is absent, confirming FIN-099 was filtered out by `found_rule_ids()`.

## Code Quality Checks

**Command:** `uv run check.py`

**Result:** All 8 checks passed

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

## Summary

All requirements met:
1. ✅ Handbook splits into 12 passages, one per rule
2. ✅ Search finds closest passages by semantic similarity with scores [0, 1]
3. ✅ Citations show only rule IDs the search actually found
4. ✅ Made-up rule IDs like FIN-099 never appear as sources
5. ✅ All tests pass, index builds, CLI works, checks pass
