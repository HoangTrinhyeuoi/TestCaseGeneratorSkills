# Đặc Tả Skill: testcase-generator

## 1. Mục tiêu
Định nghĩa quy trình chuẩn để sinh test case có cấu trúc từ test point, kiểm tra chất lượng/định dạng và xuất kết quả phục vụ thực thi QA.

## 2. Phạm vi
Trong phạm vi:
- Sinh file test case theo từng test point.
- Kiểm tra định dạng và tính nhất quán của test case.
- Phát hiện test case trùng lặp.
- Xuất dữ liệu test case ra Excel.
- Hỗ trợ chạy một lệnh duy nhất cho validate + export.

Ngoài phạm vi:
- Thực thi test trên ứng dụng/hệ thống.
- Quản lý vòng đời trạng thái chạy test (pass/fail).
- Tích hợp trực tiếp với nền tảng quản lý test.

## 3. Người dùng và vai trò
- QA Engineer: chuẩn bị kế hoạch, review test case sinh ra, xuất deliverable.
- AI Agent: sinh nội dung testcase markdown theo quy tắc.
- Reviewer/Lead: kiểm tra mức độ đầy đủ và chất lượng.

## 4. Đầu vào
File đầu vào bắt buộc:
- test-case/plan.md
- clarified-requirements/index.md
- CLAUDE.md

Yêu cầu chất lượng đầu vào:
- Cấu trúc ITEM/POINT rõ ràng.
- Có risk level và test focus cho từng point khi có thể.
- Quy tắc nghiệp vụ và ràng buộc cụ thể.

## 5. Đầu ra
Đầu ra chính:
- test-case/{ITEM}/{POINT}.md
- test-case/all_cases.md (đầu ra merge tuỳ chọn)
- test-case/export_YYYYMMDD_HHMMSS.xlsx (mặc định xuất có timestamp)

## 6. Hợp đồng nội dung test case
Mỗi block test case phải tuân theo hợp đồng sau:

- Header: ## [P1..P5] Title
- Nhãn âm tính tuỳ chọn: [Negative]
- Các trường bắt buộc:
  - [Test Type]
  - [Precondition]
  - [Test Steps]
  - [Expected Results]

Quy tắc:
- Tiêu đề phải bắt đầu bằng: Validate
- Đánh số bước bắt đầu từ 1 và liên tiếp.
- Đánh số expected result bắt đầu từ 1 và liên tiếp.
- Số chỉ mục bước phải bằng số chỉ mục expected result.
- Chỉ dùng dữ liệu test cụ thể; placeholder như {username} bị từ chối.
- Test Type phải thuộc một trong các giá trị:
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

## 7. Quy trình
### 7.1 Quy trình soạn test case
1. Cập nhật file đầu vào plan và requirements.
2. Sinh testcase markdown theo từng POINT.
3. Validate từng file trong quá trình soạn.
4. Chạy validate toàn cục + kiểm tra trùng lặp.
5. Export ra Excel.

### 7.2 Quy trình một lệnh
Lệnh:
- c:/python313/python.exe .claude/skills/testcase-generator/scripts/run_all.py

Hành vi:
1. Thực thi validate toàn cục kèm duplicate check.
2. Nếu validate pass thì thực thi export Excel.
3. Mặc định tạo file Excel có timestamp.

## 8. Giao diện CLI
Validate một file:
- c:/python313/python.exe .claude/skills/testcase-generator/scripts/validate.py --single "test-case/{ITEM}/{POINT}.md"

Validate toàn cục + duplicates:
- c:/python313/python.exe .claude/skills/testcase-generator/scripts/validate.py test-case/ --check-duplicates

Export Excel (mặc định có timestamp):
- c:/python313/python.exe .claude/skills/testcase-generator/scripts/to_excel.py test-case/ -o test-case/export.xlsx

Export Excel đầu ra cố định (ghi đè):
- c:/python313/python.exe .claude/skills/testcase-generator/scripts/to_excel.py test-case/ -o test-case/export.xlsx --fixed-output

Chạy toàn bộ:
- c:/python313/python.exe .claude/skills/testcase-generator/scripts/run_all.py

## 9. Kiểm tra và xử lý lỗi
Khi validate thất bại:
- Exit code: khác 0.
- Output bắt đầu bằng: VALIDATION_FAILED.
- Chi tiết lỗi bao gồm file và nguyên nhân.

Các lỗi validate thường gặp:
- Thiếu trường bắt buộc.
- Test type không hợp lệ.
- Đánh số không liên tiếp.
- Số lượng Step/Expected không khớp.
- Dùng placeholder.
- Chữ ký testcase trùng lặp.

Khi export thất bại:
- Exit code khác 0.
- Thông báo lỗi chỉ ra thiếu dependency hoặc lỗi input.

## 10. Yêu cầu phi chức năng
- Parse xác định (deterministic) cho markdown contract được hỗ trợ.
- Thông báo lỗi dễ đọc với con người.
- Thực thi nhanh cho bộ test case nhỏ và trung bình.
- Chế độ export mặc định an toàn, tránh ghi đè kết quả cũ.

## 11. Tiêu chí nghiệm thu
Skill được nghiệm thu khi:
1. Với đầu vào hợp lệ, validate toàn cục trả về VALIDATION_OK.
2. Duplicate check không báo xung đột với dữ liệu duy nhất.
3. Export tạo file .xlsx hợp lệ với cột và số dòng đúng kỳ vọng.
4. Quy trình một lệnh hoàn tất validate và export thành công.
5. Nội dung testcase không hợp lệ bị từ chối với chẩn đoán rõ ràng.

## 12. Ánh xạ triển khai hiện tại
- Định nghĩa skill: .claude/skills/testcase-generator/SKILL.md
- Validator: .claude/skills/testcase-generator/scripts/validate.py
- Exporter: .claude/skills/testcase-generator/scripts/to_excel.py
- One-command runner: .claude/skills/testcase-generator/scripts/run_all.py
- Tài liệu hướng dẫn người dùng: README.md
