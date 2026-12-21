# COMPLIANCE — hon-5-5-trieu-nguoi-tang-luong-huu-luong-co-so
policy_version: youtube v1.0 / meta v3.0
checked_at: 2026-12-21T13:47:00Z
platforms: [facebook_reel, youtube_shorts]

GATE A (topic pick): GREEN   # A2 — chính sách tiền lương/BHXH đã ban hành (NĐ 161, 162, 399/2026), nêu nội dung quy định + số liệu, không bình luận chính trị; có ở cả trend và news (Dân Trí)
trending_signal: "bộ nội vụ — vị trí 59/281, 2000+ (related có chính bài Dân Trí); cùng câu chuyện ở 'thất nghiệp' — vị trí 37/281, 10000+ (related: Lao Động, 24h, Tiền Phong về đợt tăng lương hưu 8%)"
GATE B (content):   GREEN
GATE C (final):     PASS

decision: APPROVE
risk_level: GREEN
ai_disclosure_required: false        # giọng AI narrator chung (Vbee HN - Minh Quân); không dùng ảnh AI
copyright_notes: "ảnh og:image bài Dân Trí 20/12 (lấy qua ?image=, giữ nguyên logo báo, ghi 'Ảnh: Dân Trí' + badge nguồn), không chỉnh sửa nội dung; nhạc nền ElevenLabs Music tự sinh (fallback — Lyria realtime đã ngừng hỗ trợ; lyria-3.5 & lyria-3-pro-preview 429 hết quota; lyria-3-pro 404), force_instrumental, đã kiểm không lời (Gemini flash-latest: VOCALS no); SFX bộ repo; biểu đồ/thẻ/icon tự dựng bằng CSS; video 100% tự dựng"
claims_verified:
  - "Hơn 5,5 triệu người được tăng lương hưu, trợ cấp, lương cơ sở — Dân Trí (tiêu đề)"
  - "Khoảng 3,53 triệu người được tăng 8% lương hưu, trợ cấp BHXH, trợ cấp hằng tháng từ 1/7/2026 (NĐ 162/2026/NĐ-CP) — Dân Trí + Lao Động"
  - "Hưởng trước 1/1/1995, sau tăng vẫn dưới 3,8 triệu: ≤3,5 triệu +300.000 đ/tháng; 3,5–3,8 triệu nâng lên 3,8 triệu — Dân Trí + Lao Động"
  - "Lương cơ sở 2,34 → 2,53 triệu đồng/tháng từ 1/7/2026, hơn 2 triệu CB-CC-VC và LLVT (NĐ 161/2026/NĐ-CP) — Dân Trí + Lao Động"
  - "Lương tối thiểu tăng 7,8% từ 1/1/2027; cao nhất 5,7 triệu, thấp nhất 4,04 triệu đồng/tháng (NĐ 399/2026/NĐ-CP) — Dân Trí + Lao Động"
  - "Lương tối thiểu tăng cao nhất 390.000 đồng/tháng — Lao Động (khớp 5,7 triệu tăng 7,8%)"
  - "Thu nhập bình quân lao động làm công hưởng lương 2026: 10,1 triệu/tháng, +7,9%; thành thị 11,2 triệu, nông thôn 9,2 triệu — Dân Trí + Lao Động"
  - "Ước 2026: 48,1% lực lượng lao động trong độ tuổi tham gia BHXH, đạt chỉ tiêu được giao; người hưởng BHXH một lần giảm 29,48% so với 2025; diện bao phủ tiếp tục mở rộng — Dân Trí + Lao Động"
  - "Transcript render (gemini-flash-latest) khớp SCRIPT.md từng câu; ElevenLabs Scribe trên từng file voice cũng khớp"
sensitive_flags: []
vietnam_legal_flags: []
notes: "Bỏ chi tiết Đề án cải cách tiền lương trình Hội nghị Trung ương và cơ quan áp dụng phụ cấp công vụ (tránh mảng chính trị). Thanh 2026 ở act 6 (70,52%) = 100% − 29,48%, chỉ là tỉ lệ minh hoạ, có nhãn. B6: tiêu đề = sự kiện + số liệu (5,5 triệu người), không giật tít. B7: góc nhìn riêng = đặt 3 mức tăng (lương hưu 8%, thu nhập bình quân 7,9%, lương tối thiểu 7,8%) cạnh nhau với vạch 8%, thanh xếp chồng 3,53 + 2 triệu người; style 1-card-and-bar khác video trước (10-stock-terminal). CTA = câu hỏi quan điểm thật (đủ cải thiện đời sống hay chưa theo kịp giá cả), không khẳng định bên nào. Act 6 = số liệu ước tính đã công bố, không suy đoán. Verify: 69,2s (1080×1920, 30fps, h264 render --quality high --video-bitrate 10M, AAC 192k); silencedetect -40dB/0,6s: chỉ fade-out cuối 67,7→69,1s; loudness -14,5 LUFS / TP -1,2 dBTP (loudnorm 2-pass, gốc -20,4); frame cuối reveal mỗi act: Hook ~1430 (+caption 1510-1560), What ~1470, Facts ~1380, Data ~1430, Context ~1455, Impact ~1450, CTA chữ ký ~1460. Thumbnail t=3,5s (Hook vào xong ~3,0s): đủ logo + tên kênh + logo Bot Bán Hàng + badge nguồn + tiêu đề + 2 tag. Voice: Vbee tài khoản GỐC. Bản đăng FB/YT: output/hon-5-5-trieu-nguoi-tang-luong-huu-luong-co-so-fb.mp4 (nén ~0,9 Mbps, cùng nội dung, 7,8 MB — theo tiền lệ bản gốc lớn dễ làm Apps Script Out of memory). Đăng: Facebook Reel post 122135841837451654 (video 1763652051841133, thumbnail code 200); YouTube B0n0DcpUmZw (gọi 1 lần, không timeout, ~2p27s); thumbnail tùy chỉnh 403 youtube.thumbnail — quyền kênh chưa mở, thử yt_set_thumbnail sau ~90s vẫn 403."
