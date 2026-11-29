# COMPLIANCE — hai-nha-may-o-to-moi-hung-yen-da-nang
policy_version: youtube v1.0 / meta v3.0
checked_at: 2026-11-29T13:58:00Z
platforms: [facebook_reel, youtube_shorts]

GATE A (topic pick): GREEN   # A2 — kinh tế trung lập: doanh nghiệp đầu tư/khánh thành nhà máy + chính sách công nghiệp hỗ trợ đã ban hành; không drama, không hình sự, không chính trị/nhân sự
trending_signal: "nhà máy — vị trí 21/227 (index 20), 500+ (related: VietNamNet, VOV, Znews — đều về khánh thành nhà máy Omoda & Jaecoo tại Hưng Yên); có ở category=news cùng chủ đề (Dân Trí ff030a2e8663 — nhà máy ô tô Tân Thành Đô, Đà Nẵng)"
GATE B (content):   YELLOW-fixed   # B1: bỏ cụm 'so với cùng kỳ' trên hình (bài gốc chỉ ghi 'tăng 25,1%'); con số 270.000 xe/năm là phép cộng 120.000 + 150.000 công suất thiết kế đã công bố, ghi rõ phép cộng trên hình
GATE C (final):     PASS

decision: APPROVE
risk_level: GREEN
ai_disclosure_required: false        # giọng AI narrator chung (Vbee HN - Minh Quân); không ảnh AI; terminal/ticker/feed là đồ hoạ CSS
copyright_notes: "ảnh og:image bài Dân Trí (Hook — ghi 'Hình dự kiến nhà máy Tân Thành Đô · Ảnh: Dân Trí') và ảnh bài VietNamNet qua ?image= (act 2 — ghi 'Nhà máy tại Hưng Yên · Ảnh: VietNamNet'), không chỉnh sửa nội dung ảnh, không xoá watermark; nhạc nền Google Lyria tự sinh (lyria-recipe.py, recipe calm, negative-prompt vocals/percussion — Gemini xác nhận không có vocal); SFX bộ repo; video 100% tự dựng"
claims_verified:
  - "Sáng 29/11 khánh thành nhà máy ô tô Omoda & Jaecoo Việt Nam tại KCN Hưng Phú, Hưng Yên; liên doanh Geleximco – Chery (Trung Quốc) — VietNamNet 02e5d8d89650; đối chiếu tiêu đề VOV + Znews (related)"
  - "GĐ 1–2 (2025–2029): 319 triệu USD (~8.650 tỷ đồng), 120.000 xe/năm; diện tích hơn 380.000 m², 3 giai đoạn — VietNamNet; '120 nghìn xe/năm' khớp tiêu đề VietNamNet"
  - "Sau 2029 dự kiến 875 triệu USD, 200.000 xe/năm — VietNamNet (ghi 'dự kiến')"
  - "2 mẫu xe đầu tiên: động cơ điện + động cơ đốt trong phát điện — VietNamNet; Znews tiêu đề 'lắp ráp xe điện và REEV'"
  - "10 tháng đầu 2026 sản lượng ô tô SXLR trong nước ~468.000 xe, +25,1%; năm 2025 toàn thị trường ~604.000 xe — VietNamNet (số liệu nêu tại lễ khánh thành)"
  - "Phụ thuộc linh kiện nhập khẩu cao; Quyết định 929 của Thủ tướng: tỷ lệ nội địa hóa ngành 22–30% đến 2030 — VietNamNet"
  - "27/11 Tân Thành Đô khởi công khu liên hợp ô tô NewCity tại Đà Nẵng: 400 triệu USD, 150.000 xe/năm, xe đầu tiên dự kiến quý IV/2028, hướng tới nội địa hóa trên 60% — Dân Trí ff030a2e8663"
sensitive_flags: ["Không nêu tên cá nhân lãnh đạo/doanh nhân; số liệu ngành ghi 'theo số liệu nêu tại lễ khánh thành'", "Không quảng cáo/nêu tên mẫu xe; các mục tiêu tương lai ghi 'dự kiến' / 'mục tiêu'"]
vietnam_legal_flags: []
notes: "B6: tiêu đề = sự kiện (3 ngày, 2 nhà máy ô tô) + số liệu (120.000 / 150.000 xe/năm), không giật tít. B7: góc nhìn riêng = gộp 2 dự án trong 3 ngày (Hưng Yên khánh thành + Đà Nẵng khởi công) thành 1 dòng tin dạng ticker, bảng so sánh 2 dự án, đặt cạnh số liệu sản lượng toàn ngành và bài toán nội địa hóa (22–30% mục tiêu 2030 vs >60% mục tiêu dự án Đà Nẵng); style 3-ticker-tape khác video trước (2-chip-and-leaderboard). Verify: 67,3s (1080×1920, 30fps, h264 render --quality high --video-bitrate 10M, AAC 192k); silencedetect -40dB/0,6s: không có khoảng lặng; loudness -14,5 LUFS / TP -1,2 dBTP (loudnorm 2-pass + limiter, gốc -21,3); frame cuối reveal mỗi act: Hook ~1490, What ~1410, Facts ~1500, Data ~1435, Context ~1490, Impact ~1470, CTA chữ ký ~1475 (+ caption karaoke ~1540–1600); smash-cut act 4 + act 6 soát chuỗi 9 frame liên tiếp; transcript Gemini (gemini-3-flash-preview) khớp SCRIPT.md, MISMATCHES: none, GARBLED: none. Render lần 1 phát hiện đầu act 4 trống ~2–4s → số liệu đếm dần từ đầu act, render lại. Thumbnail t=3,5s (Hook vào xong ~2,7s): đủ logo + tên kênh + badge nguồn + tiêu đề + 2 tag. Voice: Vbee tài khoản GỐC (1 lỗi 502 tạm thời ở dòng 3, gọi lại thành công). BGM: Google Lyria (không cần fallback ElevenLabs). Bản đăng FB/YT: output/hai-nha-may-o-to-moi-hung-yen-da-nang-fb.mp4 (nén ~0,9 Mbps, cùng nội dung, 7,8 MB). Đăng: Facebook Reel post 122130678297451654 (video 29647524011552722, thumbnail code 200); YouTube DjMXlcqY4HA (gọi 1 lần, không timeout, ~147s; thumbnail tùy chỉnh 403 youtube.thumbnail — quyền kênh chưa mở, thử lại yt_set_thumbnail sau 90s vẫn 403)."
