# Pocketfair — mỗi game một ngôn ngữ hình ảnh RIÊNG (anh 29/11: "đừng để phong cách y hệt nhau")
Vấn đề: 93 ảnh bìa cùng một khuôn (hoạt hình vector bóng, vật giữa, tia sáng + lấp lánh, chữ vàng viền đậm ở dưới). CẤM lặp khuôn đó.
Mỗi game theo ĐÚNG phong cách được gán dưới đây cho cả thumb.png/og.png VÀ giao diện trong game (màn bắt đầu, menu, nút, phông chữ HUD, màn kết thúc, màu nền). Luật chơi/cơ chế giữ nguyên.
Vị trí + kiểu chữ tiêu đề trên ảnh bìa cũng phải khác nhau (trên/dưới/trái/xiên/trong khung/huy hiệu; serif/mono/viết tay/pixel/stencil…), không phải lúc nào cũng viền đậm.

## Danh mục phong cách
P1 PIXEL 8-bit: lưới pixel thật (vẽ ô vuông, imageSmoothingEnabled=false), bảng 8–16 màu, chữ pixel tự vẽ bằng bitmap, viền CRT/scanline nhẹ.
P2 SYNTHWAVE NEON: nền đêm tím-đen, lưới phối cảnh, mặt trời sọc, đường glow, chữ chrome/neon nghiêng.
P3 GIẤY CẮT: các lớp giấy màu chồng nhau có bóng đổ mềm, mép giấy răng cưa, vân giấy.
P4 MÀU NƯỚC: loang màu, viền mềm, vân giấy vẽ, bảng màu pastel trầm, chữ serif thanh.
P5 ÁP PHÍCH CỔ ĐIỂN (mid-century): 3–4 màu phẳng, hạt nhiễu, hình khối hình học, chữ serif/slab lớn, viền khung.
P6 PHẤN BẢNG / BÚT CHÌ: nền bảng đen hoặc giấy kẻ ô, nét vẽ tay rung, chữ viết tay.
P7 TRUYỆN TRANH: nét mực đen dày, chấm halftone, khung truyện, bóng thoại, chữ hiệu ứng (POW).
P8 ISOMETRIC LOW-POLY: khối isometric, mặt phẳng tô 3 sắc độ, đổ bóng cứng, trời gradient sạch.
P9 ĐỒ HOẠ TRUYỀN HÌNH THỂ THAO: bảng tỉ số, sọc chéo tốc độ, ánh đèn sân, chữ nghiêng đậm kiểu ESPN-không-thương-hiệu.
P10 ĐẤT SÉT / 3D MỀM: khối tròn mũm mĩm, chiếu sáng mềm, bóng tiếp xúc, màu kẹo nhạt (không lấp lánh).
P11 BẢN VẼ KỸ THUẬT: nền xanh blueprint, nét trắng/cyan mảnh, ký hiệu kích thước, chữ mono.
P12 HỘP CỜ GỖ: vân gỗ, nỉ, ánh đèn bàn ấm, quân/xúc xắc có chất liệu, chữ khắc.
P13 MỰC TÀU / UKIYO-E: nét cọ, sóng cách điệu, giấy dó, màu chàm-son, con dấu đỏ.
P14 TỐI GIẢN THUỴ SĨ: nền trắng/màu đơn, hình học lớn, lưới chặt, chữ sans đậm căn trái, nhiều khoảng trắng.
P15 HOÀNG HÔN THẬP NIÊN 70: sọc cam-nâu-vàng, chữ bo tròn béo, vân bụi, ánh nắng.
P16 KÍNH MÀU / KHẢM: mảnh màu viền chì đen, ánh sáng xuyên, đối xứng.

## Gán phong cách (slug → mã)
P1: asteroid-shooter-game-rockdrift alien-shooter-game-jellyfleet space-shooter-comet-corps wall-jump-game-gripgecko gravity-flip-runner-polarun territory-io-game-turfblitz typing-game-keyrain roguelike-dungeon-game-delvekin
P2: highway-traffic-racing-game-laneblaze rhythm-tap-game-pulsepop one-tap-game-glowswing bullet-hell-game-petalstorm jet-shooter-game-skyfox meteor-defense-game-domeguard
P3: memory-game-for-kids shape-sorter-for-kids spot-the-difference-for-kids jigsaw-puzzle-for-kids maze-game-for-kids merge-game-petalnook-garden coloring-game-for-kids
P4: fishing-game-mistcove-angler sudoku-daily-gridleaf match-3-garden-bloomburst water-sort-puzzle-splashtubes snake-game-bloomtail
P5: chess-game-rookhaven checkers-game-hopsquare reversi-game-flipside hearts-card-game-velvethearts solitaire-classic-foxdeck freecell-solitaire-tidecell spider-solitaire-webspin crazy-eights-card-game-eightfall family-trivia-quiz
P6: nonogram-picross-pixelpeek minesweeper-no-guess-gemsweep code-breaker-game-huecrack dots-and-boxes-game-boxloop dot-to-dot-for-kids alphabet-tracing-for-kids word-search-puzzle-seekmint word-finder-game-tilehunt word-scramble-jumblejar daily-word-ladder
P7: robot-fighting-game-sparkbots twin-stick-shooter-slimebot-smash tank-battle-tankaroo shooting-gallery-game-boothblast charades-generator
P8: box-pusher-puzzle-crateyard block-puzzle-9x9-cratefit lemonade-stand-tycoon-game-zestville idle-clicker-game-crumbtown-bakery cooking-game-sizzlebay-diner stacking-game-sleighload
P9: basketball-game-swishline penalty-shootout-game-bendkick tennis-game-aceline ping-pong-game-pingzap air-hockey-game-puckrush bowling-game-pinwhirl darts-game-dartdash
P10: virtual-pet-for-kids whack-a-mole-for-kids piano-for-kids counting-game-for-kids snakes-and-ladders-game-vinehop bubble-shooter-ricobubble
P11: pipe-puzzle-flowfix car-parking-game-valetto sea-battle-game-reefstrike tower-defense-game-slimeguard sliding-puzzle-tilepic
P12: dominoes-game-clackyard dice-game-fivefold ludo-game-pawnrush mancala-game-seedstone honeycomb-drop pool-game-rackrush
P13: gomoku-game-fivefield mahjong-solitaire-moontiles grappling-hook-game-hookhollow archery-game-bowberry-range
P14: daily-sum-path rope-cutting-puzzle-game-snipsnack platformer-game-wickhop
P15: hill-climb-racing-game-dunebug boat-racing-game-wakedash kart-racing-game-gooprix drift-racing-game-skidloop endless-runner-game-dashling mini-golf-game-bumpy-links
P16: (dự phòng — dùng khi một nhóm quá đông)
