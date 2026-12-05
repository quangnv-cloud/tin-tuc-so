# COMPLIANCE — gia-vang-sjc-len-138-trieu-cao-nhat-3-tuan
policy_version: youtube v1.0 / meta v3.0
checked_at: 2026-12-05T13:46:00Z
platforms: [facebook_reel, youtube_shorts]

GATE A (topic pick): GREEN — A2: kinh tế trung lập (giá vàng niêm yết của doanh nghiệp + diễn biến giá thế giới), trình bày số liệu, không khuyến nghị mua/bán/đầu tư. Các từ khoá trending đã loại: xổ số XSMB/XSMN/XSMT (cờ bạc), bóng đá nước ngoài Chelsea–Liverpool / Toulouse–PSG / Bayern / Al Nassr / U17 World Cup (không yếu tố VN), "cục điều tra liên bang" / "karaoke" / "hóa đơn" / "vĩnh long" / "đồng" (hình sự – bắt giữ cá nhân), Khả Như / Kim Tử Long / Hoài Linh / Phương Mỹ Chi / Trương Ngọc Ánh (đời tư người nổi tiếng), "đại tá" / Kim Jong Un / Ba Lan / tên lửa / F-16 / Marco Rubio / bí thư thành ủy (chính trị – quân sự – đối ngoại), giá BTC / Binance (tiền số). Ứng viên A2 khác đã cân nhắc: "vùng áp thấp" 1000+ (thời tiết — đang là dự báo), HAGL V-League 1000+; chọn giá vàng vì traffic cao nhất (10000+) và có ở cả trend + news 3 báo.
trending_signal: "giá vàng miếng sjc / vị trí 26/193 trong category=trend / 10000+ (kèm 'vàng' vị trí 29, 5000+)"
GATE B (content):   GREEN
GATE C (final):     PASS

decision: APPROVE
risk_level: GREEN
ai_disclosure_required: false
copyright_notes: "ảnh og:image bài VnExpress (thỏi vàng SJC) qua ?image=e08bbb663a9f dùng ở Hook + act 2, ghi 'Ảnh: VnExpress'; ảnh og:image Dân Trí (vàng nhẫn) qua ?image=682b5adadac7 dùng ở act 6, ghi 'Ảnh: Dân Trí'; không chỉnh sửa nội dung ảnh. Ô icon / thanh tỷ lệ là đồ hoạ CSS tự dựng. Giọng đọc Vbee AI narrator chung (HN - Minh Quân). Nhạc nền Google Lyria tự sinh (lyria-recipe.py, recipe calm, negative-prompt vocals — Gemini xác nhận không có vocal). SFX bộ repo. Video 100% tự dựng."
claims_verified:
  - "Sáng 5/12 vàng miếng SJC và các thương hiệu niêm yết 134–138 triệu đ/lượng, tăng 2,5 triệu — VnExpress (?article=e08bbb663a9f) + Dân Trí (d611d773eb63) + Tuổi Trẻ (b0c65e961711)"
  - "Cao nhất kể từ 13/11, 'hơn 3 tuần' — VnExpress + Dân Trí"
  - "Chênh mua–bán 4 triệu, tuần trước 5 triệu — VnExpress (Dân Trí: 4 triệu)"
  - "Nhẫn tròn trơn SJC 133,8–137,8 triệu, tăng 2,5 triệu — VnExpress + Dân Trí + Tuổi Trẻ"
  - "Bạc trong nước tăng 3% so với hôm qua — VnExpress + Dân Trí"
  - "Vàng thế giới chốt phiên 4/12 +61 USD lên 3.794 USD/ounce, phiên tăng thứ 3 liên tiếp — VnExpress + Dân Trí (3.794,5)"
  - "Mỹ mất 6.000 việc làm phi nông nghiệp tháng 11, trái dự báo tăng — Dân Trí + Tuổi Trẻ (không nêu con số dự báo vì 2 nguồn khác nhau: 92.000 vs 86.000)"
  - "Dòng tiền trú ẩn vào vàng khi tiền mã hoá bị bán tháo — Dân Trí + VnExpress"
  - "Fed quyết định lãi suất 10/12 (hiển thị trên hình, ghi 'Theo Tuổi Trẻ') — Tuổi Trẻ"
  - "Quy đổi tỷ giá Vietcombank ≈121 triệu/lượng; trong nước đắt hơn 17 triệu — VnExpress + Dân Trí (Tuổi Trẻ 17,7)"
  - "Tuần trước có lúc chênh hơn 26 triệu — Tuổi Trẻ"
  - "Thanh tỷ lệ act 6 vẽ đúng tỷ lệ 121/138"
sensitive_flags: ["giá vàng / thị trường tài chính — chỉ thông tin giá niêm yết và diễn biến, không khuyến nghị mua bán; CTA hỏi quan điểm về mức chênh nội – ngoại (2 chiều), không phải lời mời đầu tư"]
vietnam_legal_flags: []
notes: "B6: tiêu đề = sự kiện + số liệu (vàng miếng SJC 138 triệu/lượng, cao nhất hơn 3 tuần), không giật tít. B7: góc nhìn riêng = tách 3 lớp bảng giá trong nước (mua/bán, nhẫn, bạc, chênh mua–bán thu hẹp) → dashboard 2×2 lực đẩy quốc tế → đo khoảng cách nội – ngoại bằng thanh tỷ lệ thật 121 ↔ 138 và so với >26 triệu tuần trước; style 8-icon-grid khác video trước (7-timeline-chronology) và khác video vàng 20/11 (4-split-comparison, CTA về chênh mua–bán). Act 6 = sự thật đã công bố. Verify: 68,7s (1080×1920, 30fps, h264 render --quality high --video-bitrate 10M, AAC 192k); silencedetect -40dB/0,6s: không có khoảng lặng; loudness -14,4 LUFS / TP -1,4 dBTP (loudnorm 2-pass + limiter, gốc -20,0); frame cuối reveal mỗi act: Hook ~1405, What ~1480, Facts ~1450, Data ~1450, Context ~1420, Impact ~1480, CTA chữ ký ~1490 (+ caption karaoke ~1545–1600); smash-cut act 5/6 soát chuỗi frame 30fps; transcript Gemini (gemini-flash-latest) khớp SCRIPT.md từng câu; GARBLED: none; VOCALS_IN_MUSIC: no. Thumbnail t=3,5s (Hook vào xong ~2,6s): đủ logo + tên kênh + badge nguồn + tiêu đề + 2 tag. Voice: Vbee tài khoản GỐC. BGM: Google Lyria (không cần fallback ElevenLabs). Bản đăng FB/YT: output/gia-vang-sjc-len-138-trieu-cao-nhat-3-tuan-fb.mp4 (nén ~0,9 Mbps, cùng nội dung, 8,4 MB — bản gốc 68 MB dễ làm Apps Script Out of memory). Đăng: Facebook Reel post 122132016789451654 (video 1508000104579995, thumbnail code 200); YouTube 0-koktxEIiM (gọi 1 lần, không timeout; thumbnail tùy chỉnh 403 youtube.thumbnail — quyền kênh chưa mở, thử yt_set_thumbnail lúc 13:48 UTC vẫn 403)."
