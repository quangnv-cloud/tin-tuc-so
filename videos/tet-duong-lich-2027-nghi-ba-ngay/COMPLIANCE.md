# COMPLIANCE — tet-duong-lich-2027-nghi-ba-ngay
policy_version: youtube v1.0 / meta v3.0
checked_at: 2026-11-30T13:50:00Z
platforms: [facebook_reel, youtube_shorts]

GATE A (topic pick): GREEN — A2: chính sách / quy định đã ban hành (lịch nghỉ Tết Dương lịch theo Bộ luật Lao động), nêu nội dung quy định, không bình luận chính trị
trending_signal: "lịch nghỉ tết dương lịch 2027 / vị trí 43/275 trong category=trend / 1000+"
GATE B (content):   GREEN
GATE C (final):     PASS

decision: APPROVE
risk_level: GREEN
ai_disclosure_required: false
copyright_notes: "ảnh og:image bài VnExpress (đồ hoạ lịch tháng 1/2027) qua ?image=, ghi 'Đồ họa: VnExpress' trên hình, không chỉnh sửa nội dung ảnh; giọng đọc Vbee AI narrator chung (HN - Minh Quân); nhạc nền Google Lyria tự sinh (lyria-recipe.py, recipe calm, negative-prompt vocals — Gemini xác nhận không có vocal); SFX bộ repo; video 100% tự dựng"
claims_verified:
  - "Nghỉ 3 ngày liên tiếp 1–3/1/2027 với CC, VC, NLĐ nghỉ 2 ngày cuối tuần — VnExpress (?article=9985d9a6d234), khớp 24h (related) + tiêu đề VietNamNet"
  - "Bộ luật Lao động: 1 ngày nghỉ hưởng nguyên lương dịp Tết Dương lịch (1/1); 1/1/2027 là thứ sáu — VnExpress"
  - "NLĐ chỉ nghỉ Chủ nhật: nghỉ 1/1, đi làm thứ bảy 2/1, nghỉ Chủ nhật 3/1 — VnExpress; VietNamNet 'người vẫn làm việc thứ bảy'"
  - "Làm thêm ngày nghỉ hằng tuần ≥200%, ngày lễ ≥300% (chưa kể tiền lương ngày lễ với người hưởng lương theo ngày) — VnExpress"
  - "Nghị định 283/2026: phạt 10–20 triệu (cá nhân), 20–40 triệu (tổ chức) khi vi phạm quy định nghỉ hằng tuần/hằng năm/lễ, Tết — VnExpress (số nghị định lấy nguyên văn từ nguồn, không tự bịa)"
  - "Từ 2027: 13 ngày nghỉ lễ, Tết hưởng nguyên lương; cơ cấu 1+5+1+1+1+1+2+1 = 13 — VnExpress"
  - "'Gấp đôi mức với cá nhân' (act 6) = phép so sánh trực tiếp 20–40 vs 10–20 triệu trong nguồn"
sensitive_flags: []
vietnam_legal_flags: ["quy định lao động (Bộ luật Lao động, Nghị định 283/2026) — chỉ thuật lại đúng nội dung bài báo, không tư vấn pháp lý, không bịa số điều luật"]
notes: "B6: tiêu đề = sự kiện (Tết Dương lịch 2027 nghỉ 3 ngày) + góc tò mò hợp lý (không phải ai cũng nghỉ liền mạch), không giật tít. B7: góc nhìn riêng = tách đôi 2 nhóm lao động bằng 2 cột lịch song song (nghỉ T7+CN ↔ chỉ nghỉ CN), đặt cạnh 2 mức lương làm thêm 300% ↔ 200%, bung bảng đủ 13 ngày nghỉ năm 2027, chia đôi mức phạt cá nhân ↔ tổ chức; style 4-split-comparison khác video trước (3-ticker-tape). CTA = câu hỏi quan điểm thật bám tin (3 ngày vừa đủ hay quá ngắn), không bait. Verify: 62,6s (1080×1920, 30fps, h264 render --quality high --video-bitrate 10M, AAC 192k); silencedetect -40dB/0,6s: không có khoảng lặng; loudness -14,4 LUFS / TP -1,3 dBTP (loudnorm 2-pass + limiter, gốc -19,9); frame cuối reveal mỗi act: Hook ~1456, What ~1480, Facts ~1416 (render lần 1 chỉ ~1270 → giãn ô lịch, render lại), Data ~1490, Context ~1480, Impact ~1400, CTA chữ ký ~1472 (+ caption karaoke ~1545–1600); transcript Gemini (gemini-3-flash-preview; gemini-flash-latest 503) khớp SCRIPT.md, MISMATCHES: none, GARBLED: none, VOCALS_IN_MUSIC: no. Thumbnail t=3,5s (Hook vào xong ~2,7s): đủ logo + tên kênh + badge nguồn + tiêu đề + 2 tag. Voice: Vbee tài khoản GỐC. BGM: Google Lyria (không cần fallback ElevenLabs). Bản đăng FB/YT: output/tet-duong-lich-2027-nghi-ba-ngay-fb.mp4 (nén ~0,9 Mbps, cùng nội dung, 7,8 MB — bản gốc 39 MB, theo kinh nghiệm các run trước Apps Script báo Out of memory với file ~37 MB). Đăng: Facebook Reel post 122130880875451654 (video 1829503094992052, thumbnail code 200); YouTube ToK-RyljYzY (gọi 1 lần, không timeout, ~145s; thumbnail tùy chỉnh 403 youtube.thumbnail — quyền kênh chưa mở, thử lại yt_set_thumbnail sau 90s vẫn 403)."
