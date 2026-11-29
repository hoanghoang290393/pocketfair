# Pocketfair — web mini game miễn phí, không tài khoản (thử thách sinh tồn)
- Trang: https://hoanghoang290393.github.io/pocketfair/ (repo công khai hoanghoang290393/pocketfair, Pages main/docs, MIT). Quy ước làm game: SPEC.md. Trang chủ + link chéo + sitemap: `python3 build_hub.py` (đọc khối pf-meta của mỗi game) rồi commit/push.
- 11 game (mỗi game 1 tệp HTML, không gọi mạng ngoài): Rungle (daily-word-ladder), Sumtrail (daily-sum-path), Critter Pairs, Pop and Count, Tappy Crayons (trẻ em), Bloomtail, Glowswing, Sleighload (arcade), Hearthside Quiz Night (240 câu), Tiltaroo Charades (320 gợi ý), Honeycomb Drop (AI alpha-beta). QA tiệc: qa/party-check.js.
- Không quảng cáo / không thu dữ liệu (có game trẻ em → tránh COPPA). Tiền: link gói đồ in $9 (Cozy Critters). Hướng tiếp: gói Plus $2,99 (kho đề cũ, gói câu hỏi thêm) qua Polar + Worker kiểm mã trên play.macappkit.com (cần phiếu + anh bấm Nộp).
- Quảng bá: IndexNow 202 (12 URL); PR proyecto26/awesome-jsgames#81; link từ trang Cozy Critters; PH "Pocketfair" hẹn Fri 4/12 15:01 VN (posts/pocketfair/edit). michelpereira/awesome-open-source-games cần repo ≥30 ngày + ≥40 sao → nộp lại sau 29/12 nếu đủ sao (fork thừa hoanghoang290393/awesome-open-source-games chưa xoá được vì gh thiếu quyền delete_repo).
- Ảnh PH: ph/. Việc tiếp: Search Console thêm sitemap; thêm game theo SPEC (giao tác tử song song).

## Trạng thái 29/11 ~12:00 (mục tiêu anh: 93 game đẹp + hay + mượt, đủ thể loại)
- Kế hoạch: GAMES-PLAN.md (95 dòng). Chuẩn: SPEC.md (v2 ảnh bìa, v3 chất lượng). Chỉ slug trong ready.txt mới lên trang chủ/web (build_hub.py lọc theo ready.txt); khi đăng chỉ `git add` thư mục trong ready.txt.
- Đã đăng: 11 game cũ + trang chủ kiểu cổng game + ảnh bìa mới.
- Đợt 1b (15 game: bắn súng, hành động/thể thao/đua xe, trí tuệ/bài) xong → AI kiểm định độc lập đang chạy (sửa + chấm PASS/FAIL). PASS → thêm vào ready.txt → build_hub → push → IndexNow.
- Đợt 2 (30 game: W2-A thể thao, W2-B cờ đấu máy, W2-C đố logic, W2-D bắn súng 2, W2-E trẻ em 2) đang chạy; xong → kiểm định như trên.
- Đợt 3 (39 game, tối đa 5/tác tử) phát khi đợt 2 xong.
- 93 mẫu in 3D: đã giao phiên app-84 (SINHTON/in3d/ gợi ý), phiên này không làm.
- 29/11 ~13:30: web 26 game + trang chủ kiểu cổng game v2 (linh vật, băng chạy, hàng thể loại). Đợt 3 đã phát ĐỦ 8 nhóm (A,B,C,D,E,F,G,H = 37 game). Kiểm định đợt 2 (24 game) đang chạy 2 tác tử; W2-A thể thao (6) chưa kiểm → gộp vào lượt kiểm đợt 3.
- 29/11 ~10:05 (giờ máy): ĐÃ LÀM ĐỦ 93 game trong docs/. Web 50 (ready.txt). Đang kiểm định 43: thể thao+chữ (10), bài lá+trẻ em 3 (8), đua xe+cờ 2 (10), hành động+nhịp/đối kháng (7), kinh doanh+chiến thuật (8). PASS → ready.txt → build_hub → push → IndexNow. Chrome headless mồ côi của tác tử cũ ăn CPU; lệnh kill hàng loạt bị Mac chặn → chờ anh cho phép / anh thoát Chrome.
- Anh 29/11: "đừng để phong cách y hệt nhau" → STYLES.md (15 phong cách, gán đủ 93 slug) + SPEC v4. Đổi phong cách 50 game đã đăng: 4 tác tử S1–S4 đang chạy. 43 game đang kiểm định → sau khi PASS mới đổi phong cách (tránh 2 tác tử sửa cùng tệp), rồi mới đăng.
- 29/11 (giờ máy ~11:30): 93/93 game ĐÃ QUA kiểm định. 50 game đã đăng đều đã đổi phong cách riêng (S1–S4) + nút gói in $4 trong 2 game tiệc. 43 game còn lại đang đổi phong cách (S5 thể thao/chữ 10, S6 bài/trẻ em 8, S7 hành động 7, S8 đua xe/cờ 10, S9 kinh doanh 8) → xong: soát ảnh bìa, thêm vào ready.txt, `python3 build_hub.py` (đầy đủ, không HUB_ONLY khi không còn tác tử sửa game đã đăng), push, IndexNow. Gói in: Polar "Party Night Card Pack" $4.
- 29/11 13:30: ĐỦ 93 GAME trên web (ready.txt 93), mỗi game 1 phong cách riêng. Không còn tác tử chạy. Việc tiếp: quảng bá (PH 4/12, awesome lists, Search Console), theo dõi lỗi.
