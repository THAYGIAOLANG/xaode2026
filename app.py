import streamlit as st
import google.generativeai as genai
import re
import random
import copy
import pypandoc
import os

# ==========================================
# CẤU HÌNH GIAO DIỆN CHUNG
# ==========================================
st.set_page_config(page_title="Trợ lý Xáo Đề 2026 - Thầy Hoàng_Bảo Lâm 2", page_icon="🚀", layout="wide")

# Tiêu đề mang dấu ấn cá nhân
st.markdown("<h1 style='text-align: center; color: #2E86C1;'>🚀 Trợ lý Xáo Đề 2026 Siêu Tốc</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-size: 18px; font-style: italic; color: #555;'>Phát triển bởi Thầy Hoàng_Bảo Lâm 2, Lâm Đồng</p>", unsafe_allow_html=True)
st.divider()

if 'clean_text' not in st.session_state:
    st.session_state.clean_text = ""

# ==========================================
# KHỐI 1: TIỀN XỬ LÝ DỮ LIỆU BẰNG AI
# ==========================================
st.subheader("📦 Bước 1: Nạp nguyên liệu (Để AI lo phần sắp xếp)")

with st.expander("🔑 Bạn chưa có Gemini API Key? Xem hướng dẫn lấy mã Miễn phí trong 1 phút tại đây"):
    st.markdown("""
    **Các bước lấy mã API Key (Chỉ cần làm 1 lần, dùng mãi mãi):**
    1. Truy cập vào trang web: [Google AI Studio](https://aistudio.google.com/app/apikey)
    2. Đăng nhập bằng tài khoản Google (Gmail) của bạn.
    3. Bấm nút màu xanh **Create API key** ➡️ Chọn **Create API key in new project**.
    4. Copy chuỗi mã vừa hiện ra và dán vào ô bên dưới. 
    *(Lưu ý: Hãy lưu mã này vào đâu đó trong máy tính để dùng cho những lần sau. Không chia sẻ mã này công khai).*
    """)

api_key = st.text_input("🔑 Nhập Gemini API Key của bạn:", type="password")
raw_text = st.text_area("📝 Dán nội dung đề thô vào đây:", height=150)

with st.expander("💡 BÍ QUYẾT: Hướng dẫn lấy dữ liệu đề thô không bị lỗi công thức Toán"):
    st.markdown(r"""
    **🎯 NHÓM 1: DÀNH CHO GIÁO VIÊN DÙNG AI TẠO ĐỀ (CHATGPT/GEMINI)**
    Để AI sinh ra đề chuẩn 100% cho App, hãy copy câu lệnh (Prompt) sau dán vào AI cùng với nội dung bạn muốn ra đề:
    > **Đóng vai:** Bạn là một giáo viên Toán xuất sắc, am hiểu cấu trúc đề thi trắc nghiệm theo Chương trình GDPT 2018.
    > **Nhiệm vụ:** Tạo một đề kiểm tra gồm [Số lượng] câu hỏi về chủ đề [Tên chủ đề].
    > **YÊU CẦU ĐỊNH DẠNG BẮT BUỘC:**
    > 1. Trình bày công thức Toán học bằng mã **LaTeX**, kẹp giữa hai dấu `$` (Ví dụ: phương trình $x^2 + 2x = 0$, phân số $\frac{1}{2}$). KHÔNG dùng ký tự đặc biệt.
    > 2. Chia đề thành các khối rõ ràng: `---PHẦN 1---` (4 lựa chọn A, B, C, D); `---PHẦN 2---` (Đúng/Sai a, b, c, d); `---PHẦN 3---` (Trả lời ngắn); `---PHẦN 4---` (Tự luận).
    > 3. Lập "Phụ lục Đáp án và Hướng dẫn giải" ở cuối cùng. Hướng dẫn giải tự luận phải chi tiết.
    
    ---
    **🎯 NHÓM 2: DÀNH CHO GIÁO VIÊN COPY TỪ WORD CŨ (CÓ MATHTYPE/EQUATION)**
    Để công thức không bị lỗi khi dán lên Web, bạn cần "dịch" chúng sang mã LaTeX trước khi copy:
    * **Nếu dùng MathType:** Mở thẻ MathType trên Word > Chọn `Convert Equations` (hoặc nhấn `Alt + \`) > Chọn `TeX/LaTeX` > OK. 
    * **Nếu dùng Equation:** Bôi đen toàn bộ văn bản > Vào thẻ `Equation` > Bấm nút `LaTeX` (hoặc `{LaTeX}`).
    * **Mẹo dùng AI (Cho file quá lộn xộn):** Tải file Word/PDF lên ChatGPT/Gemini và ra lệnh: *"Hãy gõ lại đề thi này dưới dạng văn bản (Plain Text). TỐI QUAN TRỌNG: Chuyển đổi mọi công thức Toán học sang mã LaTeX (kẹp giữa hai dấu `$`)."*
    """)

if st.button("🚀 1. Bắt đầu Chuẩn hóa"):
    if not api_key or not raw_text:
        st.warning("⚠️ Vui lòng nhập đủ API Key và Nội dung đề!")
    else:
        with st.spinner("Gemini đang đọc đề, nhặt đáp án, và phân khối..."):
            try:
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('gemini-3-flash-preview')
                
                system_instruction = """
                Bạn là chuyên gia xử lý định dạng đề thi chuẩn GDPT 2018. Nhiệm vụ của bạn là đọc đề thô, LẤY ĐÁP ÁN Ở CUỐI ĐỀ GỘP VÀO CÂU HỎI TƯƠNG ỨNG, và xuất ra đúng cấu trúc 4 phần sau (nếu đề không có phần nào thì bỏ qua):

                ---PHẦN 1---
                (Chứa các câu trắc nghiệm 4 lựa chọn. Bắt đầu bằng **Câu [số]:**. 4 đáp án nằm trên 4 dòng: `- A. `, `- B. `, `- C. `, `- D. `. Thêm `[*]` ngay sau chữ cái đáp án đúng. VD: `- B[*]. `)

                ---PHẦN 2---
                (Chứa các câu Trắc nghiệm Đúng/Sai. Bắt đầu bằng **Câu [số]:** chứa nội dung. Bên dưới là 4 ý a,b,c,d trên 4 dòng độc lập. Thêm `[Đ]` hoặc `[S]` vào CUỐI MỖI Ý dựa vào đáp án cuối đề. VD: `- a. Nội dung ý a [Đ].`)

                ---PHẦN 3---
                (Chứa các câu Trả lời ngắn. Bắt đầu bằng **Câu [số]:**. Dựa vào đáp án, điền kết quả vào NGAY CUỐI câu hỏi với cú pháp `[*Đáp án: <kết quả>]`. Bỏ các dòng "Đáp số: ....." thừa thãi.)

                ---PHẦN 4---
                (Chứa các câu Tự luận. Bắt đầu bằng **Câu [số]:**. Đưa phần Hướng dẫn giải tự luận ở cuối đề vào ngay dưới mỗi câu hỏi, bắt đầu bằng dòng: **Hướng dẫn giải:**)

                QUY TẮC TỐI THƯỢNG:
                1. TUYỆT ĐỐI CHỈ IN RA CÁC KHỐI ---PHẦN X---. Không mở bài, không kết luận.
                2. Giữ nguyên 100% công thức Toán (LaTeX).
                3. XÓA BỎ HOÀN TOÀN bảng đáp án ở phần Phụ lục sau khi đã gộp xong.
                """
                
                response = model.generate_content(system_instruction + "\n\nNỘI DUNG ĐỀ THÔ:\n" + raw_text)
                st.session_state.clean_text = response.text
                st.rerun()
            except Exception as e:
                st.error(f"❌ Có lỗi kết nối API: {e}")

# ==========================================
# KHỐI 2 & 3: BÓC TÁCH, XÁO TRỘN & XUẤT FILE
# ==========================================
if st.session_state.clean_text:
    st.success("✅ Đã chuẩn hóa! (Bạn có thể gõ thêm đáp án bị thiếu vào ô dưới nếu AI bỏ sót công thức)")
    clean_input = st.text_area("Bản Preview (Có thể chỉnh sửa thủ công):", st.session_state.clean_text, height=250)
    
    st.subheader("⚙️ Bước 2: Cài đặt Xáo trộn & Định dạng")
    
    exam_header = st.text_area(
        "📝 Nhập phần Tiêu đề bài thi (Sẽ tự động đính kèm lên trên cùng của mọi mã đề):",
        value="**TRƯỜNG THCS QUANG TRUNG - BẢO LÂM 2** \n**ĐỀ KIỂM TRA ĐÁNH GIÁ CHẤT LƯỢNG** \n**Môn: Toán 9** \n*Thời gian làm bài: 90 phút* \n\n**Họ và tên học sinh:**....................................................... **Lớp:** 9A...  \n",
        height=140
    )
    
    num_exams = st.number_input("Số lượng mã đề cần xáo (Sẽ tự sinh thêm 1 Đề Gốc để đối chiếu):", min_value=1, max_value=10, value=2)
        
    st.write("") 
    shuffle_btn = st.button("🎲 2. TIẾN HÀNH XÁO TRỘN ĐA LUỒNG")

    if shuffle_btn:
        with st.spinner("Đang chạy thuật toán xáo trộn phân cấp & định dạng..."):
            
            def get_visual_length(text):
                clean_text = re.sub(r'\\[a-zA-Z]+', '', text) 
                clean_text = clean_text.replace('$', '').replace('{', '').replace('}', '')
                return len(clean_text.strip())

            def split_questions(text):
                chunks = re.split(r'(?=\*\*Câu)', text.strip())
                return [c.strip() for c in chunks if c.strip().startswith('**Câu')]

            def remove_old_cau_prefix(text):
                return re.sub(r'^\*\*Câu.*?\:\*\*\s*', '', text.strip())

            blocks = {"1": "", "2": "", "3": "", "4": ""}
            current_block = None
            for line in clean_input.split('\n'):
                if '---PHẦN 1---' in line: current_block = "1"; continue
                if '---PHẦN 2---' in line: current_block = "2"; continue
                if '---PHẦN 3---' in line: current_block = "3"; continue
                if '---PHẦN 4---' in line: current_block = "4"; continue
                if current_block: blocks[current_block] += line + "\n"

            p1_data, p2_data, p3_data, p4_data = [], [], [], []
            
            for q in split_questions(blocks["1"]):
                lines = q.split('\n')
                q_text, opts = "", []
                for line in lines:
                    if re.search(r'^-?\s*[A-D](?:\[\*\])?\.', line.strip()):
                        is_corr = '[*]' in line
                        text = re.sub(r'^-?\s*[A-D](?:\[\*\])?\.\s*', '', line.strip()).strip()
                        opts.append({'text': text, 'is_correct': is_corr, 'len': get_visual_length(text)})
                    else:
                        q_text += line + "\n"
                if opts: p1_data.append({'q_text': remove_old_cau_prefix(q_text), 'opts': opts})

            for q in split_questions(blocks["2"]):
                lines = q.split('\n')
                q_text, sub_opts = "", []
                for line in lines:
                    if re.search(r'^-?\s*[a-d]\.', line.strip(), re.IGNORECASE):
                        tf_match = re.search(r'\[(Đ|S)\]', line, re.IGNORECASE)
                        tf = tf_match.group(1).upper() if tf_match else 'S' 
                        clean_line = re.sub(r'^-?\s*[a-d]\.\s*', '', line.strip(), flags=re.IGNORECASE)
                        clean_line = re.sub(r'\[(Đ|S)\][^a-zA-Z0-9]*$', '', clean_line, flags=re.IGNORECASE).strip()
                        sub_opts.append({'text': clean_line, 'tf': tf})
                    else:
                        q_text += line + "\n"
                if sub_opts: p2_data.append({'q_text': remove_old_cau_prefix(q_text), 'sub_opts': sub_opts})

            for q in split_questions(blocks["3"]):
                ans_match = re.search(r'\[\*?Đáp án\s*:\s*(.*?)\*?\]', q, re.IGNORECASE)
                if ans_match:
                    ans = ans_match.group(1).strip()
                    q_clean = re.sub(r'\[\*?Đáp án\s*:\s*.*?\*?\]', '', q, flags=re.IGNORECASE).strip()
                    p3_data.append({'q_text': remove_old_cau_prefix(q_clean), 'ans': ans})
                else:
                    p3_data.append({'q_text': remove_old_cau_prefix(q), 'ans': '...'})

            for q in split_questions(blocks["4"]):
                parts = re.split(r'\*\*Hướng dẫn giải:\*\*', q, flags=re.IGNORECASE)
                q_clean = remove_old_cau_prefix(parts[0])
                sol = parts[1].strip() if len(parts) > 1 else "Không có hướng dẫn giải."
                p4_data.append({'q_text': q_clean, 'sol': sol})

            exams = []
            for i in range(num_exams + 1):
                is_goc = (i == 0)
                ma_de = "GỐC (ĐỐI CHIẾU)" if is_goc else str(random.randint(100, 999))
                
                ex_p1 = copy.deepcopy(p1_data)
                ex_p2 = copy.deepcopy(p2_data)
                ex_p3 = copy.deepcopy(p3_data)
                ex_p4 = copy.deepcopy(p4_data)
                
                if not is_goc:
                    random.shuffle(ex_p1)
                    random.shuffle(ex_p2)
                    random.shuffle(ex_p3)
                    random.shuffle(ex_p4)
                
                exam_content = f"{exam_header.replace(chr(10), '  '+chr(10))}\n\n---\n\n## MÃ ĐỀ: {ma_de}\n\n"
                key_p1, key_p2, key_p3, key_p4 = [], [], [], []
                
                if ex_p1:
                    exam_content += "### PHẦN I. Câu trắc nghiệm nhiều phương án lựa chọn.\n"
                    labels = ['A', 'B', 'C', 'D']
                    for q_idx, q in enumerate(ex_p1):
                        exam_content += f"**Câu {q_idx+1}:** {q['q_text']}\n\n"
                        if not is_goc: random.shuffle(q['opts']) 
                        
                        max_len = max(opt['len'] for opt in q['opts'])
                        opt_strs = [f"**{labels[j]}.** {q['opts'][j]['text']}" for j in range(4)]
                        
                        if max_len <= 18:
                            exam_content += "| | | | |\n| :--- | :--- | :--- | :--- |\n"
                            exam_content += f"| {opt_strs[0]} | {opt_strs[1]} | {opt_strs[2]} | {opt_strs[3]} |\n\n"
                        elif max_len <= 45:
                            exam_content += "| | |\n| :--- | :--- |\n"
                            exam_content += f"| {opt_strs[0]} | {opt_strs[1]} |\n| {opt_strs[2]} | {opt_strs[3]} |\n\n"
                        else:
                            for o in opt_strs: exam_content += f"{o}\n\n"
                            
                        for j, opt in enumerate(q['opts']):
                            if opt['is_correct']: key_p1.append(labels[j])

                if ex_p2:
                    exam_content += "### PHẦN II. Câu trắc nghiệm đúng sai.\n"
                    sub_labels = ['a', 'b', 'c', 'd']
                    for q_idx, q in enumerate(ex_p2):
                        exam_content += f"**Câu {q_idx+1}:** {q['q_text']}\n\n"
                        if not is_goc: random.shuffle(q['sub_opts']) 
                        
                        tf_key = []
                        for j, opt in enumerate(q['sub_opts']):
                            exam_content += f"- **{sub_labels[j]}.** {opt['text']}\n"
                            tf_key.append(f"{sub_labels[j]}-{opt['tf']}")
                        exam_content += "\n"
                        key_p2.append(", ".join(tf_key))

                if ex_p3:
                    exam_content += "### PHẦN III. Câu trắc nghiệm trả lời ngắn.\n"
                    for q_idx, q in enumerate(ex_p3):
                        exam_content += f"**Câu {q_idx+1}:** {q['q_text']}\n\n"
                        key_p3.append(q['ans'])

                if ex_p4:
                    exam_content += "### PHẦN IV. Tự luận.\n"
                    for q_idx, q in enumerate(ex_p4):
                        exam_content += f"**Câu {q_idx+1}:** {q['q_text']}\n\n"
                        key_p4.append({'cau': q_idx+1, 'sol': q['sol']})
                        
                exams.append({'ma_de': ma_de, 'text': exam_content, 'k1': key_p1, 'k2': key_p2, 'k3': key_p3, 'k4': key_p4})

            # --- TẠO BẢNG ĐÁP ÁN ---
            bt = chr(96)
            page_break = f"\n\n{bt}{bt}{bt}{{=openxml}}\n<w:p><w:r><w:br w:type=\"page\"/></w:r></w:p>\n{bt}{bt}{bt}\n\n"
            
            key_md = "## BẢNG ĐÁP ÁN & HƯỚNG DẪN GIẢI CHI TIẾT\n\n"
            for ex in exams:
                key_md += f"### 🔑 MÃ ĐỀ: {ex['ma_de']}\n\n"
                if ex['k1']:
                    key_md += "**PHẦN I (Trắc nghiệm):**\n\n"
                    chunks = [ex['k1'][i:i+6] for i in range(0, len(ex['k1']), 6)]
                    for i, chunk in enumerate(chunks):
                        row = " | ".join([f"**{i*6 + j + 1}.** {ans}" for j, ans in enumerate(chunk)])
                        key_md += row + "\n\n"
                if ex['k2']:
                    key_md += "**PHẦN II (Đúng/Sai):**\n"
                    for i, k in enumerate(ex['k2']):
                        key_md += f"- **Câu {i+1}:** {k}\n"
                    key_md += "\n"
                if ex['k3']:
                    key_md += "**PHẦN III (Trả lời ngắn):**\n"
                    for i, k in enumerate(ex['k3']):
                        key_md += f"- **Câu {i+1}:** {k}\n"
                    key_md += "\n"
                if ex['k4']:
                    key_md += "**PHẦN IV (Hướng dẫn giải Tự luận):**\n"
                    for k in ex['k4']:
                        key_md += f"**Câu {k['cau']}:**\n{k['sol']}\n\n"
                key_md += "---\n\n"

            # --- XUẤT FILE VỚI FORM MẪU HỆ THỐNG ---
            st.divider()
            st.subheader("📥 Xuất bản tài liệu")
            
            try:
                final_markdown = ""
                for ex in exams:
                    final_markdown += ex['text'] + page_break
                final_markdown += key_md
                
                extra_args = []
                if os.path.exists("reference.docx"):
                    extra_args.append('--reference-doc=reference.docx')
                else:
                    st.info("💡 Chưa tìm thấy file 'reference.docx' cùng thư mục. Hệ thống đang xuất bằng định dạng Word mặc định.")
                
                output_filename = "De_Kiem_Tra_Hoan_Thien.docx"
                pypandoc.convert_text(final_markdown, 'docx', format='md', outputfile=output_filename, extra_args=extra_args)
                
                with open(output_filename, "rb") as file:
                    st.download_button(
                        label="📥 TẢI XUỐNG BỘ ĐỀ (ĐÃ ÁP FORM MẪU TỰ ĐỘNG)",
                        data=file, file_name="De_Kiem_Tra_Hoan_Thien.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True
                    )
                st.success("🎉 Mọi thứ đã hoàn tất! Bấm nút bên trên để lấy file Word nhé.")
            except Exception as e:
                st.error(f"❌ Có lỗi xảy ra khi gọi Pandoc: {e}")

            # Hiển thị Preview
            st.write("---")
            st.write("👀 **Xem trước cấu trúc:**")
            tabs = st.tabs([f"Mã đề {ex['ma_de']}" for ex in exams] + ["ĐÁP ÁN 🔑"])
            for idx, tab in enumerate(tabs[:-1]):
                with tab: st.code(exams[idx]['text'], language="markdown")
            with tabs[-1]: st.markdown(key_md)