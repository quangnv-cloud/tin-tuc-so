# COMPLIANCE — mien-bac-30-do-giua-mua-dong-khong-khi-lanh-10-12
policy_version: youtube v1.0 / meta v3.0
checked_at: 2026-12-06T13:57:00Z
platforms: [facebook_reel, youtube_shorts]

GATE A (topic pick): GREEN — A2: thời tiết / khí hậu, đưa trung lập ở mức thông tin, dẫn Trung tâm Dự báo KTTV quốc gia + WMO, không khai thác thiệt hại. Các từ khoá trending đã loại: xổ số sxmb/xsmt/xổ số miền nam/số may mắn/tử vi/con giáp (cờ bạc – mê tín), bóng đá nước ngoài Man Utd–Coventry / Chelsea–Liverpool / Barcelona–Celta / Aston Villa / Bayern / PSG / U17 World Cup / Al Nassr… (không yếu tố VN), "đan thy" / "hồng vân" / "tuấn hưng" / "đám cưới con gái kim tử long" / "khả như" / "hoài linh" / "jacky liang" (đời tư người nổi tiếng), "phạm văn mách" / "đinh quang kiệt" / "cục điều tra liên bang" / "tội phạm" / "hack" (hình sự – cá nhân), "hun sen" / "kim jong un" / "mặt trận tổ quốc" / "sĩ quan" / "đại tá" / "tàu chở dầu" (Iran–Mỹ) / "triển lãm quốc phòng" / "hà nội bắn pháo hoa" (related = triển lãm quốc phòng) / "tên lửa" (chính trị – quân sự – đối ngoại), "giá btc" / "binance" / "forex factory" (tiền số – forex). Ứng viên A2 đã cân nhắc: "hà nội đấu với hải phòng" 2000+ (V-League, trận đang đá 19h15 — chưa có kết quả), HAGL 1000+ (trận 5/12), VinFuture 500+ (từ 4/12), "vùng áp thấp" 1000+ (5/12; kênh đã có video áp thấp Biển Đông). Chọn nắng nóng giữa mùa đông vì nhiều tín hiệu trending cùng chủ đề (mưa dông 1000+, mùa đông 500+, không khí lạnh) + có ở category=news của cả VnExpress, Dân Trí, Tuổi Trẻ trong ngày 5–6/12.
trending_signal: "mưa dông / vị trí 57/249 trong category=trend / 1000+ (related VietNamNet: 'Vì sao miền Bắc nắng oi như mùa hè giữa mùa đông'); kèm 'mùa đông' vị trí 65/249, 500+ và 'không khí lạnh' vị trí 216/249, 100+"
GATE B (content):   GREEN
GATE C (final):     PASS

decision: APPROVE
risk_level: GREEN
ai_disclosure_required: false
copyright_notes: "ảnh og:image VnExpress (Hồ Gươm ngày nắng) qua ?image=73d76cb9b393 dùng ở Hook, ghi 'Ảnh: VnExpress'; ảnh og:image Tuổi Trẻ (người che nắng) qua ?image=9b3bfab3a8c5 ở act 2, ghi 'Ảnh: Tuổi Trẻ'; ảnh og:image VnExpress (người mặc áo rét) qua ?image=47162a7bf6a6 ở act 3, ghi 'Ảnh: VnExpress'; không chỉnh sửa nội dung ảnh; ảnh Dân Trí có watermark nên không dùng. Mẩu báo cắt dán / thanh tỷ lệ là đồ hoạ CSS tự dựng. Giọng đọc Vbee AI narrator chung (HN - Minh Quân, tài khoản GỐC). Nhạc nền Google Lyria tự sinh (lyria-recipe.py, recipe calm, negative-prompt vocals — Gemini xác nhận không có vocal). SFX bộ repo. Video 100% tự dựng."
claims_verified:
  - "5/12 trạm Hà Đông 30,7°C, tương đương mức cao nhất ghi nhận ngày 1/12/1998, chuỗi số liệu từ 1973 — VnExpress (?article=47162a7bf6a6)"
  - "13h 5/12 nhiều nơi miền Bắc trên 30°C; Yên Châu (Sơn La) 31,6°C cao nhất, Hòa Bình 31,1°C — VnExpress (73d76cb9b393); Tuổi Trẻ 9b3bfab3a8c5 (29–31°C, có nơi trên 31°C)"
  - "6–7/12 miền Bắc nắng mạnh, cao nhất phổ biến 29–32°C — VnExpress 47162 + Tuổi Trẻ 9b3b, 5d65f871c44e"
  - "Từ 10/12 không khí lạnh tràn về, mưa trở lại, nhiệt độ giảm 5–10°C — VnExpress 47162 (Tuổi Trẻ: nắng kéo dài tới khoảng 8–9/12, khớp)"
  - "Tháng 12 Bắc Bộ & Bắc Trung Bộ cao hơn trung bình nhiều năm 2–3°C, không khí lạnh hoạt động yếu hơn — VnExpress 47162 + 73d76 + Dân Trí 5eaf5fe168ba"
  - "WMO (cập nhật 3/12): El Nino hiện nay mạnh kỷ lục kể từ 1950 — Dân Trí (TS Trương Bá Kiên dẫn WMO)"
  - "El Nino làm gió mùa Đông Bắc suy yếu — Dân Trí; Tuổi Trẻ (không khí lạnh suy yếu + El Nino rất mạnh)"
  - "Miền Bắc ở rìa phía nam rãnh áp thấp → ít mưa/ít mây, nắng — VnExpress 47162 (Trung tâm Dự báo KTTV quốc gia) + Tuổi Trẻ; không nêu vĩ độ trục vì 2 nguồn lệch (24–26° vs 25–28°)"
  - "Tháng 10: 98 trạm cả nước có nhiệt độ trung bình tháng đạt/vượt giá trị lịch sử cùng thời kỳ, Bắc Bộ 87 trạm — Dân Trí (hiển thị 'Số liệu theo Dân Trí')"
  - "Tháng 11: Chí Linh 34,8°C, Biên Hòa 36°C — Dân Trí; thanh tỷ lệ vẽ đúng 87/98 và 34,8/36"
  - "Tag Hook 'Oi nóng như mùa hè' — Tuổi Trẻ ('cảm giác oi nóng như mùa hè dù đang là thời điểm giữa mùa Đông')"
sensitive_flags: ["thời tiết / khí hậu — dự báo ghi rõ là nhận định của cơ quan khí tượng; CTA hỏi quan điểm 2 chiều (bất thường nhất thời vs khí hậu đang thay đổi), không khẳng định kết luận khoa học"]
vietnam_legal_flags: []
notes: "B6: tiêu đề = sự kiện + số liệu (30,7°C giữa mùa đông, không khí lạnh về từ 10/12), không giật tít. B7: góc nhìn riêng = đặt số đo Hà Đông cạnh mốc 1/12/1998 → hai pha nóng–lạnh trong 1 tuần → tách 2 lớp nguyên nhân (toàn cầu: El Nino / cục bộ: rãnh áp thấp) → chuỗi kỷ lục tháng 10–11 bằng thanh tỷ lệ thật; style 9-editorial-clipping (mẩu báo cắt dán, ngoặc kép lớn, gạch chân tay-vẽ) khác video trước (8-icon-grid). Act 6 = sự thật đã ghi nhận. Verify: 73,9s (1080×1920, 30fps, h264 render --quality high --video-bitrate 10M, AAC 192k); silencedetect -40dB/0,6s: không có khoảng lặng; loudness -14,4 LUFS / TP -1,1 dBTP (loudnorm 2-pass + limiter, gốc -19,9); frame cuối reveal mỗi act: Hook tag ~1447, What ~1512, Facts ~1540, Data ~1475, Context ~1480, Impact ~1520, CTA chữ ký ~1472 (+ caption karaoke ~1545–1600); smash-cut act 5 soát chuỗi 9 frame 30fps; transcript Gemini (gemini-flash-latest) khớp SCRIPT.md từng câu; GARBLED: none; VOCALS_IN_MUSIC: no. Thumbnail t=3,5s (Hook vào xong ~2,6s): đủ logo + tên kênh + badge nguồn + tiêu đề + 2 tag. Voice: Vbee tài khoản GỐC. BGM: Google Lyria (không cần fallback ElevenLabs). Bản đăng FB/YT: output/mien-bac-30-do-giua-mua-dong-khong-khi-lanh-10-12-fb.mp4 (nén ~0,9 Mbps, cùng nội dung, 8,6 MB — bản gốc 57 MB dễ làm Apps Script Out of memory)."
