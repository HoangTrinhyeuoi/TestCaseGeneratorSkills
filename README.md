# Testcase Generator Workspace Guide

Workspace này dùng để sinh test case có cấu trúc từ test points.

## 1. Cấu trúc thư mục

```text
.
├─ .claude/skills/testcase-generator/
│  ├─ SKILL.md
│  └─ scripts/
│     ├─ validate.py
│     └─ to_excel.py
├─ clarified-requirements/
│  └─ index.md
├─ test-case/
│  ├─ plan.md
│  ├─ all_cases.md
│  └─ {ITEM}/
│     └─ {POINT}.md
└─ CLAUDE.md
```

## 2. Đầu vào bắt buộc

1. `test-case/plan.md`: Danh sách ITEM/POINT, risk level, test focus.
2. `clarified-requirements/index.md`: Yêu cầu đã làm rõ.
3. `CLAUDE.md`: Business context và quality requirements.

## 2.1 Flow tổng thể

```mermaid
flowchart TD
   A[Update plan.md and requirements] --> B[Generate testcase files per POINT]
   B --> C[Validate single file optional]
   C --> D[Global validate and duplicate check]
   D --> E[Export to Excel]
   E --> F[Output timestamped export file]

   G[One command run_all.py] --> D
   G --> E
```

## 3. Định dạng file test case

Mỗi POINT tạo 1 file: `test-case/{ITEM}/{POINT}.md`

Mẫu hợp lệ:

```md
## [P1] Validate successful login with valid username and password
[Test Type] Functional
[Precondition] User test_user123 is registered with password Test1234
[Test Steps] 1. Open the login page. 2. Enter username test_user123. 3. Enter password Test1234. 4. Click the Login button
[Expected Results] 1. Login page loads normally. 2. Username input shows test_user123. 3. Password field accepts input. 4. Browser redirects to /home and top bar shows 'Welcome, test_user123'

## [P3][Negative] Validate login failure when username is empty
[Test Type] Functional
[Precondition] User is on the login page
[Test Steps] 1. Leave the username field empty. 2. Enter password Test1234. 3. Click the Login button
[Expected Results] 1. Username field is marked invalid. 2. Password input remains unchanged. 3. Page stays on login and displays 'Username cannot be empty'
```

## 4. Quy tắc validate

1. Title bắt đầu bằng `Validate`.
2. Priority hợp lệ: `P1` đến `P5`.
3. Marker âm tính: `[Negative]` (tuỳ chọn).
4. Test type phải thuộc danh sách cho phép:
   - Functional, Compatibility, Usability, Performance, Stability, Security,
     Reliability, Effect (AI/Resource), Effect (Hardware Device),
     Maintainability, Portability, Tracking.
5. `Test Steps` và `Expected Results`:
   - Đánh số từ 1, liên tiếp.
   - Số lượng bước và expected phải bằng nhau.
6. Không dùng placeholder như `{username}`, `{password}`.

## 5. Chạy script

Di chuyển về root workspace trước:

```powershell
Set-Location "c:\Users\Admin\OneDrive\Tài liệu\Kaopiz_AI_Club"
```

### 5.0 Chạy tất cả bằng 1 lệnh

```powershell
c:/python313/python.exe .claude/skills/testcase-generator/scripts/run_all.py
```

Lệnh này sẽ:

1. Validate toàn bộ test case + check duplicates.
2. Export Excel (mặc định tạo file mới theo timestamp).

Tuỳ chọn:

```powershell
# Chỉ định thư mục test case và tên file output gốc
c:/python313/python.exe .claude/skills/testcase-generator/scripts/run_all.py --root test-case/ -o test-case/export.xlsx

# Ghi đè file output cố định
c:/python313/python.exe .claude/skills/testcase-generator/scripts/run_all.py --fixed-output
```

### 5.1 Validate 1 file

```powershell
c:/python313/python.exe .claude/skills/testcase-generator/scripts/validate.py --single "test-case/用户认证/用户名密码登录.md"
```

### 5.2 Validate toàn bộ + check trùng

```powershell
c:/python313/python.exe .claude/skills/testcase-generator/scripts/validate.py test-case/ --check-duplicates
```

### 5.3 Export Excel

```powershell
c:/python313/python.exe .claude/skills/testcase-generator/scripts/to_excel.py test-case/ -o test-case/export.xlsx
```

Mặc định mỗi lần chạy sẽ tạo file mới theo timestamp, ví dụ:

- `test-case/export_20260424_153210.xlsx`
- `test-case/export_20260424_153548.xlsx`

Nếu bạn muốn ghi đè đúng 1 file cố định, dùng thêm `--fixed-output`:

```powershell
c:/python313/python.exe .claude/skills/testcase-generator/scripts/to_excel.py test-case/ -o test-case/export.xlsx --fixed-output
```

## 6. Cách dùng gợi ý

1. Cập nhật `plan.md` và `index.md` theo module thực tế.
2. Tạo file test case cho từng POINT.
3. Chạy validate theo từng file trong quá trình viết.
4. Chạy global validate + duplicate check trước khi chốt.
5. Export Excel để gửi team QA/PM.

## 7. Lỗi thường gặp

1. `Missing required field`: thiếu một trong 4 field chính.
2. `Title must start with 'Validate'`: tiêu đề chưa đúng prefix.
3. `count mismatch`: số bước và expected không khớp.
4. `contains placeholder`: còn dùng dữ liệu dạng `{...}`.
5. `Invalid test type`: dùng sai enum test type.

## 8. Ghi chú

- Workspace hiện đã chuyển sang format tiếng Anh cho test case schema.
- Bạn vẫn có thể viết mô tả nghiệp vụ bằng tiếng Việt trong `plan.md` và `index.md` nếu cần.
