# scenarios.json — schema end-to-end multi-actor (feedback 21/12/2026)

> **Khác `flows/*.json` HongDT**: file này mô tả **scenario end-to-end đi qua nhiều actor**, không phải single-actor use-case. 1 scenario = 1 Business.

## Khi nào dùng
- Vẽ **O1 overview**: tổng quan 5 actor × N scenario → 5 sequence PNG
- Vẽ **O4 BUSINESS_FLOW.html monolithic tabs**: mỗi scenario = 1 tab

## File location
`<ver>/_internal/scenarios.json`

## Schema

```json
{
  "project": "tokiwagi",
  "actors": [
    {"id": "guest",    "label_vi": "Khách đi tham quan",   "label_ja": "観光客"},
    {"id": "staff",    "label_vi": "Nhân viên quầy",        "label_ja": "受付スタッフ"},
    {"id": "tenant",   "label_vi": "Quản trị cơ sở",        "label_ja": "施設管理者"},
    {"id": "center",   "label_vi": "Quản trị trung tâm",    "label_ja": "中央管理者"},
    {"id": "system",   "label_vi": "Hệ thống",              "label_ja": "システム"},
    {"id": "external", "label_vi": "Dịch vụ ngoài (GMO/LINE/Smaregi)", "label_ja": "外部サービス"}
  ],
  "scenarios": [
    {
      "id": "SC-A-dang-ky",
      "title_vi": "Đăng ký tài khoản (end-to-end)",
      "title_ja": "アカウント登録（エンドツーエンド）",
      "business_group": "A",
      "main_actor": "guest",
      "participants": ["guest", "system", "external"],
      "messages": [
        {"from": "guest",    "to": "system",   "label_vi": "Nhập form đăng ký (email, mật khẩu, họ tên)",
                                                 "label_ja": "登録フォーム送信",
                                                 "ref": "src/pages/api/auth/signup.ts#L30"},
        {"from": "system",   "to": "external", "label_vi": "Gửi email xác thực qua AWS SES",
                                                 "label_ja": "確認メール送信 (AWS SES)",
                                                 "ref": "src/pages/api/auth/signup.ts#L85"},
        {"from": "external", "to": "guest",    "label_vi": "Khách nhận email có link verify",
                                                 "label_ja": "確認メール受信",
                                                 "variant": "return"},
        {"from": "guest",    "to": "system",   "label_vi": "Khách bấm link verify",
                                                 "label_ja": "確認リンクをクリック",
                                                 "ref": "src/pages/api/auth/verify/[token].ts#L1"},
        {"from": "system",   "to": "guest",    "label_vi": "Kích hoạt TK + chuyển về trang chủ đã đăng nhập",
                                                 "label_ja": "アカウント有効化・ログイン完了",
                                                 "variant": "return"}
      ],
      "exceptions": [
        {"at_message": 1, "kind": "duplicate",
         "trigger_vi": "Email đã tồn tại",
         "handler_vi": "Hệ thống báo 'Email đã có tài khoản' + gợi ý đăng nhập hoặc quên mật khẩu",
         "ref": "src/pages/api/auth/signup.ts#L60"},
        {"at_message": 3, "kind": "timeout",
         "trigger_vi": "Link verify quá hạn (24h)",
         "handler_vi": "Hệ thống báo 'Link hết hạn' + nút gửi lại email",
         "ref": "src/pages/api/auth/resend-verification-email.ts#L1"}
      ]
    }
  ]
}
```

## Quy tắc viết (BẮT BUỘC)

### 1. 1 scenario = 1 Business end-to-end
- **Đi qua nhiều actor** nếu nghiệp vụ thật sự cần. Đăng ký email chỉ có `guest + system + external` (SES) là OK — không ép phải có admin.
- **KHÔNG tách** phần đăng ký thành 2 scenario riêng (nhập form / verify email) chỉ vì 2 API handler khác nhau.
- **GỘP** hoàn chỉnh từ start → end người dùng thấy kết thúc.

### 2. Participants theo actor thực sự xuất hiện
- Nếu scenario chỉ guest + system → chỉ list 2 participants đó.
- Scenario có admin duyệt → thêm `tenant` hoặc `center`.
- Scenario có service bên ngoài (GMO, SES, LINE, Smaregi) → thêm `external`.

### 3. Messages = chuyển tay actor → actor
- `from` + `to` phải là actor id trong `participants[]`.
- `label_vi` / `label_ja` ≤ 50 ký tự (dài hơn sẽ wrap trong PNG).
- `ref` = `<relative_path>#L<line>` tới code chứng minh.
- `variant` (optional): `"default"` | `"emphasis"` | `"return"` | `"dashed"` (Archify sequence variants).

### 4. Exceptions bind vào message index
- `at_message`: 0-based index trong `messages[]`.
- `kind`: `"error"` | `"permission"` | `"data"` | `"duplicate"` | `"timeout"` | `"external"` | `"cancel"`.
- `trigger_vi` + `handler_vi`: ngắn, câu người dùng hiểu.

### 5. Số scenario target: 5–12 cho 1 hệ thống trung bình
- Quá ít (< 5): chưa phủ hết business.
- Quá nhiều (> 12): có scenario nhỏ không cần vẽ riêng — gộp vào scenario lớn.

## Mẫu đầy đủ cho tokiwagi
Xem `scenarios-tokiwagi-example.json` trong cùng folder.
