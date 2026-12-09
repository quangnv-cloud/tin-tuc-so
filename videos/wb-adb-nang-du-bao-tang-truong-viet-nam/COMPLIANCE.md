# COMPLIANCE — wb-adb-nang-du-bao-tang-truong-viet-nam
policy_version: youtube v1.0 / meta v3.0
checked_at: 2026-12-09T13:45:00Z
platforms: [facebook_reel, youtube_shorts]

GATE A (topic pick): GREEN
trending_signal: "tăng trưởng kinh tế / vị trí 22/215 / 100+"
GATE B (content):   GREEN
GATE C (final):     PASS

decision: APPROVE
risk_level: GREEN
ai_disclosure_required: false
copyright_notes: "ảnh og:image bài VnExpress (?image=), ghi 'Ảnh: VnExpress' trên hình; nhạc Google Lyria tự sinh (không lời); SFX bộ repo; giọng Vbee HN - Minh Quân (AI narrator chung)"
claims_verified:
  - "WB nâng dự báo GDP 2026 lên 9,2% từ 7,4% (tháng 10) — ?article= VnExpress"
  - "ADB nâng lên 9%, cao hơn 1,2 điểm % so với tháng 9; mức điều chỉnh mạnh nhất ASEAN — ?article="
  - "Công bố sáng 9/12; Việt Nam tiếp tục dẫn đầu Đông Nam Á về tốc độ tăng trưởng năm nay — ?article="
  - "WB: kinh tế VN đang trên đà đạt tốc độ tăng trưởng cao nhất trong ba thập kỷ — ?article= + tiêu đề VietNamNet trong related"
  - "Hầu hết định chế tài chính quốc tế lớn dự báo ≥9% — ?article="
  - "Động lực: xuất khẩu, đầu tư công, FDI ổn định, nhu cầu sản phẩm phục vụ AI, du lịch phục hồi — ?article="
  - "ADB nâng dự báo 2027 từ 7,6% lên 8,2% — ?article="
  - "Rủi ro: thương mại Mỹ/thuế quan, tỷ giá, lạm phát, tăng trưởng quá nóng — ?article= (ADB + WB)"
  - "Hiển thị suy ra trực tiếp: ADB tháng 9 = 7,8% (9 − 1,2)"
sensitive_flags: ["số liệu dự báo của tổ chức quốc tế — trình bày rõ là 'dự báo', không khuyến nghị đầu tư; bỏ phát ngôn lãnh đạo Chính phủ/Quốc hội để tránh màu chính trị"]
vietnam_legal_flags: []
notes: "GATE A: A2 kinh tế trung lập, có ở cả trend (vị trí 22) và category=news (VnExpress); các từ khoá top khác bị loại: 'nguyễn tri thức' (kỷ luật cá nhân), 'tajikistan' (đối ngoại), 'dnipro'/'afghanistan' (xung đột), 'xsmb' (xổ số), 'cristiano ronaldo'/'uefa' (thể thao nước ngoài), 'blackpink'/'đỗ thị hà' (đời tư sao), 'thuế đối ứng' (đối ngoại). B6: tiêu đề = sự kiện + số liệu, không giật tít. B7: góc riêng = bảng xếp hạng 4 mốc dự báo cũ→mới của 2 tổ chức + 5 động lực + rủi ro + câu hỏi 'con số 9% có chạm tới cảm nhận đời sống'; style 2-chip-and-leaderboard khác video trước (1-card-and-bar). Act 6 = sự thật đã công bố (ADB đã nâng dự báo 2027; 2 tổ chức đã nêu rủi ro). Verify: 58,7s 1080×1920 30fps h264 (render --quality high --video-bitrate 10M), AAC 192k; silencedetect -40dB/0,6s: 0 khoảng lặng; loudness -14,4 LUFS / TP -1,3 dBTP (loudnorm 2-pass, gốc -20,4); cân bằng dọc frame cuối reveal mỗi act kết thúc ~1430–1470px, caption karaoke 1500–1560; smash-cut act 3 (19,7s) & act 6 soát chuỗi frame; transcript Gemini gemini-3.5-flash khớp SCRIPT.md (riêng câu 6 lần đầu nghe '2025 … 6,2 → 6,7' — đã kiểm lại bằng ElevenLabs Scribe trên bản mix + Gemini trên đoạn cắt: đúng '2027 … 7,6 → 8,2'); không lỗi đọc viết tắt. Thumbnail t=3,5s: đủ logo + tên kênh + logo Bot Bán Hàng + badge nguồn + tiêu đề + 2 tag. Voice: Vbee tài khoản GỐC. BGM: Google Lyria (không cần fallback ElevenLabs). Bản đăng FB/YT: output/wb-adb-nang-du-bao-tang-truong-viet-nam-fb.mp4 (nén ~1,1 Mbps, cùng nội dung, 7,7 MB). Đăng: Facebook Reel post 122133054597451654 (video 1442465702289079, thumbnail code 200); YouTube RaDhROSSa_w (gọi 1 lần, không timeout; thumbnail tùy chỉnh 403 youtube.thumbnail sau 4 lần thử — quyền kênh chưa mở; yt_set_thumbnail sau ~90s: vẫn 403 youtube.thumbnail — chưa dính do quyền kênh chưa mở)."
