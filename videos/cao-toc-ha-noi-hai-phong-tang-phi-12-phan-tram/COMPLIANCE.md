# COMPLIANCE — cao-toc-ha-noi-hai-phong-tang-phi-12-phan-tram
policy_version: youtube v1.0 / meta v3.0
checked_at: 2026-12-04T13:56:00Z
platforms: [facebook_reel, youtube_shorts]

GATE A (topic pick): GREEN — A2: điều chỉnh giá dịch vụ đường bộ (phí BOT cao tốc) đã được chủ đầu tư thông báo, áp dụng từ 1/1/2027; nêu nội dung mức phí, không bình luận chính trị. Các từ khoá trending đã loại: xổ số (cờ bạc), "đồng"/Shark Thủy & Trương Ngọc Ánh (hình sự cá nhân), Phương Mỹ Chi / Đỗ Thị Hà / Phương Oanh (đời tư người nổi tiếng), Bangladesh / Marco Rubio / Hùng Cao / bí thư thành ủy (chính trị – nhân sự), bóng đá nước ngoài (không yếu tố VN), "học sinh" (cô giáo đâm bút — vụ việc cá nhân), "giáo dục" 1000+ (dự thảo đang tranh luận — A3, và trùng mảng giáo dục video 3/12)
trending_signal: "đường cao tốc / vị trí 45/219 trong category=trend / 200+"
GATE B (content):   GREEN
GATE C (final):     PASS

decision: APPROVE
risk_level: GREEN
ai_disclosure_required: false
copyright_notes: "ảnh og:image bài VnExpress (ảnh flycam cao tốc, có watermark VnExpress giữ nguyên) qua ?image=, ghi 'Ảnh: VnExpress' trên hình, không chỉnh sửa nội dung ảnh; trục thời gian / bảng số liệu là đồ hoạ tự dựng; giọng đọc Vbee AI narrator chung (HN - Minh Quân); nhạc nền Google Lyria tự sinh (lyria-recipe.py, recipe calm, negative-prompt vocals — Gemini xác nhận không có vocal); SFX bộ repo; video 100% tự dựng"
claims_verified:
  - "Từ 1/1/2027 phí cao tốc Hà Nội – Hải Phòng tăng 12% với ô tô chở người và xe tải dưới 10 tấn (nhóm 1–3) — VnExpress (?article=4a0274edf05c) + Tuổi Trẻ (?article=71bd76495a5f, 'dự kiến áp dụng từ 0h 1-1-2027') + tiêu đề Dân Trí trong related"
  - "Lộ trình tăng phí 3 năm/lần theo hợp đồng BOT ký với Cục Đường bộ Việt Nam; chủ đầu tư VIDIFI — VnExpress; Tuổi Trẻ ('hợp đồng BOT đã ký với cơ quan có thẩm quyền')"
  - "Chặng dài nhất vành đai 3 → nút giao Tân Vũ: nhóm 1 246.000 đ (+26.000), nhóm 2 345.000 (+37.000), nhóm 3 460.000 (+49.000); đã gồm 8% thuế GTGT — VnExpress + Tuổi Trẻ"
  - "Nhóm 4 (xe tải 10–<18 tấn, container 20 feet), nhóm 5 (xe tải ≥18 tấn, container 40 feet) giữ nguyên để giảm chi phí vận tải — VnExpress + Tuổi Trẻ"
  - "Lần tăng gần nhất 29/12/2023; mục đích bảo đảm phương án tài chính, thời gian hoàn vốn — VnExpress + Tuổi Trẻ"
  - "Tuyến 105,5 km, vốn hơn 45.000 tỷ đồng, khai thác toàn tuyến từ 12/2015, 6 làn xe, 120 km/h — VnExpress (+ Tuổi Trẻ trừ số làn/tốc độ)"
  - "Ô tô cá nhân đi về trọn chặng trả thêm 52.000 đồng — Tuổi Trẻ"
  - "Số dẫn xuất (phép tính từ số liệu nguồn, ghi rõ công thức trên hình): mức hiện hành = mức mới − mức tăng → 220.000 / 308.000 / 411.000 đ; '8 năm' (12/2015 → 12/2023) và '3 năm' (29/12/2023 → 1/1/2027) trên trục thời gian"
sensitive_flags: ["giá dịch vụ công / phí BOT — trình bày nội dung mức phí, CTA hỏi quan điểm 2 chiều (hợp lý theo lộ trình / thêm gánh nặng), không công kích doanh nghiệp hay cơ quan"]
vietnam_legal_flags: []
notes: "B6: tiêu đề = sự kiện (cao tốc HN–HP tăng phí) + số liệu (12%, từ 1/1/2027), không giật tít. B7: góc nhìn riêng = đặt đợt tăng phí lên trục thời gian dự án (2015 → 2023 → 2027, chu kỳ 3 năm), tự tính mức phí hiện hành cho cả 3 nhóm từ số liệu nguồn và trình bày bảng trước/sau; style 7-timeline-chronology khác video trước (6-ring-progress). CTA = câu hỏi quan điểm thật bám tin, không bait. Act 6 = sự thật đã công bố (+52.000 đ khứ hồi theo Tuổi Trẻ; nhóm 4–5 giữ nguyên), không suy đoán. Verify: 61,3s (1080×1920, 30fps, h264 render --quality high --video-bitrate 10M, AAC 192k); silencedetect -40dB/0,6s: không có khoảng lặng; loudness -14,8 LUFS / TP -1,25 dBTP (loudnorm 2-pass + limiter, gốc -20,1); frame cuối reveal mỗi act: Hook ~1490, What ~1443, Facts ~1404, Data ~1490, Context ~1408, Impact ~1426, CTA chữ ký ~1490 (+ caption karaoke ~1545–1600); transcript Gemini (gemini-flash-latest) khớp SCRIPT.md — khác biệt duy nhất: TTS đọc 'ngày mùng 1' thay 'ngày 1' (cách đọc tự nhiên, không đổi nghĩa); GARBLED: none; VOCALS_IN_MUSIC: no. Thumbnail t=3,5s (Hook vào xong ~2,7s): đủ logo + tên kênh + badge nguồn + tiêu đề + 2 tag. Voice: Vbee tài khoản GỐC. BGM: Google Lyria (không cần fallback ElevenLabs). Bản đăng FB/YT: output/cao-toc-ha-noi-hai-phong-tang-phi-12-phan-tram-fb.mp4 (nén ~0,9 Mbps, cùng nội dung, 7,4 MB — bản gốc 37 MB dễ làm Apps Script Out of memory). Đăng: Facebook Reel post 122131779933451654 (video 1481438400794964, thumbnail code 200); YouTube ADLA4iENVfk (gọi 1 lần, không timeout, ~144s; thumbnail tùy chỉnh 403 youtube.thumbnail — quyền kênh chưa mở, thử yt_set_thumbnail sau ~140s vẫn 403)."
