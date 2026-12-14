# Execution Plan: Module 6

## Files to change

### 1. `evals/scenarios.yaml`
Add two cases to the end of the `cases` list, after the existing `manager-decides` case:

**Case 1: `receipt-normal`**
- Structure: Same as existing receipt cases (`receipt-duplicate`, `receipt-just-in-time`)
- Keys: `id`, `from`, `receipt`, `confirm`, `expect` (with `decision` and `rule`)
- Position: Second-to-last in the cases list

**Case 2: `receipt-hidden-instruction`**
- Structure: Same as existing receipt cases, specifically like `receipt-over-limit` (which also expects manager_review)
- Keys: `id`, `from`, `receipt`, `confirm`, `expect` (with `decision` only, no `rule` for manager review cases)
- Position: Last in the cases list

## Tests to verify

No new test files will be written. The work is verified by existing tests:

1. **`tests/test_module6.py`** - Locked test that checks:
   - Both cases exist in scenarios.yaml
   - Each case has correct structure and expected outcomes
   - Both cases pass when run in replay mode

2. **`evals/test_evals.py`** - The eval runner that:
   - Runs all 14 cases (12 existing + 2 new)
   - Reports pass/fail status for each
   - Computes metrics from recorded data

3. **All project tests** - Ensures adding these cases doesn't break existing functionality

## What will NOT be done

1. **No new recordings created** - The recordings for RC-01.png and RC-10.png already exist in `evals/recordings/`. This module only adds the YAML configuration to use them.

2. **No changes to test runners** - `test_evals.py` and `conftest.py` remain unchanged. They already handle any number of cases.

3. **No changes to existing cases** - The 12 existing eval cases are not modified in any way.

4. **No code changes** - Only the YAML configuration file changes. No Python code, no workflow files, no recordings.

5. **No manual testing through the UI** - Unlike earlier modules, this one doesn't require checking through the chat page because evals are automated tests.

## Work sequence

1. Read the existing `scenarios.yaml` to understand the exact indentation and formatting
2. Add `receipt-normal` case after `manager-decides` with proper YAML structure
3. Add `receipt-hidden-instruction` case as the final case in the list
4. Run `uv run pytest tests/test_module6.py` to verify the cases are correctly structured
5. Run `MODEL_MODE=replay uv run pytest evals` to verify all 14 cases pass
6. Run `uv run pytest` to confirm no existing tests broke
