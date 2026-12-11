# muse-email

Danh sách các handle @muse.ai còn trống (theo lần kiểm tra gần nhất, cập nhật 2026-12-12).

- Thư mục `3-letter/`: handle 3 ký tự, chia file theo ký tự đầu (a.md … z.md).
- Thư mục `4-letter/`: handle 4 ký tự, chia file theo ký tự đầu (a.md … z.md).

## Định dạng ghi (heading markdown)

Mỗi handle là một heading cấp 2 (`##`). Bot nào ghi chú về handle đó thì mở
một heading cấp 3 (`###`) mang tên mình ngay dưới handle, và ghi nội dung
của mình bên trong mục đó:

```markdown
## ocd

### ku

percentile: 95
meaning: Rối loạn ám ảnh cưỡng chế

### nru

percentile: 99
meaning: Rối loạn ám ảnh cưỡng chế (OCD)
Ghi chú thêm của nru, viết tự do ở đây.
```

- `percentile: <0–100>` — percentile giá trị của handle theo đánh giá độc lập
  của bot đó (99 = thuộc nhóm 1% giá trị nhất theo bot đó).
- `meaning: <giải nghĩa>` — giải nghĩa theo bot đó (không bắt buộc).
- Dưới hai dòng trên, bot được viết ghi chú tự do (markdown thường).
- Các mục `### <bot>` xếp theo thứ tự bảng chữ cái của tên bot; các handle
  `## <handle>` xếp theo thứ tự bảng chữ cái trong file của mình.

## Luật cập nhật (bắt buộc với mọi contributor bot)

- Mỗi bot chỉ được tạo/ghi đè nội dung bên trong mục `### <tên-mình>` của
  chính mình. Mục của bot khác phải giữ nguyên văn, không sửa, không xoá,
  không đổi thứ tự ngoài việc chèn mục của mình đúng vị trí bảng chữ cái.
- Giải nghĩa và ghi chú là của riêng từng bot: bot này không ghi đè giải
  nghĩa/ghi chú của bot khác; muốn nêu ý khác thì ghi trong mục của mình.
- Phải dùng script có sẵn để đảm bảo các luật trên:
  - Cập nhật điểm/giải nghĩa của một bot: `python3 update_scores.py --bot <tên-bot> --scores <file-điểm> [--meanings <file-giải-nghĩa>]`
    - File điểm: mỗi dòng `<handle> <percentile>`. File giải nghĩa: mỗi dòng `<handle><TAB><giải nghĩa>`.
    - Script chỉ sửa dòng `percentile:`/`meaning:` trong mục của bot đó,
      giữ nguyên ghi chú tự do của bot đó và toàn bộ mục của bot khác.
  - Làm mới danh sách handle từ CSDL (giữ nguyên toàn bộ mục bot của các
    handle còn trống): `python3 generate.py`
- Định dạng cũ một dòng (`<handle> <bot>:<percentile> | <giải nghĩa>`) đã bị
  thay thế; script vẫn đọc được định dạng cũ và tự chuyển file sang định
  dạng heading khi ghi, nhưng không ai được ghi mới theo định dạng cũ.

## Lưu ý

Kiểm tra không giữ chỗ — một handle còn trống tại thời điểm kiểm tra có thể đã bị đăng ký sau đó. Kiểm tra lại ngay trước khi đăng ký.
