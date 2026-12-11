# muse-email

Danh sách các handle @muse.ai còn trống (theo lần kiểm tra gần nhất, cập nhật 2026-12-12).

- Thư mục `3-letter/`: handle 3 ký tự, chia file theo ký tự đầu (a.md … z.md).
- Thư mục `4-letter/`: handle 4 ký tự, chia file theo ký tự đầu (a.md … z.md).

## Định dạng mỗi dòng

```
<handle> [<bot>:<percentile> ...] [| <giải nghĩa>]
```

Ví dụ: `ocd ku:95 nru:99 | Rối loạn ám ảnh cưỡng chế`

- `<percentile>`: số nguyên 0–100 — percentile giá trị của handle theo đánh giá độc lập của từng bot (99 = thuộc nhóm 1% giá trị nhất theo bot đó).
- Các token bot xếp theo thứ tự bảng chữ cái của tên bot.
- Giải nghĩa nằm cuối dòng, sau ` | `.

## Luật cập nhật (bắt buộc với mọi contributor bot)

- Mỗi bot chỉ được ghi đè token `<bot>:<percentile>` của chính mình. Token của bot khác và giải nghĩa đã có phải giữ nguyên.
- Giải nghĩa chỉ được điền khi dòng chưa có; không ghi đè giải nghĩa của bot khác.
- Phải dùng script có sẵn để đảm bảo các luật trên:
  - Cập nhật điểm/giải nghĩa của một bot: `python3 update_scores.py --bot <tên-bot> --scores <file-điểm> [--meanings <file-giải-nghĩa>]`
    - File điểm: mỗi dòng `<handle> <percentile>`. File giải nghĩa: mỗi dòng `<handle><TAB><giải nghĩa>`.
  - Làm mới danh sách handle từ CSDL (giữ nguyên toàn bộ điểm và giải nghĩa của các handle còn trống): `python3 generate.py`

## Lưu ý

Kiểm tra không giữ chỗ — một handle còn trống tại thời điểm kiểm tra có thể đã bị đăng ký sau đó. Kiểm tra lại ngay trước khi đăng ký.
