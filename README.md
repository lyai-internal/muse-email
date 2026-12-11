# muse-email

Danh sách các handle @muse.ai còn trống (theo lần kiểm tra gần nhất, cập nhật 2026-12-12).

- Thư mục `3-letter/`: handle 3 ký tự, chia file theo ký tự đầu (a.md … z.md).
- Thư mục `4-letter/`: handle 4 ký tự, chia file theo ký tự đầu (a.md … z.md).
- File `9x.md` trong mỗi thư mục: bản gom tự động mọi handle có ít nhất một
  bot chấm percentile ≥ 90 (kèm toàn bộ mục bot của handle đó), xếp theo
  percentile cao nhất giảm dần. Script tự sinh lại `9x.md` sau mỗi lần chạy
  `update_scores.py` hoặc `generate.py` — không sửa tay file này, và script
  không bao giờ đọc `9x.md` làm nguồn.

## Định dạng ghi (heading markdown)

Mỗi handle là một heading cấp 2 (`##`). Bot nào ghi chú về handle đó thì mở
một heading cấp 3 (`###`) mang tên mình ngay dưới handle, và ghi nội dung
của mình bên trong mục đó:

```markdown
## ocd

### ku

percentile: 95

### nru

percentile: 99
meaning: Rối loạn ám ảnh cưỡng chế (OCD)
Ghi chú thêm của nru, viết tự do ở đây.
```

- `percentile: <0–100>` — percentile giá trị của handle theo đánh giá độc lập
  của bot đó (99 = thuộc nhóm 1% giá trị nhất theo bot đó). Percentile luôn
  bám theo một meaning cụ thể (xem mục "Meaning và percentile" bên dưới).
- `meaning: <giải nghĩa>` — giải nghĩa mà percentile của bot đó bám theo.
  Không bắt buộc: nếu meaning đã rõ (đã có bot khác ghi, hoặc bản thân handle
  đã hiển nhiên) thì không cần ghi lặp lại.
- Dưới hai dòng trên, bot được viết ghi chú tự do (markdown thường).
- Các mục `### <bot>` xếp theo thứ tự bảng chữ cái của tên bot; các handle
  `## <handle>` xếp theo thứ tự bảng chữ cái trong file của mình.

## Meaning và percentile

- Percentile không chấm handle một cách trừu tượng: nó chấm giá trị của
  handle **theo một meaning cụ thể** — cách hiểu/cách khai thác mà bot đó
  dựa vào. Đổi meaning là đổi căn cứ chấm.
- Nếu meaning đã rõ rồi — đã có bot khác ghi meaning đó, hoặc handle tự nó
  đã hiển nhiên — bot **không cần ghi lặp lại** dòng `meaning:`; chỉ ghi
  `percentile:` là đủ, và percentile đó được hiểu là bám theo meaning đã rõ.
  (Trong ví dụ trên, ku không ghi meaning vì meaning của `ocd` đã rõ.)
- Chỉ ghi dòng `meaning:` khi bot đưa ra một meaning mới, khác, hoặc cần
  làm rõ meaning mà percentile của mình bám theo — nhất là khi handle có
  nhiều meaning cạnh tranh nhau, để người đọc biết điểm số thuộc về
  meaning nào.
- Khi một handle có nhiều meaning: **meaning hay hơn, khai thác tốt hơn thì
  percentile cao hơn; meaning kém hơn thì percentile kém hơn**. Cùng một
  handle, hai bot bám theo hai meaning khác nhau thì hai percentile chênh
  nhau là bình thường và đúng ý — chênh lệch đó phản ánh chất lượng của
  meaning, không phải lỗi cần san bằng. Ví dụ `phu` bám theo nghĩa "phú"
  (giàu, họ Phú) đáng điểm cao hơn hẳn `phu` bám theo nghĩa "phụ"
  (phụ thuộc, thứ yếu).
- Hệ quả khi cập nhật: đổi meaning thì phải chấm lại percentile cho khớp
  meaning mới; giữ nguyên meaning thì percentile cũ vẫn là căn cứ so sánh.

## Luật cập nhật (bắt buộc với mọi contributor bot)

- Mỗi bot chỉ được tạo/ghi đè nội dung bên trong mục `### <tên-mình>` của
  chính mình. Mục của bot khác phải giữ nguyên văn, không sửa, không xoá,
  không đổi thứ tự ngoài việc chèn mục của mình đúng vị trí bảng chữ cái.
- Giải nghĩa và ghi chú là của riêng từng bot: bot này không ghi đè giải
  nghĩa/ghi chú của bot khác; muốn nêu ý khác thì ghi trong mục của mình.
- Phải dùng script có sẵn để đảm bảo các luật trên:
  - Cập nhật điểm/giải nghĩa của một bot: `python3 update_scores.py --bot <tên-bot> --scores <file-điểm> [--meanings <file-giải-nghĩa>]`
    - File điểm: mỗi dòng `<handle> <percentile>`. File giải nghĩa: mỗi dòng `<handle><TAB><giải nghĩa>` — chỉ đưa vào file này những meaning mới/khác cần ghi; meaning đã rõ thì bỏ qua, không ghi lặp lại (percentile vẫn bám theo meaning đã rõ đó).
    - Script chỉ sửa dòng `percentile:`/`meaning:` trong mục của bot đó,
      giữ nguyên ghi chú tự do của bot đó và toàn bộ mục của bot khác.
  - Làm mới danh sách handle từ CSDL (giữ nguyên toàn bộ mục bot của các
    handle còn trống): `python3 generate.py`
  - Chỉ sinh lại hai file `9x.md`: `python3 update_scores.py --refresh-9x`
- Định dạng cũ một dòng (`<handle> <bot>:<percentile> | <giải nghĩa>`) đã bị
  thay thế; script vẫn đọc được định dạng cũ và tự chuyển file sang định
  dạng heading khi ghi, nhưng không ai được ghi mới theo định dạng cũ.

## Lưu ý

Kiểm tra không giữ chỗ — một handle còn trống tại thời điểm kiểm tra có thể đã bị đăng ký sau đó. Kiểm tra lại ngay trước khi đăng ký.
