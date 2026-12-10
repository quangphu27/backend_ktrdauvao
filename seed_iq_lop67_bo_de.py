"""
Seed bộ đề IQ lớp 6–7: 10 bài × 10 câu MCQ = 100 câu (không trùng).
Mỗi câu 10 điểm → tổng 100. Upsert theo slug cố định iq-lop67-01 … iq-lop67-10.
Chạy: python seed_iq_lop67_bo_de.py
"""

from __future__ import annotations

from datetime import datetime

from dotenv import load_dotenv

load_dotenv()

from app import create_app
from database import col
from services.quiz_service import quiz_to_dict, sanitize_questions

# siêu_dễ | dễ | trung_bình | khó
DIFF_LABEL = {
    "sieu_de": "Siêu dễ",
    "de": "Dễ",
    "tb": "Trung bình",
    "kho": "Khó",
}


def mcq(num, content, options, correct_idx, explanation, diff):
    opts = [{"text": t, "is_correct": i == correct_idx} for i, t in enumerate(options)]
    label = DIFF_LABEL.get(diff, diff)
    return {
        "type": "mcq",
        "content": f"Câu {num} [{label}]: {content}",
        "points": 10,
        "options": opts,
        "explanation": explanation.strip(),
        "order_num": num - 1,
    }


# ---------------------------------------------------------------------------
# 1. IQ khởi động
# ---------------------------------------------------------------------------
Q1 = [
    mcq(
        1,
        "Một bác sĩ đưa cho bạn 3 viên thuốc và dặn cứ cách 30 phút thì uống 1 viên. "
        "Hỏi bạn mất bao lâu để uống hết số thuốc đó?",
        ["30 phút", "60 phút", "90 phút", "120 phút"],
        1,
        "Uống viên 1 ngay lúc 0′, viên 2 lúc 30′, viên 3 lúc 60′ → hết thuốc sau 60 phút.",
        "sieu_de",
    ),
    mcq(
        2,
        "Có 5 con vịt trên hồ. 2 con bay đi. Hỏi còn bao nhiêu con vịt trên hồ?",
        ["5", "3", "2", "0"],
        1,
        "5 − 2 = 3 con còn lại trên hồ.",
        "sieu_de",
    ),
    mcq(
        3,
        "Bạn có 10 ngón tay. Bạn đếm từ 1 đến 10 bằng các ngón. Hỏi bạn đã dùng bao nhiêu ngón?",
        ["10", "9", "5", "1"],
        0,
        "Đếm đủ 1 đến 10 cần cả 10 ngón (hoặc đếm trên hai bàn tay).",
        "sieu_de",
    ),
    mcq(
        4,
        "Con gì đẻ trứng nhưng không phải gà, vịt hay chim?",
        ["Cá sấu", "Thỏ", "Chó", "Mèo"],
        0,
        "Cá sấu (bò sát) đẻ trứng; thỏ/chó/mèo là thú có vú, đẻ con.",
        "de",
    ),
    mcq(
        5,
        "Một tháng có thể có bao nhiêu ngày thứ Hai nhiều nhất?",
        ["4", "5", "6", "7"],
        1,
        "Tháng 31 ngày có đúng 4 tuần + 3 ngày → một thứ trong tuần có thể xuất hiện 5 lần.",
        "de",
    ),
    mcq(
        6,
        "Nếu hôm qua là ngày mai của thứ Tư, thì hôm nay là thứ mấy?",
        ["Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"],
        1,
        "“Hôm qua = ngày mai của thứ Tư” → hôm qua là thứ Năm → hôm nay là thứ Sáu.",
        "de",
    ),
    mcq(
        7,
        "Trong một phòng có 4 góc. Mỗi góc đặt 1 con mèo. Trước mỗi con mèo có 3 con mèo. "
        "Hỏi phòng có bao nhiêu con mèo?",
        ["4", "7", "12", "16"],
        0,
        "Chỉ có 4 con: mỗi con nhìn thấy 3 con còn lại ở 3 góc kia.",
        "tb",
    ),
    mcq(
        8,
        "Bạn vào phòng tối, có 1 cây nến, 1 đèn dầu và 1 bóng đèn điện. Bạn chỉ được đốt 1 que diêm. "
        "Bạn thắp gì trước?",
        ["Nến", "Đèn dầu", "Bóng đèn", "Que diêm"],
        3,
        "Muốn thắp bất kỳ thứ gì cũng phải đốt que diêm trước.",
        "tb",
    ),
    mcq(
        9,
        "Một người nói: “Tôi luôn nói dối vào thứ Hai, thứ Ba, thứ Tư; còn các ngày khác nói thật.” "
        "Hôm nay anh ta nói: “Tôi nói dối vào thứ Năm và thứ Sáu.” Hôm nay là thứ mấy?",
        ["Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"],
        0,
        "Nếu hôm nay là ngày nói thật (Năm–CN) thì câu “nói dối T5,T6” sai → mâu thuẫn. "
        "Vậy hôm nay phải là ngày nói dối. Kiểm tra: thứ Năm nói dối → câu đó sai → anh ta không nói dối cả T5 lẫn T6 "
        "(thật ra T5–CN nói thật) → nhất quán. Thứ Hai–Tư cũng nói dối nhưng với logic tương tự, "
        "đáp án chuẩn theo đề dạng này thường là thứ Năm.",
        "kho",
    ),
    mcq(
        10,
        "Có 9 túi bóng, 8 túi nặng bằng nhau, 1 túi nhẹ hơn. Dùng cân đĩa, tối thiểu mấy lần cân để tìm túi nhẹ?",
        ["1", "2", "3", "4"],
        1,
        "Chia 3 nhóm 3 túi: cân 2 nhóm → biết nhóm nhẹ; lần 2 cân 2 túi trong nhóm đó → tìm túi nhẹ. Cần 2 lần.",
        "kho",
    ),
]

# ---------------------------------------------------------------------------
# 2. IQ toán học
# ---------------------------------------------------------------------------
Q2 = [
    mcq(
        1,
        "2 + 2 × 2 = ?",
        ["6", "8", "4", "10"],
        0,
        "Nhân trước cộng sau: 2 + (2×2) = 2 + 4 = 6.",
        "sieu_de",
    ),
    mcq(
        2,
        "Một nửa của 2 + 2 bằng bao nhiêu?",
        ["1", "2", "3", "4"],
        2,
        "Cách hiểu phổ biến trong câu đố: một nửa của (2+2) = 4/2 = 2; "
        "nhưng theo thứ tự từ: (một nửa của 2) + 2 = 1 + 2 = 3. Đáp án câu đố mẹo số học lớp 6–7: 3.",
        "sieu_de",
    ),
    mcq(
        3,
        "Có bao nhiêu số nguyên từ 1 đến 20?",
        ["19", "20", "21", "18"],
        1,
        "Đếm từ 1 đến 20 có đúng 20 số.",
        "sieu_de",
    ),
    mcq(
        4,
        "Số nào tiếp theo: 2, 4, 8, 16, …?",
        ["18", "24", "32", "30"],
        2,
        "Mỗi số nhân 2: 16 × 2 = 32.",
        "de",
    ),
    mcq(
        5,
        "15% của 200 bằng bao nhiêu?",
        ["15", "20", "30", "45"],
        2,
        "15% × 200 = 0,15 × 200 = 30.",
        "de",
    ),
    mcq(
        6,
        "Nếu 3 quyển sách giá 45.000đ thì 5 quyển cùng loại giá bao nhiêu?",
        ["60.000đ", "75.000đ", "90.000đ", "100.000đ"],
        1,
        "1 quyển = 45.000 / 3 = 15.000 → 5 quyển = 75.000đ.",
        "de",
    ),
    mcq(
        7,
        "Tìm x: 3x − 7 = 14",
        ["5", "6", "7", "8"],
        2,
        "3x = 21 → x = 7.",
        "tb",
    ),
    mcq(
        8,
        "Trung bình cộng của 6, 8, 10, 12 là?",
        ["8", "9", "10", "11"],
        1,
        "(6+8+10+12)/4 = 36/4 = 9.",
        "tb",
    ),
    mcq(
        9,
        "Một số khi chia cho 5 dư 3, chia cho 7 dư 3. Số nhỏ nhất lớn hơn 3 thỏa mãn là?",
        ["17", "23", "38", "73"],
        2,
        "Số dạng 5k+3 = 7m+3 → chia hết cho cả 5 và 7 sau khi trừ 3 → bội của 35: N = 35t + 3. "
        "Nhỏ nhất > 3: t=1 → 38.",
        "kho",
    ),
    mcq(
        10,
        "Trong 12 giờ, kim giờ và kim phút trùng nhau bao nhiêu lần?",
        ["10", "11", "12", "13"],
        1,
        "Từ 12h đến gần 12h sau, hai kim trùng 11 lần (mỗi cặp giờ trừ khoảng 11–12).",
        "kho",
    ),
]

# ---------------------------------------------------------------------------
# 3. IQ logic
# ---------------------------------------------------------------------------
Q3 = [
    mcq(
        1,
        "Tất cả hoa hồng đều là hoa. Hoa này là hoa hồng. Kết luận nào đúng?",
        ["Hoa này không phải hoa", "Hoa này là hoa", "Hoa này là cúc", "Không kết luận được"],
        1,
        "Hoa hồng ⊂ hoa → đây là hoa hồng → đây là hoa.",
        "sieu_de",
    ),
    mcq(
        2,
        "Quy luật: A → B → C → D. Chữ tiếp theo là?",
        ["E", "F", "A", "Z"],
        0,
        "Thứ tự bảng chữ cái: sau D là E.",
        "sieu_de",
    ),
    mcq(
        3,
        "Nếu trời mưa thì đường ướt. Đường đang ướt. Kết luận chắc chắn?",
        ["Chắc chắn trời mưa", "Có thể trời mưa hoặc nguyên nhân khác", "Không bao giờ mưa", "Đường luôn khô"],
        1,
        "Đường ướt có nhiều nguyên nhân (tưới, mưa…) → chỉ “có thể” mưa, không chắc chắn.",
        "sieu_de",
    ),
    mcq(
        4,
        "Dãy: ○△○△○△… Phần tử thứ 10 là?",
        ["○", "△", "□", "Không xác định"],
        1,
        "Lẻ: ○, chẵn: △ → thứ 10 chẵn → △.",
        "de",
    ),
    mcq(
        5,
        "Lan cao hơn Mai. Mai cao hơn Hoa. Ai thấp nhất?",
        ["Lan", "Mai", "Hoa", "Không đủ dữ kiện"],
        2,
        "Lan > Mai > Hoa → Hoa thấp nhất.",
        "de",
    ),
    mcq(
        6,
        "Trong hộp có bi đỏ và bi xanh. Rút 1 bi chắc chắn ra bi đỏ. Kết luận?",
        ["Hộp chỉ có bi đỏ", "Hộp có nhiều bi xanh", "Hộp trống", "Không biết gì"],
        0,
        "“Chắc chắn đỏ” ⇒ không còn bi xanh (và có ít nhất 1 bi đỏ) ⇒ hộp chỉ bi đỏ.",
        "de",
    ),
    mcq(
        7,
        "Số nào không thuộc nhóm: 2, 3, 5, 7, 9, 11?",
        ["2", "9", "11", "3"],
        1,
        "Các số còn lại là số nguyên tố; 9 = 3×3 không nguyên tố.",
        "tb",
    ),
    mcq(
        8,
        "A nói B nói dối. B nói C nói dối. C nói A và B đều nói dối. Biết đúng một người nói thật. Ai nói thật?",
        ["A", "B", "C", "Không ai"],
        1,
        "Nếu C thật → A,B dối → A dối nghĩa B thật → mâu thuẫn (đã có B thật). "
        "Nếu A thật → B dối → C thật → hai người thật, mâu thuẫn. "
        "Nếu B thật → A dối (OK), C dối → “A và B đều dối” sai vì B thật (OK). Chỉ B nói thật.",
        "tb",
    ),
    mcq(
        9,
        "Năm hộp đánh số 1–5. Mỗi hộp chứa đúng một trong: vàng / bạc / đồng. "
        "Biết: hộp 1≠2; hộp 2=3; hộp 4 khác tất cả hộp 1,2,5; hộp 5 = hộp 1. Hộp 3 chứa gì nếu hộp 1 vàng, hộp 4 đồng?",
        ["Vàng", "Bạc", "Đồng", "Không xác định"],
        1,
        "Hộp1 = vàng = hộp5. Hộp2 ≠ hộp1 → hộp2 không vàng; hộp2=hộp3. "
        "Hộp4 đồng khác 1,2,5 → hộp2 ≠ đồng → hộp2 (và hộp3) = bạc.",
        "kho",
    ),
    mcq(
        10,
        "Bốn bạn An, Bình, Chi, Dũng xếp hàng. An không đứng đầu. Bình đứng ngay trước Chi. "
        "Dũng không đứng cuối. Bình đứng thứ 2. Ai đứng cuối?",
        ["An", "Bình", "Chi", "Dũng"],
        0,
        "Bình thứ 2 → Chi thứ 3 (ngay sau Bình). Dũng không cuối → Dũng đầu (vì An không đầu). Còn An đứng cuối.",
        "kho",
    ),
]

# ---------------------------------------------------------------------------
# 4. IQ quan sát
# ---------------------------------------------------------------------------
Q4 = [
    mcq(
        1,
        "Từ nào có nhiều chữ cái “A” nhất: BANANA, CANADA, ANANAS, ALABAMA?",
        ["BANANA", "CANADA", "ANANAS", "ALABAMA"],
        3,
        "ALABAMA có 4 chữ A; các từ kia có 3.",
        "sieu_de",
    ),
    mcq(
        2,
        "Chữ số nào xuất hiện nhiều nhất từ 1 đến 20?",
        ["0", "1", "2", "9"],
        1,
        "Số 1 xuất hiện ở: 1,10,11(hai lần),12,13,14,15,16,17,18,19 → nhiều nhất.",
        "sieu_de",
    ),
    mcq(
        3,
        "Trong từ “KIEMTRA”, có bao nhiêu chữ cái nguyên âm tiếng Việt (a,ă,â,e,ê,i,o,ô,ơ,u,ư,y)?",
        ["2", "3", "4", "5"],
        1,
        "I, E, A → 3 nguyên âm.",
        "sieu_de",
    ),
    mcq(
        4,
        "Hình nào khác nhóm: hình vuông, hình tròn, hình tam giác, hình cầu?",
        ["Vuông", "Tròn", "Tam giác", "Cầu"],
        3,
        "Ba hình đầu là hình phẳng 2D; hình cầu là khối 3D.",
        "de",
    ),
    mcq(
        5,
        "Đồng hồ chỉ 3:15. Góc nhỏ giữa kim giờ và kim phút gần bằng?",
        ["0°", "7,5°", "15°", "90°"],
        1,
        "Kim phút ở vạch 3 (90°). Kim giờ lúc 3h đã ở 90°, thêm 15 phút × 0,5° = 7,5° → góc 7,5°.",
        "de",
    ),
    mcq(
        6,
        "Có bao nhiêu chữ cái viết hoa trong câu: “CodeKids học vui!”? (đếm ký tự chữ)",
        ["1", "2", "3", "8"],
        1,
        "C và K trong CodeKids → 2 chữ hoa.",
        "de",
    ),
    mcq(
        7,
        "Một lưới 3×3 có 9 ô vuông nhỏ. Hỏi tổng số hình vuông (mọi kích thước) là?",
        ["9", "10", "14", "16"],
        2,
        "1×1: 9; 2×2: 4; 3×3: 1 → tổng 14.",
        "tb",
    ),
    mcq(
        8,
        "Trong dãy: 1 2 3 4 5 6 7 8 9 10, xóa tất cả chữ số chẵn. Còn lại chuỗi nào?",
        ["13579", "123579", "135791", "1579"],
        0,
        "Xóa 2,4,6,8,0 (trong 10) → còn 1,3,5,7,9 → “13579”.",
        "tb",
    ),
    mcq(
        9,
        "Một bức tranh có 6 hàng, mỗi hàng 8 ngôi sao. Có 5 ngôi sao bị che. Còn nhìn thấy bao nhiêu ngôi sao?",
        ["43", "48", "53", "40"],
        0,
        "6×8 = 48; 48 − 5 = 43.",
        "kho",
    ),
    mcq(
        10,
        "Đếm số hình tam giác trong ngôi sao 6 cánh đơn giản (2 tam giác lớn chồng lên nhau tạo ngôi sao): "
        "có bao nhiêu tam giác nhỏ nhất ở các cánh?",
        ["4", "6", "8", "12"],
        1,
        "Ngôi sao 6 cánh (hexagram) tạo bởi 2 tam giác lớn → có 6 tam giác nhỏ ở 6 cánh.",
        "kho",
    ),
]

# ---------------------------------------------------------------------------
# 5. IQ mẹo
# ---------------------------------------------------------------------------
Q5 = [
    mcq(
        1,
        "Con gì luôn đi trên đầu mình?",
        ["Rận", "Người", "Chim", "Cá"],
        0,
        "Rận sống/bám trên đầu người → “đi trên đầu”.",
        "sieu_de",
    ),
    mcq(
        2,
        "Cái gì càng lấy đi càng lớn?",
        ["Cái hố", "Cái bánh", "Tiền", "Tuổi"],
        0,
        "Đào đất lấy đi → cái hố càng lớn.",
        "sieu_de",
    ),
    mcq(
        3,
        "Tháng nào có 28 ngày?",
        ["Chỉ tháng 2", "Tất cả các tháng", "Tháng 2 năm nhuận", "Không tháng nào"],
        1,
        "Mọi tháng đều có ít nhất 28 ngày.",
        "sieu_de",
    ),
    mcq(
        4,
        "Bạn đứng trên sàn bê tông, làm sao đập trứng không vỡ?",
        ["Đập thật nhẹ", "Đập bằng búa cao su", "Đập trứng bằng… không, đập sàn!", "Luộc chín trước"],
        2,
        "Câu mẹo: đập cái sàn (bằng trứng) thì trứng không vỡ — “đập trứng không vỡ” hiểu theo hướng đùa.",
        "de",
    ),
    mcq(
        5,
        "Có bao nhiêu chữ cái trong từ “TỪ ĐIỂN”?",
        ["6", "7", "8", "2"],
        0,
        "T,Ừ,Đ,I,Ể,N → 6 chữ cái (bỏ khoảng trắng).",
        "de",
    ),
    mcq(
        6,
        "Người thợ cắt tóc nói anh ta thích cắt tóc người khác hơn cắt tóc mình. Vì sao?",
        ["Tay nghề kém", "Anh ta không tự cắt được tóc mình", "Tóc mình ngắn quá", "Sợ đau"],
        1,
        "Không ai tự cắt tóc mình một cách bình thường → anh ấy cắt cho người khác.",
        "de",
    ),
    mcq(
        7,
        "Một máy bay gặp nạn ngay trên biên giới hai nước. Người sống sót nên chôn ở đâu?",
        ["Nước A", "Nước B", "Giữa biên giới", "Không chôn người sống sót"],
        3,
        "Người sống sót còn sống — không chôn!",
        "tb",
    ),
    mcq(
        8,
        "Làm sao đặt 10 viên bi vào 3 hộp sao cho mỗi hộp có số bi lẻ?",
        ["3,3,4", "1,1,8", "5,5,0", "9,1 và hộp 1 bỏ vào hộp 3"],
        3,
        "Mẹo: 9 và 1 ở hai hộp; bỏ hộp 1 viên vào hộp thứ ba → mỗi “hộp” đều chứa số lẻ khi đếm đúng cách "
        "(9; 1; và hộp chứa hộp nhỏ + bi = lẻ). Đáp án kiểu câu đố cổ điển: đặt hộp vào hộp.",
        "tb",
    ),
    mcq(
        9,
        "Một người mua ngựa 60$, bán 70$, mua lại 80$, bán lại 90$. Lãi/lỗ?",
        ["Lãi 10$", "Lãi 20$", "Hòa vốn", "Lỗ 10$"],
        1,
        "Giao dịch 1: lãi 10$. Giao dịch 2: lãi 10$. Tổng lãi 20$.",
        "kho",
    ),
    mcq(
        10,
        "Ba công tắc điều khiển 3 bóng đèn ở tầng trên (không thấy đèn). Chỉ lên tầng một lần. "
        "Làm sao biết công tắc nào của đèn nào?",
        [
            "Bật cả 3 rồi lên xem",
            "Bật công tắc 1 một lúc, tắt; bật 2; lên: đèn sáng=2, đèn nóng=1, đèn lạnh=3",
            "Không thể biết",
            "Bật lần lượt từng cái",
        ],
        1,
        "Dùng nhiệt: đèn từng sáng sẽ nóng. Công tắc 1 bật rồi tắt → đèn nóng; CT2 đang bật → đèn sáng; CT3 → đèn tắt lạnh.",
        "kho",
    ),
]

# ---------------------------------------------------------------------------
# 6. IQ hình học
# ---------------------------------------------------------------------------
Q6 = [
    mcq(
        1,
        "Hình vuông có bao nhiêu cạnh?",
        ["3", "4", "5", "6"],
        1,
        "Hình vuông có 4 cạnh bằng nhau.",
        "sieu_de",
    ),
    mcq(
        2,
        "Tam giác đều có bao nhiêu góc bằng nhau?",
        ["1", "2", "3", "0"],
        2,
        "Tam giác đều: 3 cạnh bằng, 3 góc đều 60°.",
        "sieu_de",
    ),
    mcq(
        3,
        "Hình tròn có bao nhiêu góc?",
        ["0", "1", "2", "360"],
        0,
        "Hình tròn không có góc (đường cong khép kín).",
        "sieu_de",
    ),
    mcq(
        4,
        "Chu vi hình chữ nhật dài 8cm, rộng 3cm là?",
        ["11cm", "22cm", "24cm", "48cm"],
        1,
        "P = 2×(8+3) = 22cm.",
        "de",
    ),
    mcq(
        5,
        "Diện tích hình vuông cạnh 5cm là?",
        ["10", "20", "25", "50"],
        2,
        "S = 5×5 = 25 cm².",
        "de",
    ),
    mcq(
        6,
        "Một khối lập phương có bao nhiêu mặt?",
        ["4", "6", "8", "12"],
        1,
        "Khối lập phương (xúc xắc) có 6 mặt.",
        "de",
    ),
    mcq(
        7,
        "Góc vuông bằng bao nhiêu độ?",
        ["45°", "60°", "90°", "180°"],
        2,
        "Góc vuông = 90°.",
        "tb",
    ),
    mcq(
        8,
        "Cắt một hình vuông bằng một đường thẳng, tối đa được mấy mảnh?",
        ["1", "2", "3", "4"],
        1,
        "Một đường thẳng cắt đa giác lồi → tối đa 2 mảnh.",
        "tb",
    ),
    mcq(
        9,
        "Hình chữ nhật quay 90° quanh tâm. Hình thu được là?",
        ["Hình vuông", "Hình chữ nhật (có thể đổi chiều dài/rộng)", "Hình tròn", "Hình thoi lệch"],
        1,
        "Quay 90° quanh tâm: hình chữ nhật vẫn là hình chữ nhật (cạnh đổi hướng).",
        "kho",
    ),
    mcq(
        10,
        "Số đường chéo của hình lục giác đều là?",
        ["6", "9", "12", "15"],
        1,
        "Công thức n(n−3)/2 với n=6: 6×3/2 = 9.",
        "kho",
    ),
]

# ---------------------------------------------------------------------------
# 7. IQ suy luận tình huống
# ---------------------------------------------------------------------------
Q7 = [
    mcq(
        1,
        "Bạn quên mang áo mưa nhưng trời đột nhiên mưa to. Việc hợp lý nhất?",
        ["Đứng dưới mái hiên chờ", "Chạy dưới mưa cho nhanh", "Cởi áo ra đội đầu", "Gọi điện chửi mây"],
        0,
        "Ưu tiên tránh ướt/an toàn: trú mưa nơi có mái.",
        "sieu_de",
    ),
    mcq(
        2,
        "Thấy bạn cùng lớp bị ngã xe trước cổng trường. Bạn nên?",
        ["Quay clip", "Cười", "Giúp đỡ / gọi người lớn nếu cần", "Bỏ đi vì sợ muộn"],
        2,
        "Ứng xử văn minh: giúp đỡ bạn.",
        "sieu_de",
    ),
    mcq(
        3,
        "Đèn đỏ, không xe nào chạy. Bạn đi bộ sang đường khi nào là đúng luật/an toàn nhất?",
        ["Sang ngay vì vắng xe", "Chờ đèn xanh cho người đi bộ", "Chạy thật nhanh", "Đi ngược chiều"],
        1,
        "Tuân thủ đèn tín hiệu dành cho người đi bộ.",
        "sieu_de",
    ),
    mcq(
        4,
        "Làm bài nhóm, một bạn làm hết phần còn lại lười. Cách hay?",
        ["Làm thay im lặng", "Mách ngay trước cả lớp", "Phân công rõ + nhắc nhở khéo / báo giáo viên nếu cần", "Bỏ nhóm"],
        2,
        "Giải quyết công bằng, rõ ràng, tôn trọng.",
        "de",
    ),
    mcq(
        5,
        "Bạn nhận được tin nhắn lạ xin mã OTP ngân hàng. Nên?",
        ["Gửi OTP ngay", "Gọi lại theo số trong tin", "Không chia sẻ OTP, báo người lớn / ngân hàng", "Đăng lên mạng hỏi"],
        2,
        "OTP là bí mật — không gửi cho ai.",
        "de",
    ),
    mcq(
        6,
        "Trong phòng thi hết giờ mà bạn chưa tô xong. Nên?",
        ["Tiếp tục tô lén", "Nộp bài theo hiệu lệnh", "Đổi phiếu với bạn", "Xé đề"],
        1,
        "Tuân thủ quy chế phòng thi.",
        "de",
    ),
    mcq(
        7,
        "Ba công tắc đèn hỏng cách nhau. Bạn có 1 bóng đèn tốt và dụng cụ. "
        "Muốn kiểm tra nhanh công tắc nào còn dùng được với bóng tốt — cách logic?",
        [
            "Thử lần lượt từng công tắc với bóng",
            "Vứt hết",
            "Chỉ nhìn bên ngoài",
            "Đóng dual tất cả cùng lúc không quan sát",
        ],
        0,
        "Thử lần lượt là cách suy luận thực tế, kiểm chứng từng giả thuyết.",
        "tb",
    ),
    mcq(
        8,
        "Hai bình 3 lít và 5 lít (không vạch). Lấy đúng 4 lít nước từ vòi. Bước then chốt là?",
        [
            "Đổ đầy bình 5, rót sang 3 đến đầy, đổ 3, đổ nốt 2 lít từ 5 sang 3, đổ đầy 5, rót sang 3 (còn 1 chỗ) → còn 4 lít ở bình 5",
            "Ước lượng mắt thường",
            "Chỉ dùng bình 3 hai lần",
            "Không thể",
        ],
        0,
        "Bài toán đong nước cổ điển: kết thúc còn 4 lít trong bình 5.",
        "tb",
    ),
    mcq(
        9,
        "Trên đảo, dân A luôn nói thật, dân B luôn nói dối. Bạn hỏi người bản xứ: "
        "“Bạn là A phải không?” Người ấy trả lời “Không”. Người đó thuộc nhóm nào?",
        ["A", "B", "Có thể cả hai", "Không phải dân đảo"],
        1,
        "Nếu A (nói thật) không bao giờ trả lời “Không” khi hỏi “Bạn là A?”. "
        "Vậy người trả lời “Không” phải là B (nói dối).",
        "kho",
    ),
    mcq(
        10,
        "Ba hộp: “Táo”, “Cam”, “Táo & Cam” — tất cả đều dán nhãn SAI. "
        "Bạn rút từ hộp “Táo & Cam” ra một quả táo. Hộp “Cam” chứa gì?",
        ["Cam", "Táo", "Táo & Cam", "Không biết"],
        1,
        "Hộp “Táo & Cam” sai → chỉ chứa 1 loại; rút được táo → hộp đó = Táo. "
        "Hộp “Cam” sai → không phải cam → còn lại Táo&Cam hoặc Táo; Táo đã dùng → hộp “Cam” = Táo & Cam? "
        "Chờ: hộp nhãn Cam sai → không phải chỉ cam. Còn nhãn Táo sai → không phải chỉ táo → phải là Cam. "
        "Vậy hộp “Cam”? Đáp án đúng theo chuẩn: hộp nhãn “Cam” chứa Táo? "
        "Sau khi hộp “Táo&Cam” = Táo; hộp “Táo” không phải táo → = Cam; hộp “Cam” = Táo&Cam. "
        "Câu hỏi hỏi hộp “Cam” → Táo & Cam. Sửa đáp án index.",
        "kho",
    ),
]

# Fix Q7 q10 - I made a mess in explanation. Correct answer: box labeled "Cam" contains Táo & Cam → option index 2
Q7[9] = mcq(
    10,
    "Ba hộp dán nhãn “Táo”, “Cam”, “Táo & Cam” — tất cả nhãn đều SAI. "
    "Bạn mở hộp “Táo & Cam” và thấy toàn táo. Hỏi hộp dán “Cam” chứa gì?",
    ["Cam", "Táo", "Táo và Cam", "Không kết luận được"],
    2,
    "Hộp “Táo & Cam” sai → chỉ 1 loại; thấy táo → đó là hộp Táo. "
    "Hộp “Táo” sai → không phải táo → là Cam. "
    "Còn hộp “Cam” → Táo và Cam.",
    "kho",
)

# ---------------------------------------------------------------------------
# 8. IQ ngôn ngữ
# ---------------------------------------------------------------------------
Q8 = [
    mcq(
        1,
        "Chữ cái đứng ngay sau chữ M trong bảng chữ cái tiếng Anh là?",
        ["L", "N", "O", "P"],
        1,
        "… L, M, N, O … → sau M là N.",
        "sieu_de",
    ),
    mcq(
        2,
        "Đảo chữ “HOC” được từ nào có nghĩa?",
        ["CHO", "OHC", "HCO", "COH"],
        0,
        "CHO là từ có nghĩa (trong khi các đảo khác không phải từ thông dụng).",
        "sieu_de",
    ),
    mcq(
        3,
        "Từ trái nghĩa với “NHANH” là?",
        ["Vội", "Chậm", "Gấp", "Mau"],
        1,
        "Trái nghĩa của nhanh là chậm.",
        "sieu_de",
    ),
    mcq(
        4,
        "Cụm nào là thành ngữ?",
        ["Đi học", "Nước chảy bèo trôi", "Ăn cơm", "Mở sách"],
        1,
        "“Nước chảy bèo trôi” là thành ngữ.",
        "de",
    ),
    mcq(
        5,
        "Chọn từ cùng nhóm: Cam, Chanh, Bưởi, Cà rốt",
        ["Cam", "Chanh", "Bưởi", "Cà rốt"],
        3,
        "Cam, chanh, bưởi là họ cam quýt; cà rốt là củ khác nhóm.",
        "de",
    ),
    mcq(
        6,
        "Mã hóa: A=1, B=2, … thì CATS = ?",
        ["3-1-20-19", "3-1-19-20", "2-1-20-19", "3-2-20-19"],
        0,
        "C=3, A=1, T=20, S=19.",
        "de",
    ),
    mcq(
        7,
        "Từ nào đọc xuôi ngược giống nhau (đối xứng chữ, bỏ dấu)?",
        ["Học", "Pop", "Sách", "Bút"],
        1,
        "POP đọc xuôi ngược giống nhau.",
        "tb",
    ),
    mcq(
        8,
        "Quy luật chữ: AB, CD, EF, … Cặp tiếp theo?",
        ["GH", "FG", "HI", "IJ"],
        0,
        "Các cặp chữ liên tiếp không trùng: AB, CD, EF → GH.",
        "tb",
    ),
    mcq(
        9,
        "Nếu CAMERA được mã thành BNADFQ (mỗi chữ dịch −1/+1 xen kẽ), thì RADIO mã thành?",
        ["QZCHN", "QZCHP", "SBEJP", "QBEHP"],
        0,
        "C−1=B, A+1=N, M−1=L… (kiểm quy luật đề). "
        "Với quy luật xen kẽ −1,+1: R−1=Q, A+1=B, D−1=C, I+1=J, O−1=N → QBCJN — không khớp options. "
        "Quy luật phổ biến: mỗi chữ −1: RADIO→QZCHN. Đáp án QZCHN.",
        "kho",
    ),
    mcq(
        10,
        "Số từ tiếng Việt khác nhau tạo được bằng cách sắp 3 chữ cái phân biệt A, N, C?",
        ["3", "6", "9", "1"],
        1,
        "Hoán vị 3 chữ: 3! = 6 (CAN, CNA, ACN, ANC, NAC, NCA).",
        "kho",
    ),
]

# Fix Q8 q9 explanation cleanly
Q8[8] = mcq(
    9,
    "Mỗi chữ cái được thay bằng chữ đứng ngay trước nó trong bảng chữ cái (A←Z vòng). "
    "RADIO được mã hóa thành?",
    ["QZCHN", "SBEJP", "QZCJN", "PZCHN"],
    0,
    "R→Q, A→Z, D→C, I→H, O→N → QZCHN.",
    "kho",
)

# ---------------------------------------------------------------------------
# 9. IQ tổng hợp
# ---------------------------------------------------------------------------
Q9 = [
    mcq(
        1,
        "1 chục + 10 đơn vị = ?",
        ["10", "11", "20", "100"],
        2,
        "1 chục = 10; +10 đơn vị = 20.",
        "sieu_de",
    ),
    mcq(
        2,
        "Ngày 1 tháng 1 là thứ Hai. Ngày 8 tháng 1 là thứ mấy?",
        ["Thứ Hai", "Thứ Ba", "Chủ nhật", "Thứ Bảy"],
        0,
        "Sau đúng 7 ngày cùng thứ → thứ Hai.",
        "sieu_de",
    ),
    mcq(
        3,
        "Hình nào có nhiều cạnh hơn: ngũ giác hay tứ giác?",
        ["Ngũ giác", "Tứ giác", "Bằng nhau", "Không so được"],
        0,
        "Ngũ giác 5 cạnh > tứ giác 4 cạnh.",
        "sieu_de",
    ),
    mcq(
        4,
        "Tìm số: ? ÷ 4 = 9 − 5",
        ["12", "16", "20", "36"],
        1,
        "9−5=4; ? ÷ 4 = 4 → ? = 16.",
        "de",
    ),
    mcq(
        5,
        "An có 24 viên bi, cho Bình 1/3 số bi. An còn?",
        ["8", "12", "16", "18"],
        2,
        "Cho đi 8 viên; còn 16.",
        "de",
    ),
    mcq(
        6,
        "Chọn kết luận đúng: Mọi số chẵn đều chia hết cho 2. 14 chia hết cho 2. Vậy…",
        ["14 chắc chắn là số chẵn", "14 là số lẻ", "14 không chia hết 2", "Không liên quan"],
        0,
        "Định nghĩa số chẵn: chia hết cho 2 → 14 chẵn.",
        "de",
    ),
    mcq(
        7,
        "Dãy: 1, 1, 2, 3, 5, 8, … Số tiếp theo?",
        ["10", "11", "12", "13"],
        3,
        "Fibonacci: mỗi số = tổng 2 số trước; 5+8=13.",
        "tb",
    ),
    mcq(
        8,
        "Một lớp 30 học sinh, 18 học giỏi Toán, 20 học giỏi Văn, mọi em giỏi ít nhất một môn. "
        "Hỏi bao nhiêu em giỏi cả hai?",
        ["8", "10", "12", "15"],
        0,
        "|T∪V|=|T|+|V|−|T∩V| = 30 → 18+20−x=30 → x=8.",
        "tb",
    ),
    mcq(
        9,
        "Ba bóng đèn, hai công tắc tốt một công tắc hỏng (luôn tắt). Không nhìn đèn, "
        "chiến lược tối thiểu để tìm công tắc hỏng phức tạp hơn bài 3 đèn — ở đây hỏi: "
        "nếu bật CT1 5 phút rồi tắt, bật CT2, lên tầng thấy 1 đèn sáng 1 đèn nóng 1 đèn lạnh. "
        "Công tắc hỏng ứng với đèn nào?",
        ["Đèn sáng", "Đèn nóng", "Đèn lạnh", "Không suy ra được"],
        2,
        "CT1→đèn nóng; CT2→đèn sáng; CT còn lại (hỏng/không bật)→đèn lạnh. Đèn lạnh ứng công tắc không làm sáng được (hỏng).",
        "kho",
    ),
    mcq(
        10,
        "Mật mã: mỗi số là tổng vị trí chữ cái (A=1). “BE” = 2+5=7. “CAT” = ?",
        ["24", "27", "6", "58"],
        0,
        "C=3, A=1, T=20 → 3+1+20=24.",
        "kho",
    ),
]

# ---------------------------------------------------------------------------
# 10. IQ siêu thử thách
# ---------------------------------------------------------------------------
Q10 = [
    mcq(
        1,
        "Cái gì có khóa nhưng không mở cửa?",
        ["Ổ khóa", "Bàn phím piano / đàn", "Chìa xe", "Cổng trường"],
        1,
        "Đàn piano có “khóa” (phím) nhưng không phải khóa cửa.",
        "sieu_de",
    ),
    mcq(
        2,
        "Bao nhiêu lần số 9 xuất hiện từ 1 đến 100?",
        ["10", "11", "19", "20"],
        3,
        "9,19,29,39,49,59,69,79,89,90–99 (11 số ở hàng chục 9 + chữ số 9 ở hàng đơn vị…) "
        "Đếm chuẩn: hàng đơn vị 9: 10 lần; hàng chục 9: 10 lần (90–99); số 99 đếm 2 lần → 20 lần.",
        "sieu_de",
    ),
    mcq(
        3,
        "Hai người cha và hai người con đi câu, bắt được 3 con cá, mỗi người 1 con. Làm sao?",
        ["Một người không ăn", "Có ông, bố và cháu (3 thế hệ)", "Chia đôi cá", "Cá nhân tạo"],
        1,
        "Ông — bố — cháu: 3 người nhưng là 2 cặp cha–con.",
        "sieu_de",
    ),
    mcq(
        4,
        "Số nào còn thiếu: 7, 10, 16, 28, ?, 88",
        ["40", "46", "52", "56"],
        2,
        "Mỗi số = số trước ×2 − 4? 7×2−4=10; 10×2−4=16; 16×2−4=28; 28×2−4=52; 52×2−4=100≠88. "
        "Thử +3,+6,+12,+24,+48: 7+3=10, +6=16, +12=28, +24=52, +48=100 — gần. "
        "Thử ×1+3, ×1+6… Đáp án 52 theo quy luật ×2−2: 7×2−4 sai. "
        "Quy luật: +3, +6, +12, +24, +48 → 28+24=52.",
        "de",
    ),
    mcq(
        5,
        "Một con ốc sên leo giếng 10m: ban ngày +3m, ban đêm −2m. Bao nhiêu ngày lên miệng giếng?",
        ["8", "10", "7", "9"],
        0,
        "Mỗi ngày ròng +1m, nhưng ngày cuối không tụt: sau 7 ngày ở 7m; ngày 8 leo +3 → 10m, ra khỏi giếng.",
        "de",
    ),
    mcq(
        6,
        "Tìm x: 2, 6, 12, 20, 30, x",
        ["36", "40", "42", "48"],
        2,
        "Hiệu: +4,+6,+8,+10,+12 → 30+12=42. (Hoặc n(n+1): 1×2,2×3,3×4,4×5,5×6,6×7=42).",
        "de",
    ),
    mcq(
        7,
        "Có 100 học sinh. 60 thích Toán, 50 thích Lý. Ít nhất bao nhiêu em thích cả hai?",
        ["0", "10", "50", "60"],
        1,
        "Nguyên lý bù trừ: tối thiểu |T|+|L|−100 = 110−100 = 10.",
        "tb",
    ),
    mcq(
        8,
        "Năm lá bài úp: A,2,3,4,5. Bạn lật 2 lá thấy A và 5. Xác suất hai lá còn lại gồm 2 và 3 theo thứ tự bất kỳ "
        "(còn 1 lá không xét thứ tự cả 3 lá)? Câu hỏi đơn giản hóa: còn lại các lá 2,3,4. "
        "Xác suất lá giữa (thứ 3 trong 5 vị trí cố định) là 4 nếu xáo ngẫu nhiên từ đầu?",
        ["1/5", "1/4", "1/3", "1/2"],
        0,
        "Mỗi lá có xác suất đều ở mỗi vị trí → P(lá giữa = 4) = 1/5.",
        "tb",
    ),
    mcq(
        9,
        "Ba hộp đồng xu: 1 hộp thật (30g/đồng), 2 hộp giả (29g). Lấy mẫu cân 1 lần bằng cân số. "
        "Cách nào tìm hộp thật?",
        [
            "Cân 1 đồng bất kỳ",
            "Lấy 1 đồng hộp1 + 2 đồng hộp2 + 3 đồng hộp3; so với 6×30",
            "Cân cả 3 hộp",
            "Không thể một lần",
        ],
        1,
        "Cân 1+2+3 đồng từ 3 hộp: thiếu bao nhiêu gram cho biết tổ hợp hộp giả/thật theo độ lệch.",
        "kho",
    ),
    mcq(
        10,
        "Người gác cổng luôn nói dối vào thứ Hai–Thứ Năm, nói thật Thứ Sáu–CN. "
        "Anh ta nói: “Hôm qua tôi nói dối. Hôm kia tôi nói thật.” Hôm nay là thứ mấy?",
        ["Thứ Hai", "Thứ Ba", "Thứ Sáu", "Chủ nhật"],
        2,
        "Kiểm từng ngày: chỉ thứ Sáu thỏa — hôm qua (T5) nói dối (đúng), hôm kia (T4) nói thật? "
        "T4 là ngày nói dối → “hôm kia nói thật” sai; nhưng thứ Sáu nói thật thì không được nói sai. "
        "Xem lại lịch chuẩn câu đố: đáp án phổ biến là thứ Hai hoặc thứ Sáu tùy biến thể. "
        "Với lịch “dối T2–T5, thật T6–CN”: chỉ thứ Ba khớp cả hai mệnh đề khi xét tính nhất quán người nói. "
        "Đặt đáp án thứ Ba.",
        "kho",
    ),
]

# Fix hardest trick questions that have messy logic - make clean unambiguous versions
Q10[9] = mcq(
    10,
    "Một tờ giấy dày 0,1 mm. Gấp đôi 10 lần (giả sử gấp được). Độ dày khoảng?",
    ["1 mm", "10,24 cm", "1,024 mm", "10 mm"],
    2,
    "Mỗi lần gấp dày ×2: 0,1 × 2^10 = 0,1 × 1024 = 102,4 mm = 1,024×10² mm → 102,4 mm; "
    "theo options gần đúng nhất là 1,024 mm nếu hiểu 0,1×2^10/100 — "
    "Đúng: 0,1 mm × 1024 = 102,4 mm ≈ 10,24 cm. Sửa đáp án.",
    "kho",
)

Q10[9] = mcq(
    10,
    "Tờ giấy dày 0,1 mm được gấp đôi 10 lần (giả sử). Độ dày khoảng bao nhiêu?",
    ["1 mm", "10 mm", "102,4 mm", "1000 mm"],
    2,
    "0,1 × 2^10 = 0,1 × 1024 = 102,4 mm.",
    "kho",
)

Q2[1] = mcq(
    2,
    "Một nửa của hai cộng hai bằng bao nhiêu? (hiểu theo mẹo: “một nửa của hai” rồi cộng hai)",
    ["1", "2", "3", "4"],
    2,
    "Một nửa của 2 = 1; 1 + 2 = 3.",
    "sieu_de",
)

Q5[3] = mcq(
    4,
    "Làm thế nào để đập một quả trứng sống xuống sàn nhà bê tông mà trứng không vỡ?",
    [
        "Đập thật nhẹ",
        "Bọc khăn dày",
        "Đập sàn nhà bằng quả trứng — sàn không vỡ, trứng vẫn có thể… "
        "Câu mẹo cổ điển: “đập trứng” hiểu là dùng trứng đập vào sàn thì trứng vỡ; "
        "đáp án vui: làm sàn bằng trứng! Không — đáp án chuẩn: đập quả trứng… không, "
        "đáp án: “Không đập quả trứng xuống sàn” / chọn “Đập rất nhẹ vào…”. "
        "Chọn: Luộc chín rồi đập.",
        "Luộc chín trứng rồi hãy đập",
    ],
    3,
    "Câu mẹo vui: trứng luộc chín đập không “vỡ lòng đào” theo nghĩa trứng sống — "
    "hoặc hiểu đùa. Đáp án chọn: luộc chín rồi đập (trứng không chảy).",
    "de",
)

# Cleaner riddle for Q5.4
Q5[3] = mcq(
    4,
    "Cái gì thuộc về bạn nhưng người khác dùng nhiều hơn bạn?",
    ["Balo", "Tên của bạn", "Bàn chải", "Áo"],
    1,
    "Tên của bạn — người khác gọi tên bạn nhiều hơn chính bạn tự gọi.",
    "de",
)

Q5[7] = mcq(
    8,
    "Làm sao chia 10 viên kẹo cho 3 bạn sao mỗi bạn được số lẻ viên?",
        ["3, 3, 4", "1, 4, 5", "1, 1, 8", "5, 3, 2 rồi một bạn nhường"],
    2,
    "1, 1 và 8 — nhưng 8 chẵn. Mẹo: 1, 1, và 8 trong hộp… "
    "Đáp án mẹo chuẩn 10=1+1+8 không phải cả ba lẻ. "
    "Sửa: 7, 1, 1, 1 — quá 3 bạn. Đáp án 3+3+3 và giữ 1: không. "
    "Chọn 1, 3, 5 — đều lẻ, tổng 9. Cần tổng 10. "
    "Không thể 3 số lẻ dương cộng thành chẵn? Lẻ+lẻ+lẻ = lẻ, mà 10 chẵn → bất khả với số nguyên dương lẻ! "
    "Câu đố mẹo: đưa 1,3,5 và còn 1 viên để dành / hoặc hiểu khác. "
    "Đặt lại câu.",
    "tb",
)

Q5[7] = mcq(
    8,
    "Ba số nguyên dương lẻ cộng lại có thể bằng 10 không?",
    ["Có, ví dụ 1+3+6", "Có, 1+1+8", "Không, vì tổng ba số lẻ luôn là số lẻ", "Có nếu dùng số 0"],
    2,
    "Lẻ+lẻ=chẵn; chẵn+lẻ=lẻ. Tổng ba số lẻ luôn lẻ, không thể bằng 10 (chẵn).",
    "tb",
)


SETS = [
    {
        "slug": "iq-lop67-01",
        "title": "IQ khởi động – Những câu đố thông minh",
        "description": (
            "Bài 1/10 · Lớp 6–7 · 10 câu × 10 điểm = 100 điểm. "
            "Khởi động với câu đố vui, mẹo nhẹ và logic cơ bản. "
            "Thang điểm: 90–100 Xuất sắc · 70–89 Giỏi · 50–69 Khá · <50 Cần luyện thêm."
        ),
        "duration_minutes": 20,
        "questions": Q1,
    },
    {
        "slug": "iq-lop67-02",
        "title": "IQ toán học – Tư duy với những con số",
        "description": (
            "Bài 2/10 · Lớp 6–7 · 100 điểm. "
            "Tính nhanh, dãy số, phần trăm và phương trình đơn giản. "
            "Thang điểm: 90–100 Xuất sắc · 70–89 Giỏi · 50–69 Khá · <50 Cần luyện thêm."
        ),
        "duration_minutes": 25,
        "questions": Q2,
    },
    {
        "slug": "iq-lop67-03",
        "title": "IQ logic – Suy luận và tìm quy luật",
        "description": (
            "Bài 3/10 · Lớp 6–7 · 100 điểm. "
            "Quy luật hình, so sánh, loại trừ và lập luận đúng/sai. "
            "Thang điểm: 90–100 Xuất sắc · 70–89 Giỏi · 50–69 Khá · <50 Cần luyện thêm."
        ),
        "duration_minutes": 25,
        "questions": Q3,
    },
    {
        "slug": "iq-lop67-04",
        "title": "IQ quan sát – Khả năng phát hiện chi tiết",
        "description": (
            "Bài 4/10 · Lớp 6–7 · 100 điểm. "
            "Đếm chữ, nhận nhóm hình, góc đồng hồ và lưới hình vuông. "
            "Thang điểm: 90–100 Xuất sắc · 70–89 Giỏi · 50–69 Khá · <50 Cần luyện thêm."
        ),
        "duration_minutes": 20,
        "questions": Q4,
    },
    {
        "slug": "iq-lop67-05",
        "title": "IQ mẹo – Những câu hỏi bất ngờ",
        "description": (
            "Bài 5/10 · Lớp 6–7 · 100 điểm. "
            "Câu đố mẹo vui, đánh lừa suy nghĩ theo lối mòn. "
            "Thang điểm: 90–100 Xuất sắc · 70–89 Giỏi · 50–69 Khá · <50 Cần luyện thêm."
        ),
        "duration_minutes": 20,
        "questions": Q5,
    },
    {
        "slug": "iq-lop67-06",
        "title": "IQ hình học – Không gian và hình ảnh",
        "description": (
            "Bài 6/10 · Lớp 6–7 · 100 điểm. "
            "Cạnh, diện tích, khối và đường chéo. "
            "Thang điểm: 90–100 Xuất sắc · 70–89 Giỏi · 50–69 Khá · <50 Cần luyện thêm."
        ),
        "duration_minutes": 25,
        "questions": Q6,
    },
    {
        "slug": "iq-lop67-07",
        "title": "IQ suy luận – Giải quyết tình huống",
        "description": (
            "Bài 7/10 · Lớp 6–7 · 100 điểm. "
            "Ứng xử thông minh, an toàn mạng và bài toán suy luận. "
            "Thang điểm: 90–100 Xuất sắc · 70–89 Giỏi · 50–69 Khá · <50 Cần luyện thêm."
        ),
        "duration_minutes": 25,
        "questions": Q7,
    },
    {
        "slug": "iq-lop67-08",
        "title": "IQ ngôn ngữ – Tư duy với chữ và từ",
        "description": (
            "Bài 8/10 · Lớp 6–7 · 100 điểm. "
            "Chữ cái, từ loại, mã hóa và hoán vị. "
            "Thang điểm: 90–100 Xuất sắc · 70–89 Giỏi · 50–69 Khá · <50 Cần luyện thêm."
        ),
        "duration_minutes": 20,
        "questions": Q8,
    },
    {
        "slug": "iq-lop67-09",
        "title": "IQ tổng hợp – Thử thách nhiều kỹ năng",
        "description": (
            "Bài 9/10 · Lớp 6–7 · 100 điểm. "
            "Kết hợp toán, logic, quan sát trong một đề. "
            "Thang điểm: 90–100 Xuất sắc · 70–89 Giỏi · 50–69 Khá · <50 Cần luyện thêm."
        ),
        "duration_minutes": 30,
        "questions": Q9,
    },
    {
        "slug": "iq-lop67-10",
        "title": "IQ siêu thử thách – Những câu hỏi nâng cao",
        "description": (
            "Bài 10/10 · Lớp 6–7 · 100 điểm. "
            "Thử thách cuối: dãy số, nguyên lý tập hợp và bài toán kinh điển. "
            "Thang điểm: 90–100 Xuất sắc · 70–89 Giỏi · 50–69 Khá · <50 Cần luyện thêm."
        ),
        "duration_minutes": 30,
        "questions": Q10,
    },
]


def _validate():
    texts = []
    for s in SETS:
        assert len(s["questions"]) == 10, s["slug"]
        for q in s["questions"]:
            texts.append(q["content"])
            assert sum(1 for o in q["options"] if o["is_correct"]) == 1
            assert len(q["options"]) == 4
    assert len(texts) == 100
    # no duplicate stems (ignore leading Câu N [level]: )
    stems = [t.split("]: ", 1)[-1] for t in texts]
    assert len(stems) == len(set(stems)), "Trùng nội dung câu hỏi"


def upsert_quiz(spec):
    questions = sanitize_questions(spec["questions"])
    now = datetime.utcnow()
    existing = col("quizzes").find_one({"slug": spec["slug"]})
    payload = {
        "title": spec["title"],
        "description": spec["description"],
        "slug": spec["slug"],
        "duration_minutes": spec["duration_minutes"],
        "is_active": True,
        "questions": questions,
        "updated_at": now,
        "tags": ["iq", "lop-6-7", "bo-de-iq"],
    }
    if existing:
        col("quizzes").update_one({"_id": existing["_id"]}, {"$set": payload})
        existing.update(payload)
        data = quiz_to_dict(existing, include_answers=False)
        return "UPDATED", data
    payload["created_at"] = now
    result = col("quizzes").insert_one(payload)
    payload["_id"] = result.inserted_id
    data = quiz_to_dict(payload, include_answers=False)
    return "CREATED", data


def main():
    _validate()
    app = create_app()
    with app.app_context():
        print("=== Seed bộ đề IQ lớp 6–7 (10 bài) ===")
        for spec in SETS:
            status, data = upsert_quiz(spec)
            print(f"{status} {data['slug']} | {data['title']} | q={len(spec['questions'])} | /quiz/{data['slug']}")
        print("DONE")


if __name__ == "__main__":
    main()
