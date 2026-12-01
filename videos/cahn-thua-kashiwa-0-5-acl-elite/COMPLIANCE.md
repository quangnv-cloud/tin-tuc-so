# COMPLIANCE — cahn-thua-kashiwa-0-5-acl-elite
policy_version: youtube v1.0 / meta v3.0
checked_at: 2026-12-01T13:50:00Z
platforms: [facebook_reel, youtube_shorts]

GATE A (topic pick): GREEN — A2: kết quả thể thao có yếu tố VN (CLB Công an Hà Nội tại AFC Champions League Elite), tường thuật kết quả + số liệu, không drama/đời tư
trending_signal: "kashiwa đấu với cahn / vị trí 22/251 trong category=trend / 10000+"
GATE B (content):   GREEN
GATE C (final):     PASS

decision: APPROVE
risk_level: GREEN
ai_disclosure_required: false
copyright_notes: "ảnh og:image bài VnExpress (ảnh trận đấu) qua ?image=, ghi 'Ảnh: VnExpress' trên hình, không chỉnh sửa nội dung ảnh; bản đồ Nhật Bản / khu vực là đồ hoạ ý niệm vector tự vẽ (không phải ảnh, vị trí gần đúng); giọng đọc Vbee AI narrator chung (HN - Minh Quân); nhạc nền Google Lyria tự sinh (lyria-recipe.py, recipe calm, negative-prompt vocals — Gemini xác nhận không có vocal); SFX bộ repo; video 100% tự dựng"
claims_verified:
  - "Kashiwa Reysol 5-0 CAHN, tối 1/12, lượt 6 vòng phân hạng AFC Champions League Elite 2026-2027 — VnExpress (?article=8c4aad05d961), Tuổi Trẻ (?article=4b885e032932), VietNamNet (?article=61d0fbe9984e)"
  - "Thẻ đỏ trực tiếp Hoàng Văn Toản phút 21 (phạm lỗi với Mao Hosoya đang thoát xuống) — VnExpress + Tuổi Trẻ (VietNamNet ghi phút 22 → dùng 21 theo 2 nguồn)"
  - "Ghi bàn Segawa 30', Yamanouchi 45+2', Hosoya 56' 70', Endo 59' — VnExpress, khớp diễn biến Tuổi Trẻ"
  - "Thi đấu ngang ngửa 20 phút đầu — VietNamNet"
  - "Trận thua đậm nhất của CAHN ở giải; trước đó 1-4 Gamba Osaka ở lượt ra quân (lần đầu làm khách Nhật Bản) — VnExpress"
  - "Một tuần trước thắng Vissel Kobe 3-1; HLV Mano Polking — VnExpress"
  - "7 điểm, hiệu số -6, thứ 11/16 khu vực miền Đông — VnExpress + Tuổi Trẻ (11/16)"
  - "8 đội đứng đầu mỗi khu vực vào vòng 16 đội — VietNamNet; mỗi đội 8 trận (6 đã đá + 2 còn lại theo VnExpress)"
  - "Kashiwa vô địch J-League 1 năm 2011, đang đứng nhì mùa này — VnExpress"
  - "Còn tiếp Beijing Guoan (Trung Quốc), làm khách Johor Darul Ta'zim (Malaysia) tháng 2/2027; tháng 12: Ninh Bình 6/12, Svay Rieng 10/12 (Cup CLB Đông Nam Á), HAGL 13/12, Hải Phòng 17/12, Đà Nẵng 21/12, Bắc Ninh 25/12 — VnExpress"
sensitive_flags: ["thẻ đỏ của một cầu thủ — mô tả trung lập đúng diễn biến, không công kích cá nhân"]
vietnam_legal_flags: []
notes: "B6: tiêu đề = sự kiện (CAHN thua Kashiwa 0–5) + bối cảnh (thiếu người từ phút 21, thua đậm nhất ở giải), không giật tít. B7: góc nhìn riêng = đặt trận đấu lên bản đồ (ghim Kashiwa; bản đồ Nhật Bản 3 CLB đã gặp ở vòng này với 3 kết quả; bản đồ khu vực Bắc Kinh – Hà Nội – Johor cho 2 trận còn lại) + bảng 16 ô miền Đông tô 8 suất đi tiếp và vị trí 11 của CAHN + trục 90 phút thẻ đỏ/5 bàn; style 5-map-and-geo khác video trước (4-split-comparison). CTA = câu hỏi quan điểm thật bám tin (tai nạn vì thẻ đỏ hay khoảng cách thật), không bait. Act 6 = lịch thi đấu đã công bố (sự thật), không suy đoán khả năng đi tiếp. Verify: 73,0s (1080×1920, 30fps, h264 render --quality high --video-bitrate 10M, AAC 192k); silencedetect -40dB/0,6s: không có khoảng lặng; loudness -14,4 LUFS / TP -1,2 dBTP (loudnorm 2-pass + limiter, gốc -19,9); frame cuối reveal mỗi act: Hook ~1460, What ~1440, Facts ~1475, Data ~1400, Context ~1425, Impact ~1475, CTA chữ ký ~1470 (+ caption karaoke ~1545–1600); transcript Gemini (gemini-3-flash-preview; gemini-flash-latest 503) khớp SCRIPT.md, MISMATCHES: none, GARBLED: none, VOCALS_IN_MUSIC: no. Thumbnail t=3,5s (Hook vào xong ~2,7s): đủ logo + tên kênh + badge nguồn + tiêu đề + 2 tag. Voice: Vbee tài khoản GỐC. BGM: Google Lyria (không cần fallback ElevenLabs). Bản đăng FB/YT: output/cahn-thua-kashiwa-0-5-acl-elite-fb.mp4 (nén ~0,9 Mbps, cùng nội dung, 8,2 MB — bản gốc 45 MB; các run trước Apps Script báo Out of memory với file ~37 MB). Đăng: Facebook Reel post 122131093191451654 (video 1585096283375245, thumbnail code 200); YouTube 6Uy51wz3s1k (gọi 1 lần, không timeout, ~148s; thumbnail tùy chỉnh 403 youtube.thumbnail — quyền kênh chưa mở, thử lại yt_set_thumbnail sau ~90s vẫn 403)."
