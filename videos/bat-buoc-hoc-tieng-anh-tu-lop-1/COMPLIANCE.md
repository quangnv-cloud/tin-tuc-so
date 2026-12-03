# COMPLIANCE — bat-buoc-hoc-tieng-anh-tu-lop-1
policy_version: youtube v1.0 / meta v3.0
checked_at: 2026-12-03T13:50:00Z
platforms: [facebook_reel, youtube_shorts]

GATE A (topic pick): GREEN — A2: chính sách giáo dục mới đã ban hành (thông tư sửa đổi Chương trình GDPT do Bộ GD-ĐT công bố 3/12/2026); nêu nội dung quy định, không bình luận chính trị
trending_signal: "học / vị trí 22/230 trong category=trend / 100+"
GATE B (content):   GREEN
GATE C (final):     PASS

decision: APPROVE
risk_level: GREEN
ai_disclosure_required: false
copyright_notes: "ảnh og:image bài VnExpress (lớp học tiểu học, ảnh báo chí trung lập) qua ?image=, ghi 'Ảnh: VnExpress' trên hình, không chỉnh sửa nội dung ảnh; vòng tiến trình / số liệu là đồ hoạ tự dựng; giọng đọc Vbee AI narrator chung (HN - Minh Quân); nhạc nền Google Lyria tự sinh (lyria-recipe.py, recipe calm, negative-prompt vocals — Gemini xác nhận không có vocal); SFX bộ repo; video 100% tự dựng"
claims_verified:
  - "Bộ GD-ĐT công bố ngày 3/12 thông tư sửa đổi, bổ sung một số điều của Chương trình GDPT — VnExpress (?article=e1720abe301d); VietNamNet (?article=f2c1f9b1de63: 'vừa ban hành')"
  - "Tiếng Anh thành môn bắt buộc lớp 1, 2 thay vì tự chọn như hiện nay; áp dụng ở trường chọn Tiếng Anh là Ngoại ngữ 1; học cùng Tiếng Việt, Toán, Đạo đức, TN-XH, GDTC, Nghệ thuật — VnExpress + VietNamNet"
  - "70 tiết/năm lớp 1, 2 (2 tiết/tuần); lớp 3–5: 140 tiết — VnExpress + VietNamNet"
  - "Lớp 1 từ năm học 2028-2029, lớp 2 từ 2029-2030 — VnExpress ('sau đó một năm') + VietNamNet"
  - "Hiện bắt buộc từ lớp 3 — VnExpress + VietNamNet"
  - "Từ lớp 6 chọn thêm Ngoại ngữ 2 theo nguyện vọng — VnExpress (+ tiêu đề Tuổi Trẻ trong related)"
  - "Đến 2030 cần thêm 22.000 GV tiếng Anh mầm non & tiểu học; bồi dưỡng ít nhất 200.000 thầy cô có khả năng dạy bằng tiếng Anh (Bộ dự kiến) — VnExpress"
  - "Định hướng đưa tiếng Anh thành ngôn ngữ thứ hai trong trường học — VnExpress + VietNamNet"
  - "Số dẫn xuất (phép tính từ số liệu nguồn, ghi rõ công thức trên hình): 3 → 5 năm bắt buộc ở tiểu học; tổng 560 tiết = 70 + 70 + 140 × 3; lớp 1–2 bằng 50% thời lượng lớp 3–5; 'gấp đôi' = 140/70"
sensitive_flags: ["ảnh có học sinh tiểu học — ảnh báo chí og:image của VnExpress, bối cảnh lớp học trung lập, không nêu danh tính, không khai thác hình ảnh trẻ em", "chính sách giáo dục — trình bày nội dung quy định, CTA hỏi quan điểm 2 chiều (lợi thế / áp lực), không công kích"]
vietnam_legal_flags: []
notes: "B6: tiêu đề = sự kiện (Tiếng Anh bắt buộc từ lớp 1) + số liệu (70 tiết/năm), không giật tít. B7: góc nhìn riêng = trình bày bằng vòng tiến trình: 1 vòng lớn 70 → 140 tiết (lớp 1–2 = 50% lớp 3–5), 2 hàng 5 vòng khối lớp hiện nay 3/5 → mới 5/5, tổng 560 tiết tiểu học tự tính, 2 vòng lớn nhu cầu giáo viên; style 6-ring-progress khác video trước (5-map-and-geo). CTA = câu hỏi quan điểm thật bám tin (lợi thế sớm hay áp lực sớm), không bait. Act 6 = con số Bộ đã công bố (dự kiến nhu cầu GV — nêu rõ 'Bộ GD-ĐT dự kiến'), không suy đoán riêng. Verify: 58,6s (1080×1920, 30fps, h264 render --quality high --video-bitrate 10M, AAC 192k); silencedetect -40dB/0,6s: không có khoảng lặng; loudness -14,6 LUFS / TP -1,2 dBTP (loudnorm 2-pass + limiter, gốc -20,0); frame cuối reveal mỗi act: Hook ~1450, What ~1440, Facts ~1445, Data ~1450, Context ~1425, Impact ~1470, CTA chữ ký ~1480 (+ caption karaoke ~1545–1600); transcript Gemini (gemini-3.5-flash; flash-latest / 3-flash-preview 503) khớp SCRIPT.md, MISMATCHES: none, GARBLED: none, VOCALS_IN_MUSIC: no. Thumbnail t=3,5s (Hook vào xong ~2,7s): đủ logo + tên kênh + badge nguồn + tiêu đề + 2 tag. Voice: Vbee tài khoản GỐC. BGM: Google Lyria (không cần fallback ElevenLabs). Bản đăng FB/YT: output/bat-buoc-hoc-tieng-anh-tu-lop-1-fb.mp4 (nén ~0,9 Mbps, cùng nội dung, 7,4 MB — bản gốc 37,5 MB dễ làm Apps Script Out of memory). Đăng: Facebook Reel post 122131535241451654 (video 2228273521444469, thumbnail code 200); YouTube IePwzNNyn4M (gọi 1 lần, không timeout, ~146s; thumbnail tùy chỉnh 403 youtube.thumbnail — quyền kênh chưa mở, thử yt_set_thumbnail sau ~140s vẫn 403)."
