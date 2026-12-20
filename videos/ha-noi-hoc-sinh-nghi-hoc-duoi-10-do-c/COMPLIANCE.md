# COMPLIANCE — ha-noi-hoc-sinh-nghi-hoc-duoi-10-do-c
policy_version: youtube v1.0 / meta v3.0
checked_at: 2026-12-20T14:05:00Z
platforms: [facebook_reel, youtube_shorts]

GATE A (topic pick): GREEN   # A2 — quy định mới đã ban hành (văn bản Sở GD&ĐT Hà Nội 20/12) + thời tiết đưa trung lập, mức thông tin & khuyến cáo; có ở cả trend và news (Dân Trí, Tuổi Trẻ, VnExpress)
trending_signal: "thời tiết rét đậm — vị trí 14/238, 200000+ (kèm 'học sinh' — vị trí 10/238, 200+, related trỏ bài Dân Trí)"
GATE B (content):   GREEN
GATE C (final):     PASS

decision: APPROVE
risk_level: GREEN
ai_disclosure_required: false        # giọng AI narrator chung (Vbee HN - Minh Quân); không dùng ảnh AI
copyright_notes: "ảnh og:image bài Dân Trí 20/12 (lấy qua ?image=), ghi 'Ảnh: Dân Trí' + badge nguồn, không chỉnh sửa nội dung; ảnh VnExpress KHÔNG dùng vì có watermark; nhạc nền ElevenLabs Music tự sinh (fallback — Lyria realtime đã ngừng hỗ trợ, lyria-3.5 & lyria-3-pro-preview 429 hết quota, lyria-3-pro 404), force_instrumental, đã kiểm không lời (Gemini 3.5-flash + flash-latest: VOCALS no; ElevenLabs Scribe: '[instrumental music]'); SFX bộ repo; biểu đồ/terminal/icon tự dựng bằng CSS/SVG; video 100% tự dựng"
claims_verified:
  - "Trưa 20/12 Sở GD&ĐT Hà Nội phát văn bản; thủ trưởng cơ sở giáo dục chủ động quyết định cho học sinh nghỉ học tại trường, chuyển sang học trực tuyến — Dân Trí + Tuổi Trẻ"
  - "Mầm non, tiểu học nghỉ khi nhiệt độ ngoài trời dưới 10°C; THCS dưới 7°C; các cấp còn lại nhà trường điều chỉnh thời gian học theo thời tiết, điều kiện thực tế — Dân Trí + Tuổi Trẻ"
  - "Không áp dụng phương án nghỉ chung toàn thành phố; phụ huynh theo dõi dự báo thời tiết buổi tối và thông báo của nhà trường — Dân Trí + Tuổi Trẻ"
  - "Nhà trường theo dõi bản tin dự báo sau Thời sự 19h VTV1 — Tuổi Trẻ"
  - "Không bắt buộc đồng phục; không tổ chức hoạt động tập trung ngoài trời; cha mẹ bất khả kháng → trường bố trí trông giữ an toàn; bán trú cơm, thức ăn, nước uống nóng; phòng học tránh gió lùa — Dân Trí + Tuổi Trẻ"
  - "Sáng 20/12 Mẫu Sơn 0°C, giảm 14,1 độ so với hai ngày trước — VnExpress (Mẫu Sơn 0°C cũng có ở Dân Trí, Tuổi Trẻ)"
  - "Hà Nội thấp nhất 12,8–13,6°C (Ba Vì 12,8; Láng 13,6) — VnExpress; Dân Trí: Hà Nội phổ biến 12-13°C"
  - "Dự báo 20-22/12 Bắc Bộ rét đậm, rét hại, thấp nhất phổ biến 8-11°C, vùng núi cao 6-8°C, có nơi dưới 5°C — Dân Trí + VnExpress"
  - "Transcript render (gemini-3.5-flash) khớp SCRIPT.md từng câu: MISMATCHES none, GARBLED none; ElevenLabs Scribe trên từng file voice cũng khớp"
sensitive_flags: []
vietnam_legal_flags: []
notes: "Ngưỡng 10°C/7°C chỉ gắn cho Hà Nội; Mẫu Sơn (Lạng Sơn) chỉ minh hoạ đợt rét, không gán ngưỡng Hà Nội. Không suy đoán ngày nào học sinh nghỉ — chỉ đặt số liệu thật cạnh vạch ngưỡng. B6: tiêu đề = quy định + số liệu (dưới 10°C), không giật tít. B7: góc nhìn riêng = thang đo nhiệt độ Hà Nội 20/12 so vạch 10°C, dải dự báo 20-22/12 so 2 vạch ngưỡng, bảng trạng thái yêu cầu với nhà trường; style 10-stock-terminal khác video trước (9-editorial-clipping). CTA = câu hỏi quan điểm thật (linh hoạt hợp lý hay khó cho phụ huynh xoay xở), không bait. Act 6 = yêu cầu đã ban hành trong văn bản, không suy đoán. Verify: 59,1s (1080×1920, 30fps, h264 render --quality high --video-bitrate 10M, AAC 192k); silencedetect -40dB/0,6s: chỉ fade-out cuối 58,4→59,1s; loudness -14,5 LUFS / TP -1,3 dBTP (loudnorm 2-pass, gốc -20,6); frame cuối reveal mỗi act: Hook ~1430 (+caption 1510-1560), What ~1400 (+caption), Facts ~1440, Data ~1480, Context ~1465, Impact ~1400, CTA chữ ký ~1460; smash-cut act 5 (~38,4s) soát chuỗi 12 frame liên tiếp. Render 3 lần: lần 2 sửa vạch trace act 6 lấn chữ + tiêu đề CTA rớt dòng; lần 3 đổi vạch ngưỡng act 5 sang trắng nét đứt (cùng màu cột nên bị chìm, dễ đọc nhầm). Thumbnail t=3,5s (Hook vào xong ~3,0s): đủ logo + tên kênh + logo Bot Bán Hàng + badge nguồn + tiêu đề + 2 tag. Voice: Vbee tài khoản GỐC. Bản đăng FB/YT: output/ha-noi-hoc-sinh-nghi-hoc-duoi-10-do-c-fb.mp4 (nén ~0,9 Mbps, cùng nội dung, 7,3 MB — theo tiền lệ bản gốc lớn dễ làm Apps Script Out of memory). Đăng: Facebook Reel post 122135586333451654 (video 1157003983776350, thumbnail code 200); YouTube IgacJxwao9U (gọi 1 lần, không timeout, ~2p23s); thumbnail tùy chỉnh 403 youtube.thumbnail — quyền kênh chưa mở, thử yt_set_thumbnail sau ~90s vẫn 403."
