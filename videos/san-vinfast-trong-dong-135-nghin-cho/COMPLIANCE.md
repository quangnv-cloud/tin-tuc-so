# COMPLIANCE — san-vinfast-trong-dong-135-nghin-cho
policy_version: youtube v1.0 / meta v3.0
checked_at: 2026-12-19T13:43:06Z
platforms: [facebook_reel, youtube_shorts]

GATE A (topic pick): GREEN   # A2 — công trình hạ tầng thể thao / tin đời sống tích cực có yếu tố VN; có ở cả trend và news (Tuổi Trẻ, Dân Trí)
trending_signal: "sân vận động — vị trí 8/215, 1000+"
GATE B (content):   GREEN
GATE C (final):     PASS

decision: APPROVE
risk_level: GREEN
ai_disclosure_required: false        # giọng AI narrator chung (Vbee HN - Minh Quân); không dùng ảnh AI
copyright_notes: "ảnh og:image bài Tuổi Trẻ 18/12 (ảnh phối cảnh kiến trúc do báo đăng), ghi 'Ảnh phối cảnh: Tuổi Trẻ' + badge nguồn, không chỉnh sửa nội dung; nhạc nền ElevenLabs Music tự sinh (fallback — Lyria realtime đã ngừng hỗ trợ, lyria-3.5 & lyria-3-pro-preview 429 hết quota, lyria-3-pro 404), không lời (force_instrumental); SFX bộ repo; mẩu báo/icon/biểu đồ tự dựng bằng CSS/SVG; video 100% tự dựng"
claims_verified:
  - "Sân VinFast (Trống Đồng) Hà Nội 135.000 chỗ; sân Narendra Modi ~132.000 chỗ; hơn 3.000 chỗ — Tuổi Trẻ 18/12 + Dân Trí 19/12"
  - "Financial Express 2 bài trong chưa đầy 1 tuần (10/12, 16/12): sân VinFast sẽ vượt sân Narendra Modi thành sân lớn nhất thế giới — Tuổi Trẻ; Dân Trí trích cùng nhận định (trình bày là nhận định của báo Ấn Độ, không chốt như sự thật)"
  - "The Hindu đưa tin 9/12 sau chuyến tìm hiểu thực tế tại Hà Nội — Tuổi Trẻ"
  - "NDTV Profit (2/2026) gọi là 'đối thủ mới' đến từ Đông Nam Á — Tuổi Trẻ; Dân Trí cũng trích NDTV Profit"
  - "Narendra Modi khánh thành 2021; Ấn Độ vẫn giữ danh hiệu sân cricket lớn nhất thế giới (Financial Express lưu ý) — Tuổi Trẻ"
  - "Rộng 408 m, cảm hứng trống đồng, mái che đóng mở tự động, mặt sân chuyển đổi bóng đá/ca nhạc trong 1 ngày — cả 2 nguồn"
  - "Khởi công 12/2025, ~20.000 công nhân; khu liên hợp Hùng Vương >400 ha, sân Olympic 40.000, nhà thi đấu trong nhà 12.000, thể thao dưới nước 10.000, đua xe đạp 4.000-5.000 chỗ — Dân Trí"
  - "Thanh tỉ lệ act 4: 132.000/135.000 = 97,8% (phép chia trên số liệu gốc)"
  - "Transcript render (Gemini flash-latest) khớp SCRIPT.md từng câu: MISMATCHES none, GARBLED none, VOCALS_IN_MUSIC no; ElevenLabs Scribe trên từng file voice cũng khớp"
sensitive_flags: []
vietnam_legal_flags: []
notes: "'Narendra Modi' là tên sân vận động — không bàn chính trị/đối ngoại. VinFast/Vingroup chỉ nêu như tên công trình/chủ đầu tư, không quảng cáo, không link. Ảnh là ảnh phối cảnh do báo đăng, ghi rõ 'Ảnh phối cảnh'. B6: tiêu đề = sự kiện (báo Ấn Độ đưa tin) + số liệu (135.000 chỗ), không giật tít. B7: góc nhìn riêng = dòng thời gian báo chí Ấn Độ dạng mẩu báo cắt dán + thanh tỉ lệ 2 sân + tách 2 danh hiệu (sức chứa vs cricket) + quy mô khu liên hợp; style 9-editorial-clipping khác video trước (8-icon-grid). CTA = câu hỏi quan điểm thật (tự hào xứng đáng hay quy mô quá lớn), không bait. Act 6 = số liệu đã công bố (khởi công, nhân lực, quy hoạch khu liên hợp), không suy đoán. Verify: 65,4s (1080×1920, 30fps, h264 render --quality high --video-bitrate 10M, AAC 192k); silencedetect -40dB/0,6s: chỉ fade-out cuối 63,9→65,4s, không lặng chết giữa video; loudness -14,4 LUFS / TP -1,0 dBTP (loudnorm 2-pass, gốc -20,4); frame cuối reveal mỗi act: Hook ~1480, What ~1440, Facts ~1390, Data ~1440, Context ~1440, Impact ~1440, CTA chữ ký ~1460 (+ caption karaoke 1510–1620); render lần 2 sau khi sửa ký tự '↔' thiếu font ở act 5. Thumbnail t=3,5s (Hook vào xong ~3,0s): đủ logo + tên kênh + logo Bot Bán Hàng + badge nguồn + tiêu đề + 2 tag. Voice: Vbee tài khoản GỐC. Bản đăng FB/YT: output/san-vinfast-trong-dong-135-nghin-cho-fb.mp4 (nén ~0,9 Mbps, cùng nội dung, 7,5 MB — bản gốc 40 MB dễ làm Apps Script Out of memory). Đăng: Facebook Reel post 122135383605451654 (video 2429066837923811, thumbnail code 200); YouTube 8T3sRcEYeSY (gọi 1 lần, không timeout, ~145s); thumbnail tùy chỉnh 403 youtube.thumbnail — quyền kênh chưa mở, thử yt_set_thumbnail sau ~90s vẫn 403."
