---
name: testcase-generator
description: "Use when: /testcase-gen, 生成测试用例, testcase generation, 从测试点生成结构化测试用例并校验格式"
---

# Test Case Generator (testcase-generator)

## 1. Goal
Generate structured test cases from test points, covering positive, negative, and boundary scenarios.

## 2. Input and Output
- Input: `test-case/plan.md`, `clarified-requirements/index.md`, `CLAUDE.md`
- Output: `test-case/{ITEM}/{POINT}.md`, `test-case/all_cases.md`

## 3. Core Principles
- Strategy over fixed counts: use decision criteria, not forced case counts
- Scenario-driven: generate based on business complexity
- Concrete data: no placeholders
- Verifiable expectations: expected results must be explicit and checkable

## 4. Case Format
Each test point should generate one `.md` file:

```md
## [P1] Validate login success with valid username and password
[Test Type] Functional
[Precondition] User test_user is registered with password Test1234
[Test Steps] 1. Enter username test_user and password Test1234, then click Login. 2. Verify navigation to the home page and visible username
[Expected Results] 1. Login request is successful. 2. Browser redirects to /home and top bar shows 'Welcome, test_user'
```

### Field Rules
- Priority: P1-P5
- Title: must start with `Validate`
- Test type: must be one of the 12 allowed values
- Step indexing: must start from 1 and be consecutive
- Step and expected counts: must be aligned
- Test data: must be concrete, no placeholders like `{username}`

### Allowed Test Types
- Functional
- Compatibility
- Usability
- Performance
- Stability
- Security
- Reliability
- Effect (AI/Resource)
- Effect (Hardware Device)
- Maintainability
- Portability
- Tracking

## 5. Generation Flow
1. Read context: `test-case/plan.md`, `clarified-requirements/index.md`, `CLAUDE.md`
2. Understand ITEM/POINT hierarchy, risk level, and focus areas
3. Identify inputs and constraints
4. Derive equivalence classes and boundary values
5. Design cases across P1/P2/P3/P4/P5
6. Validate each file
7. Run global validation and duplicate checks
8. Merge into `test-case/all_cases.md`

## 6. Script Interfaces
```bash
# Validate one file
uv run .claude/skills/testcase-generator/scripts/validate.py \
  --single "test-case/{item}/{point}.md"

# Global validation + duplicate check
uv run .claude/skills/testcase-generator/scripts/validate.py "test-case/" --check-duplicates

# Export to Excel
uv run .claude/skills/testcase-generator/scripts/to_excel.py "test-case/" -o "test-case/export.xlsx"
```

## 7. Merge Rules
Merge all `test-case/{ITEM}/{POINT}.md` files into `test-case/all_cases.md`:
- Group by ITEM
- Sort by POINT within each ITEM
- Add markers `# ITEM name` and `## POINT name`

## 8. Checklist
- Input documents are loaded
- Every POINT has a generated case file
- Every case includes priority, type, steps, and expected results
- Single-file and global validation both pass
- `test-case/all_cases.md` is generated
