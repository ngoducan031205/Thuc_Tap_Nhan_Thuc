import os
import sys
import io
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

# Ensure output is UTF-8 encoded
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def set_table_borders(table):
    tblPr = table._tbl.tblPr
    tblBorders = OxmlElement('w:tblBorders')
    for border_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '4')  # 4/8 pt
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), 'CCCCCC')  # Light grey borders
        tblBorders.append(border)
    tblPr.append(tblBorders)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def generate_report():
    template_path = r'C:\Users\Admin\Downloads\2. Mau bao cao thuc tap nghe nghiep_SDC.docx'
    output_path = r'C:\Users\Admin\Downloads\Bao_Cao_Thuc_Tap_Hoan_Chinh.docx'
    
    if not os.path.exists(template_path):
        print(f"Lỗi: Không tìm thấy file mẫu tại {template_path}")
        return

    doc = Document(template_path)
    
    # ----------------------------------------------------
    # ĐỊNH NGHĨA NỘI DUNG CÁC PHẦN
    # ----------------------------------------------------
    
    mo_dau_content = [
        {"type": "heading", "text": "1. Sự Cần Thiết Của Đề Tài", "level": 2},
        {"type": "text", "text": "Trong thời đại kỹ thuật số và cuộc Cách mạng Công nghiệp 4.0 đang phát triển với tốc độ vũ bão, ngành báo chí truyền thông đã chứng kiến những bước chuyển mình mang tính lịch sử. Báo chí điện tử (e-news) vươn lên mạnh mẽ, trở thành kênh thông tin chủ đạo của xã hội, dần thay thế các ấn phẩm báo in truyền thống nhờ khả năng cập nhật tức thì, truyền tải đa phương tiện (multimedia) và tương tác trực tiếp với độc giả. Sự thay đổi sâu sắc trong hành vi tiêu dùng tin tức đòi hỏi các tòa soạn phải liên tục đổi mới, tối ưu quy trình để thông tin được xuất bản một cách nhanh nhất, chính xác nhất và hấp dẫn nhất."},
        {"type": "text", "text": "Tuy nhiên, việc quản lý và vận hành một tòa soạn báo điện tử quy mô lớn là một bài toán quản trị vô cùng phức tạp. Quy trình sản xuất tin tức từ lúc phóng viên tác nghiệp viết bài, qua các bước biên tập chỉnh sửa của biên tập viên, cho đến khi ban biên tập phê duyệt xuất bản đòi hỏi sự phối hợp nhịp nhàng, khép kín và tuân thủ các quy định khắt khe về nghiệp vụ báo chí. Chỉ một sự tắc nghẽn, chậm trễ hay sai sót nhỏ ở bất kỳ khâu nào cũng có thể làm mất đi tính \"thời sự\" - vốn là yếu tố cốt lõi sống còn của tin tức, đồng thời ảnh hưởng nghiêm trọng đến uy tín của cơ quan báo chí."},
        {"type": "text", "text": "Bên cạnh đó, áp lực cạnh tranh thông tin đòi hỏi các phóng viên phải liên tục theo dõi, tổng hợp và phân tích một lượng lớn dữ liệu thông tin khổng lồ trên mạng Internet từ các cổng thông tin, mạng xã hội, báo chí quốc tế. Nếu các tác vụ thu thập tin tức, cào dữ liệu thô này được thực hiện thủ công, phóng viên sẽ tốn rất nhiều thời gian và công sức, giảm hiệu suất dành cho việc sáng tạo nội dung sâu sắc. Do đó, việc tự động hóa các tác vụ lặp đi lặp lại này là nhu cầu vô cùng cấp thiết."},
        {"type": "text", "text": "Nhận thức rõ những khó khăn thực tiễn đó, đề tài \"Xây dựng hệ thống quản lý tòa soạn báo điện tử tích hợp tự động hóa RPA\" được lựa chọn để nghiên cứu và phát triển. Hệ thống này không chỉ cung cấp một nền tảng quản lý luồng công việc (workflow) khép kín, phân quyền rõ ràng giữa Độc giả, Phóng viên, Biên tập viên và Quản trị viên, mà còn tích hợp robot phần mềm RPA (Robotic Process Automation) giúp tự động hóa khâu thu thập tin tức, hỗ trợ đắc lực cho đội ngũ nhà báo, tối ưu hóa năng suất lao động và nâng cao chất lượng hoạt động của tòa soạn."},
        
        {"type": "heading", "text": "2. Mục Đích Nghiên Cứu", "level": 2},
        {"type": "text", "text": "Mục đích nghiên cứu của đề tài bao gồm cả khía cạnh lý thuyết lẫn thực tiễn áp dụng nhằm giải quyết bài toán vận hành tòa soạn báo điện tử:"},
        {"type": "list", "items": [
            "- Về mặt lý thuyết: Nghiên cứu sâu về ngôn ngữ lập trình Python, Web Framework Django với kiến trúc MVT (Model-View-Template); Tìm hiểu các công nghệ thiết kế giao diện hiện đại (HTML5, CSS3, Bootstrap 5); Nghiên cứu công nghệ tự động hóa quy trình RPA sử dụng Selenium WebDriver và thư viện BeautifulSoup để thu thập dữ liệu web; Nghiên cứu tích hợp API của bên thứ ba như hệ thống AI (Google Gemini API) và cổng thanh toán trực tuyến VNPay.",
            "- Về mặt thực tiễn: Thiết kế và xây dựng thành công một ứng dụng web quản lý tòa soạn báo điện tử hoàn chỉnh. Hệ thống phân quyền chặt chẽ với 4 vai trò (Admin, Editor, Journalist, Reader) và quy trình duyệt bài nghiêm ngặt. Tích hợp bot RPA thu thập dữ liệu tự động từ các nguồn chính thống để tạo bản nháp tin tức, giúp giảm 80% thời gian cào tin của phóng viên. Tích hợp thanh toán trực tuyến VNPay để nâng cấp tài khoản Premium cho độc giả."
        ]},
        
        {"type": "heading", "text": "3. Phương Pháp Nghiên Cứu", "level": 2},
        {"type": "text", "text": "Để hoàn thành đề tài này, các phương pháp nghiên cứu sau đã được áp dụng:"},
        {"type": "list", "items": [
            "- Phương pháp nghiên cứu lý thuyết: Thu thập tài liệu khoa học, đọc và nghiên cứu tài liệu chính thống (official documentation) của Django, Python, Bootstrap 5, Selenium, VNPay và Google Gemini API. Phân tích các mô hình tòa soạn điện tử và quy trình quản trị nội dung (CMS) trong thực tế.",
            "- Phương pháp nghiên cứu thực nghiệm: Cài đặt môi trường phát triển, thiết kế cơ sở dữ liệu quan hệ, trực tiếp lập trình (coding) toàn bộ backend bằng Python/Django và frontend bằng HTML/CSS/JS thuần kết hợp Bootstrap 5. Lập trình kịch bản crawler Selenium hoạt động như một robot chạy ngầm thu thập dữ liệu tự động.",
            "- Phương pháp kiểm thử (Testing): Thiết kế kịch bản kiểm thử chi tiết cho từng vai trò người dùng (Độc giả, Phóng viên, Biên tập viên, Quản trị viên). Thực hiện kiểm thử chức năng (Functional Testing), kiểm thử phân quyền (Authorization Testing) và kiểm thử hiệu năng tích hợp (RPA, VNPay) để đảm bảo hệ thống vận hành trơn tru, không có lỗi logic."
        ]},
        
        {"type": "heading", "text": "4. Phạm Vi Nghiên Cứu", "level": 2},
        {"type": "list", "items": [
            "- Về mặt hệ thống: Đề tài tập trung xây dựng ứng dụng Web chạy trên trình duyệt máy tính và thiết bị di động (Responsive Web Application), không bao gồm ứng dụng di động gốc (Native Mobile App).",
            "- Về mặt tính năng: Tập trung vào các phân hệ cốt lõi gồm: Quản lý bài viết (Soạn thảo, Biên tập, Duyệt bài, Xuất bản), Quản lý chuyên mục và thẻ tag, Quản lý người dùng và phân quyền, Hệ thống bình luận đa cấp, Nhật ký hệ thống (Audit Log), Tìm kiếm và gợi ý tin tức, Tích hợp cổng thanh toán VNPay, và đặc biệt là Module RPA tự động cào tin từ nguồn RSS ngoài.",
            "- Về mặt công nghệ: Backend sử dụng ngôn ngữ Python và Django Framework; Database sử dụng SQLite/MySQL; Frontend sử dụng HTML5, CSS3, JavaScript và Bootstrap 5; Công cụ RPA sử dụng Selenium, BeautifulSoup4 và Google Gemini API."
        ]},
        
        {"type": "heading", "text": "5. Nguồn Số Liệu, Dữ Liệu", "level": 2},
        {"type": "text", "text": "Nguồn số liệu sử dụng trong dự án được thu thập từ các nguồn chính thống:"},
        {"type": "list", "items": [
            "- Dữ liệu hệ thống ban đầu (tài khoản người dùng, chuyên mục, thẻ tag mẫu) được sinh tự động bằng script Python (`generate_data.py`) nhằm giả lập môi trường hoạt động thực tế để phục vụ quá trình phát triển và kiểm thử.",
            "- Dữ liệu tin tức thực tế (tiêu đề, hình ảnh, nội dung chi tiết) được cào trực tiếp từ chuyên mục tin mới nhất của báo điện tử VnExpress qua giao thức RSS và HTML Scraping của Selenium, đảm bảo tính chân thực và cấu trúc dữ liệu phong phú."
        ]},
        
        {"type": "heading", "text": "6. Nội Dung Nghiên Cứu", "level": 2},
        {"type": "text", "text": "Báo cáo thực tập được cấu trúc thành các chương nội dung chính như sau:"},
        {"type": "list", "items": [
            "- Chương I: Giới thiệu về Software Development Centre - SDC (Tổng quan về đơn vị thực tập, cơ cấu tổ chức và lĩnh vực hoạt động).",
            "- Chương II: Cơ sở lý thuyết (Chi tiết về các ngôn ngữ, thư viện, framework và công nghệ tích hợp trong hệ thống).",
            "- Chương III: Phân tích thiết kế hệ thống (Mô tả chi tiết yêu cầu, sơ đồ use-case, đặc tả use-case chính và cấu trúc chi tiết cơ sở dữ liệu quan hệ).",
            "- Chương IV: Cài đặt và kiểm thử (Mô tả kiến trúc mã nguồn, giải thuật của RPA bot, giao diện thực tế của hệ thống và bảng kết quả kiểm thử chi tiết).",
            "- Kết luận và hướng phát triển (Đánh giá kết quả đạt được, hạn chế và đề xuất hướng nâng cấp tiếp theo)."
        ]}
    ]

    chuong1_content = [
        {"type": "heading", "text": "1.1 Cơ Quan Thực Tập", "level": 2},
        {"type": "text", "text": "Trung tâm Phát triển Phần mềm Đại học Đà Nẵng (Software Development Centre - SDC) là một trong những đơn vị khoa học công nghệ uy tín hàng đầu tại khu vực Miền Trung - Tây Nguyên trong lĩnh vực CNTT."},
        {"type": "list", "items": [
            "- Trụ sở chính: 41 Lê Duẩn, phường Hải Châu, quận Hải Châu, thành phố Đà Nẵng.",
            "- Điện thoại liên hệ: (0236) 2240741 - 3810425.",
            "- Địa chỉ Website chính thức: sdc.udn.vn | Email liên hệ: contact@sdc.udn.vn."
        ]},
        
        {"type": "heading", "text": "1.2 Giới Thiệu Chung", "level": 2},
        {"type": "text", "text": "Được thành lập vào ngày 31/10/2000 theo Quyết định số 4587/QĐ BGDĐT-TCCB của Bộ trưởng Bộ Giáo dục & Đào tạo, SDC có sứ mệnh nghiên cứu, phát triển và ứng dụng các công nghệ mới nhất vào quản lý giáo dục, chuyển đổi số doanh nghiệp và chính phủ điện tử. Trải qua hơn 25 năm xây dựng và phát triển, SDC đã khẳng định vị thế là cánh chim đầu đàn của Đại học Đà Nẵng trong việc ứng dụng khoa học kỹ thuật vào thực tiễn cuộc sống."},
        
        {"type": "heading", "text": "1.3 Chức Năng, Nhiệm Vụ", "level": 2},
        {"type": "text", "text": "Nhiệm vụ cốt lõi của Trung tâm Phát triển Phần mềm bao gồm:"},
        {"type": "list", "items": [
            "- Nghiên cứu & Phát triển: Nghiên cứu các xu hướng công nghệ mới như Trí tuệ nhân tạo (AI), Internet vạn vật (IoT), Chuỗi khối (Blockchain) và dữ liệu lớn (Big Data). Thiết kế và phát triển các giải pháp phần mềm, cổng thông tin điện tử phục vụ nhu cầu chuyển đổi số.",
            "- Tư vấn & Chuyển giao công nghệ: Cung cấp dịch vụ tư vấn giải pháp CNTT, xây dựng kiến trúc chính quyền điện tử, đô thị thông minh cho các tỉnh thành và chuyển giao công nghệ cho doanh nghiệp.",
            "- Đào tạo nguồn nhân lực chất lượng cao: Tổ chức các khóa học chuyên sâu về lập trình, quản trị mạng, an toàn thông tin và luyện thi chứng chỉ quốc tế."
        ]},
        
        {"type": "heading", "text": "1.4 Nhân Lực Và Cơ Cấu Tổ Chức", "level": 2},
        {"type": "text", "text": "SDC tự hào sở hữu đội ngũ nhân lực chất lượng cao với hơn 30 cán bộ cơ hữu gồm các Giáo sư, Phó Giáo sư, Tiến sĩ và Thạc sĩ được đào tạo bài bản từ các nước phát triển. Cơ cấu tổ chức của SDC được thiết kế tinh gọn và hiệu quả, chia làm các phòng ban chuyên môn hóa cao:"},
        {"type": "list", "items": [
            "- Ban Giám đốc: Điều hành và định hướng chiến lược hoạt động.",
            "- Phòng Nghiên cứu và Phát triển Phần mềm: Tập trung vào lập trình, kiểm thử và chuyển giao sản phẩm công nghệ.",
            "- Phòng Đào tạo và Khảo thí: Quản lý các hoạt động giáo dục, thi chứng chỉ tin học quốc tế.",
            "- Phòng Hành chính - Tổng hợp: Hỗ trợ nhân sự, kế toán và các công tác hậu cần."
        ]},
        
        {"type": "heading", "text": "1.5 Lĩnh Vực Hoạt Động Và Sản Phẩm Tiêu Biểu", "level": 2},
        {"type": "text", "text": "Các lĩnh vực hoạt động chính và sản phẩm tiêu biểu của SDC bao gồm:"},
        {"type": "list", "items": [
            "- Phần mềm quản lý giáo dục: Hệ thống Quản lý đào tạo theo tín chỉ, Quản lý học sinh - sinh viên, Cổng thông tin tuyển sinh dùng chung cho toàn bộ các trường thành viên của Đại học Đà Nẵng.",
            "- Giải pháp Smart City & IoT: Nền tảng Bản đồ số 4D, hệ thống camera giám sát thông minh udCam, hệ thống chia sẻ xe đạp công cộng udBikeShare.",
            "- Dịch vụ Cloud & Hạ tầng: Dịch vụ VinaCloud cung cấp giải pháp máy chủ ảo, lưu trữ dữ liệu an toàn cho các cơ quan ban ngành."
        ]}
    ]

    chuong2_content = [
        {"type": "heading", "text": "2.1 Tổng Quan Về Ngôn Ngữ Python Và Django Framework", "level": 2},
        {"type": "text", "text": "Python là ngôn ngữ lập trình bậc cao, hướng đối tượng, được phát triển bởi Guido van Rossum và ra mắt lần đầu vào năm 1991. Triết lý thiết kế của Python nhấn mạnh vào sự dễ hiểu, dễ đọc của cú pháp (cấu trúc mã nguồn rõ ràng, sử dụng khoảng trắng thụt lề thay cho các dấu ngoặc nhọn). Nhờ có thư viện tiêu chuẩn vô cùng phong phú và cộng đồng hỗ trợ lớn mạnh, Python đã trở thành ngôn ngữ hàng đầu trong nhiều lĩnh vực như phát triển web, khoa học dữ liệu, trí tuệ nhân tạo, tự động hóa hệ thống (RPA)."},
        {"type": "text", "text": "Django là một High-level Web Framework viết bằng Python, tuân theo kiến trúc Model-View-Template (MVT). Nó được thiết kế với triết lý \"The web framework for perfectionists with deadlines\" nhằm hỗ trợ các nhà phát triển xây dựng ứng dụng web nhanh chóng, an toàn và dễ bảo trì. Các ưu điểm nổi bật của Django bao gồm:"},
        {"type": "list", "items": [
            "- Django ORM (Object-Relational Mapping): Cho phép tương tác với cơ sở dữ liệu dưới dạng các đối tượng Python mà không cần viết các câu lệnh SQL thủ công, giúp dễ dàng chuyển đổi giữa các hệ quản trị CSDL như SQLite, MySQL, PostgreSQL.",
            "- Hệ thống xác thực và phân quyền (Authentication & Authorization): Được tích hợp sẵn với mức độ bảo mật cao, hỗ trợ quản lý tài khoản người dùng, nhóm quyền và kiểm tra phân quyền truy cập dễ dàng.",
            "- Trang quản trị Admin Panel: Tự động sinh giao diện quản lý dữ liệu cực kỳ mạnh mẽ chỉ với vài dòng cấu hình, giúp người quản trị dễ dàng thêm, sửa, xóa dữ liệu.",
            "- Bảo mật tuyệt đối: Mặc định ngăn chặn các lỗ hổng bảo mật phổ biến như SQL Injection, Cross-Site Scripting (XSS), Cross-Site Request Forgery (CSRF) và Session Hijacking."
        ]},
        
        {"type": "heading", "text": "2.2 Frontend Và Giao Diện Người Dùng", "level": 2},
        {"type": "text", "text": "Giao diện của hệ thống được xây dựng trên nền tảng HTML5, CSS3 và JavaScript thuần để tối ưu tốc độ tải trang, tránh các phụ thuộc phức tạp. Để đảm bảo tính thẩm mỹ cao và tương thích đa thiết bị, hệ thống sử dụng:"},
        {"type": "list", "items": [
            "- Bootstrap 5 Framework: Sử dụng hệ thống lưới (Grid System) linh hoạt để thiết kế giao diện đáp ứng (Responsive Design), giúp trang web hiển thị tối ưu trên cả điện thoại di động, máy tính bảng và màn hình máy tính. Bootstrap cung cấp các thành phần giao diện (UI Components) đẹp mắt như Navigation bar, Cards, Modals, Buttons giúp tối ưu thời gian phát triển giao diện chuyên nghiệp.",
            "- Trình soạn thảo Rich-Text CKEditor: Được tích hợp trực tiếp vào trang viết bài của phóng viên. CKEditor cho phép phóng viên soạn thảo văn bản với định dạng nâng cao (chèn ảnh trực tiếp, định dạng tiêu đề, bôi đậm, tạo bảng, chèn liên kết) giống như đang sử dụng Microsoft Word, tạo ra trải nghiệm soạn bài viết trực quan nhất."
        ]},
        
        {"type": "heading", "text": "2.3 Công Nghệ RPA (Robotic Process Automation) Bằng Selenium", "level": 2},
        {"type": "text", "text": "Robotic Process Automation (RPA) là công nghệ cho phép cấu hình các robot phần mềm mô phỏng lại các hành động của con người trên giao diện số để thực hiện các tác vụ có tính lặp đi lặp lại, có quy tắc rõ ràng. Trong đề tài này, công nghệ RPA được áp dụng thông qua:"},
        {"type": "list", "items": [
            "- Selenium WebDriver: Là công cụ mạnh mẽ dùng để tự động hóa trình duyệt web. Selenium cho phép khởi chạy trình duyệt ngầm (Headless mode), điều hướng đến các trang web mục tiêu, thực hiện click chuột, cuộn trang, điền biểu mẫu và trích xuất mã nguồn HTML giống hệt như một người dùng thật.",
            "- BeautifulSoup4: Thư viện Python dùng để phân tích cú pháp HTML/XML từ mã nguồn tải về bởi Selenium. BeautifulSoup giúp dễ dàng tìm kiếm và trích xuất các thông tin cần thiết như tiêu đề bài báo, tóm tắt, nội dung chi tiết và đường dẫn hình ảnh đại diện.",
            "- Trí tuệ nhân tạo (AI - Google Gemini API): Sau khi cào được nội dung thô, bot RPA sẽ gửi nội dung này đến mô hình Gemini 1.5 Flash để tự động tóm tắt bài viết thành 2 câu ngắn gọn và tự động phân tích trích xuất 3 thẻ tag phù hợp nhất, giúp tự động hóa hoàn toàn quy trình xử lý thông tin đầu vào."
        ]},
        
        {"type": "heading", "text": "2.4 Cổng Thanh Toán Trực Tuyến VNPay", "level": 2},
        {"type": "text", "text": "Để triển khai tính năng nâng cấp tài khoản Premium cho Độc giả, hệ thống tích hợp giải pháp thanh toán VNPay Sandbox. Quy trình thanh toán sử dụng mã hóa HMAC-SHA512 để ký và xác thực giao dịch giữa website và cổng thanh toán VNPay, đảm bảo tính toàn vẹn dữ liệu, tránh các hành vi gian lận số tiền thanh toán."}
    ]

    chuong3_content = [
        {"type": "heading", "text": "3.1 Yêu Cầu Hệ Thống Và Phân Quyền Tác Nhân", "level": 2},
        {"type": "text", "text": "Hệ thống quản lý tòa soạn báo điện tử được phân tích và thiết kế với 4 tác nhân chính có vai trò và quyền hạn rõ ràng như sau:"},
        {"type": "list", "items": [
            "- Độc giả (Reader): Đọc các tin tức công khai trên hệ thống; Đăng ký tài khoản và đăng nhập; Viết bình luận dưới các bài viết (chờ kiểm duyệt); Lưu trữ các bài viết yêu thích vào danh sách bookmark; Thanh toán nâng cấp lên tài khoản Premium thông qua VNPay để đọc các bài viết chất lượng cao (Premium Articles).",
            "- Phóng viên (Journalist): Có giao diện Dashboard riêng; Soạn thảo bài viết mới bằng CKEditor, tải lên các tệp tin hình ảnh/video tư liệu đính kèm; Gửi bài viết lên hàng đợi chờ phê duyệt; Xem danh sách bài viết cá nhân kèm trạng thái (Soạn thảo, Chờ duyệt, Đã xuất bản) và số lượt xem trực quan.",
            "- Biên tập viên (Editor): Đóng vai trò là \"người gác cổng\" kiểm duyệt nội dung của tòa soạn; Duyệt bài viết (cho phép chỉnh sửa nội dung, gán chuyên mục, thẻ tag, xuất bản lên trang chủ); Từ chối bài viết (yêu cầu nhập lý do từ chối để hệ thống gửi thông báo phản hồi lại cho Phóng viên sửa đổi); Kiểm duyệt bình luận của độc giả; Kích hoạt chạy bot RPA cào tin tự động từ giao diện Dashboard.",
            "- Quản trị viên (Admin): Quản trị toàn bộ hệ thống; Quản lý danh sách người dùng (cấp quyền, thay đổi vai trò giữa Độc giả, Phóng viên, Biên tập viên, khóa/mở khóa tài khoản); Xem nhật ký hệ thống (Audit Log) ghi nhận mọi hành động nhạy cảm; Quản lý ngân sách nhuận bút của phóng viên và các vị trí quảng cáo hiển thị trên trang chủ."
        ]},
        
        {"type": "heading", "text": "3.2 Đặc Tả Use-Case Hệ Thống", "level": 2},
        {"type": "text", "text": "Dưới đây là đặc tả chi tiết của một số Use-case cốt lõi trong hệ thống:"},
        
        {"type": "heading", "text": "Đặc tả Use-case: Soạn thảo và gửi duyệt bài viết", "level": 3},
        {"type": "table", "headers": ["Thuộc tính", "Mô tả"], "rows": [
            ["Tên Use-case", "Soạn thảo và gửi duyệt bài viết"],
            ["Tác nhân", "Phóng viên (Journalist)"],
            ["Mục tiêu", "Tạo bài viết mới và gửi lên Biên tập viên chờ duyệt để xuất bản."],
            ["Tiền điều kiện", "Người dùng đã đăng nhập thành công với vai trò Phóng viên."],
            ["Luồng sự kiện chính", "1. Phóng viên truy cập trang tạo bài viết mới.\n2. Phóng viên nhập tiêu đề, tóm tắt, chọn chuyên mục, ảnh đại diện và soạn thảo nội dung qua CKEditor.\n3. Phóng viên có thể lưu nháp (trạng thái Soạn thảo) hoặc click nút 'Gửi duyệt' (trạng thái Chờ duyệt).\n4. Hệ thống kiểm tra tính hợp lệ của dữ liệu và lưu vào cơ sở dữ liệu.\n5. Hệ thống gửi thông báo cho Biên tập viên."],
            ["Hậu điều kiện", "Bài viết được tạo thành công trong CSDL với trạng thái 'Chờ duyệt'."]
        ]},
        
        {"type": "heading", "text": "Đặc tả Use-case: Kiểm duyệt bài viết", "level": 3},
        {"type": "table", "headers": ["Thuộc tính", "Mô tả"], "rows": [
            ["Tên Use-case", "Kiểm duyệt bài viết"],
            ["Tác nhân", "Biên tập viên (Editor)"],
            ["Mục tiêu", "Xem xét nội dung bài viết chờ duyệt, quyết định xuất bản hoặc từ chối duyệt."],
            ["Tiền điều kiện", "Biên tập viên đã đăng nhập thành công và có bài viết ở trạng thái Chờ duyệt."],
            ["Luồng sự kiện chính", "1. Biên tập viên truy cập Dashboard duyệt bài, chọn bài viết cần duyệt.\n2. Hệ thống hiển thị chi tiết bài viết.\n3. Biên tập viên kiểm tra nội dung, có thể chỉnh sửa lại tiêu đề, chuyên mục, thẻ tag.\n4. Nếu duyệt: Chọn 'Xuất bản', đặt lịch xuất bản. Trạng thái đổi thành 'Đã xuất bản'.\n5. Nếu từ chối: Nhập lý do từ chối duyệt. Trạng thái đổi thành 'Soạn thảo', hệ thống lưu lý do từ chối và gửi thông báo cho phóng viên."],
            ["Hậu điều kiện", "Bài viết chuyển sang trạng thái mới, phóng viên nhận được thông báo phản hồi."]
        ]},

        {"type": "heading", "text": "Đặc tả Use-case: Thu thập tin tự động bằng RPA", "level": 3},
        {"type": "table", "headers": ["Thuộc tính", "Mô tả"], "rows": [
            ["Tên Use-case", "Thu thập tin tự động bằng RPA"],
            ["Tác nhân", "Biên tập viên (Editor) hoặc Hệ thống chạy tự động"],
            ["Mục tiêu", "Tự động cào dữ liệu tin tức từ VnExpress, dùng AI tóm tắt và lưu thành bài viết chờ duyệt."],
            ["Tiền điều kiện", "Hệ thống kết nối Internet ổn định, cấu hình đầy đủ GEMINI_API_KEY."],
            ["Luồng sự kiện chính", "1. Biên tập viên kích hoạt Bot RPA từ Dashboard hoặc cron job kích hoạt.\n2. Bot đọc file RSS của VnExpress để lấy danh sách bài viết mới nhất.\n3. Với mỗi bài viết chưa có trong hệ thống, Bot dùng BeautifulSoup tải chi tiết trang và phân tích nội dung.\n4. Bot gửi nội dung thô qua Gemini API để lấy tóm tắt ngắn và thẻ tag dạng JSON.\n5. Bot lưu thông tin bài viết vào CSDL dưới dạng bài viết mới của tác giả 'bot_rpa' ở trạng thái Chờ duyệt."],
            ["Hậu điều kiện", "Các bài viết mới được cào về thành công ở trạng thái Chờ duyệt để Editor kiểm duyệt."]
        ]},

        {"type": "heading", "text": "Đặc tả Use-case: Nâng cấp Premium qua VNPay", "level": 3},
        {"type": "table", "headers": ["Thuộc tính", "Mô tả"], "rows": [
            ["Tên Use-case", "Nâng cấp Premium qua VNPay"],
            ["Tác nhân", "Độc giả (Reader)"],
            ["Mục tiêu", "Thanh toán phí nâng cấp tài khoản để đọc tin tức Premium giới hạn."],
            ["Tiền điều kiện", "Độc giả đã đăng nhập tài khoản thông thường."],
            ["Luồng sự kiện chính", "1. Độc giả click 'Nâng cấp Premium' và xác nhận thanh toán.\n2. Hệ thống tạo giao dịch VNPay, tạo chữ ký HMAC-SHA512 và chuyển hướng người dùng sang VNPay Gateway.\n3. Độc giả thực hiện giao dịch thành công trên VNPay.\n4. VNPay redirect về trang vnpay_return của website kèm mã trạng thái giao dịch.\n5. Hệ thống xác minh chữ ký bảo mật từ VNPay, nâng cấp người dùng thành Premium, lưu lịch sử giao dịch."],
            ["Hậu điều kiện", "Tài khoản của độc giả được nâng cấp thành công thành Premium, ghi nhận giao dịch thành công."]
        ]},

        {"type": "heading", "text": "3.3 Cấu Trúc Cơ Sở Dữ Liệu Chi Tiết", "level": 2},
        {"type": "text", "text": "Hệ thống sử dụng cơ sở dữ liệu quan hệ được thiết kế chuẩn hóa tối ưu. Dưới đây là cấu trúc chi tiết của các bảng trong CSDL:"},
        
        {"type": "heading", "text": "Bảng NguoiDung (Kế thừa AbstractUser)", "level": 3},
        {"type": "table", "headers": ["Tên trường", "Kiểu dữ liệu", "Khóa", "Mô tả"], "rows": [
            ["maNguoiDung", "AutoField", "PK", "Mã định danh người dùng tự tăng"],
            ["username", "CharField(150)", "Unique", "Tên đăng nhập hệ thống"],
            ["hoTen", "CharField(100)", "Nullable", "Họ và tên đầy đủ"],
            ["email", "EmailField", "", "Địa chỉ email liên hệ"],
            ["vaiTro", "CharField(50)", "", "Vai trò (Độc giả, Phóng viên, Biên tập, Admin)"],
            ["is_premium_user", "BooleanField", "", "Đánh dấu tài khoản Premium (True/False)"]
        ]},

        {"type": "heading", "text": "Bảng ChuyenMuc", "level": 3},
        {"type": "table", "headers": ["Tên trường", "Kiểu dữ liệu", "Khóa", "Mô tả"], "rows": [
            ["maChuyenMuc", "AutoField", "PK", "Mã chuyên mục tự tăng"],
            ["tenChuyenMuc", "CharField(100)", "", "Tên chuyên mục tin tức"],
            ["moTa", "TextField", "Nullable", "Mô tả chi tiết chuyên mục"]
        ]},

        {"type": "heading", "text": "Bảng TheTag", "level": 3},
        {"type": "table", "headers": ["Tên trường", "Kiểu dữ liệu", "Khóa", "Mô tả"], "rows": [
            ["maThe", "AutoField", "PK", "Mã thẻ tag tự tăng"],
            ["tenThe", "CharField(50)", "", "Tên nhãn thẻ tag bài viết"]
        ]},

        {"type": "heading", "text": "Bảng BaiViet", "level": 3},
        {"type": "table", "headers": ["Tên trường", "Kiểu dữ liệu", "Khóa", "Mô tả"], "rows": [
            ["maBaiViet", "AutoField", "PK", "Mã bài viết tự tăng"],
            ["chuyenMuc_id", "ForeignKey", "FK", "Liên kết bảng ChuyenMuc (Cascade)"],
            ["tieuDe", "CharField(255)", "", "Tiêu đề bài viết"],
            ["slug", "SlugField", "Unique", "Đường dẫn URL thân thiện"],
            ["noiDung", "RichTextField", "", "Nội dung soạn thảo CKEditor"],
            ["tomTat", "TextField", "Nullable", "Tóm tắt ngắn gọn bài viết"],
            ["is_premium", "BooleanField", "", "Đánh dấu bài viết giới hạn Premium"],
            ["ngayTao", "DateTimeField", "", "Thời gian tạo bài viết"],
            ["ngayXuatBan", "DateTimeField", "Nullable", "Thời gian xuất bản bài viết công khai"],
            ["trangThai", "CharField(50)", "", "Trạng thái bài viết (Soạn thảo, Chờ duyệt, Đã xuất bản)"],
            ["luotXem", "IntegerField", "", "Số lượt đọc bài viết"],
            ["phongVien_id", "ForeignKey", "FK", "Liên kết bảng NguoiDung làm Phóng viên soạn thảo"],
            ["bienTapVien_id", "ForeignKey", "FK, Null", "Liên kết bảng NguoiDung làm Biên tập viên duyệt bài"],
            ["anhDaiDien", "ImageField", "Nullable", "Ảnh đại diện bài viết trong thư mục media"]
        ]},

        {"type": "heading", "text": "Bảng BinhLuan", "level": 3},
        {"type": "table", "headers": ["Tên trường", "Kiểu dữ liệu", "Khóa", "Mô tả"], "rows": [
            ["maBinhLuan", "AutoField", "PK", "Mã bình luận tự tăng"],
            ["parent_id", "ForeignKey", "FK, Null", "Liên kết đệ quy bình luận cha để phản hồi bình luận"],
            ["baiViet_id", "ForeignKey", "FK", "Liên kết bài viết nhận bình luận"],
            ["nguoiDung_id", "ForeignKey", "FK", "Người viết bình luận"],
            ["noiDung", "TextField", "", "Nội dung bình luận văn bản"],
            ["thoiGian", "DateTimeField", "", "Thời gian gửi bình luận"],
            ["daKiemDuyet", "BooleanField", "", "Biên tập viên đã duyệt để hiển thị (True/False)"]
        ]},

        {"type": "heading", "text": "Bảng TuLieuMedia", "level": 3},
        {"type": "table", "headers": ["Tên trường", "Kiểu dữ liệu", "Khóa", "Mô tả"], "rows": [
            ["maMedia", "AutoField", "PK", "Mã tư liệu tự tăng"],
            ["baiViet_id", "ForeignKey", "FK", "Bài viết đính kèm tư liệu"],
            ["tenFile", "CharField(255)", "", "Tên file gốc tải lên"],
            ["loaiFile", "CharField(50)", "", "Định dạng file (image, video, pdf)"],
            ["duongDan", "FileField", "", "Đường dẫn tệp tin trong lưu trữ hệ thống"]
        ]},

        {"type": "heading", "text": "Bảng NhatKyHeThong", "level": 3},
        {"type": "table", "headers": ["Tên trường", "Kiểu dữ liệu", "Khóa", "Mô tả"], "rows": [
            ["maLog", "AutoField", "PK", "Mã log nhật ký tự tăng"],
            ["nguoiDung_id", "ForeignKey", "FK", "Người thực hiện hành động"],
            ["hanhDong", "CharField(255)", "", "Mô tả hành động nhạy cảm (Sửa đổi, Khóa tài khoản...)"],
            ["thoiGian", "DateTimeField", "", "Thời gian thực hiện hành động"]
        ]},

        {"type": "heading", "text": "Bảng LichSuGiaoDich", "level": 3},
        {"type": "table", "headers": ["Tên trường", "Kiểu dữ liệu", "Khóa", "Mô tả"], "rows": [
            ["id", "AutoField", "PK", "Khóa chính tự tăng"],
            ["maGiaoDich", "CharField(100)", "Unique", "Mã tham chiếu giao dịch gửi sang VNPay (TxnRef)"],
            ["nguoiDung_id", "ForeignKey", "FK", "Độc giả thực hiện giao dịch"],
            ["soTien", "IntegerField", "", "Số tiền thanh toán giao dịch (VND)"],
            ["trangThai", "CharField(50)", "", "Trạng thái (Đang xử lý, Thành công, Thất bại)"],
            ["ngayGiaoDich", "DateTimeField", "", "Thời gian giao dịch khởi tạo"],
            ["maGD_VNPay", "CharField(100)", "Nullable", "Mã giao dịch trả về từ hệ thống VNPay"]
        ]}
    ]

    chuong4_content = [
        {"type": "heading", "text": "4.1 Kiến Trúc Mã Nguồn Dự Án Django", "level": 2},
        {"type": "text", "text": "Dự án được triển khai với cấu trúc thư mục rõ ràng theo đúng tiêu chuẩn của Django Framework:"},
        {"type": "list", "items": [
            "- news_project/: Thư mục cấu hình cốt lõi của dự án (settings.py chứa cấu hình CSDL, static, media, API keys; urls.py chứa định tuyến URL chính).",
            "- news_system/: App chính của hệ thống chứa: models.py (khai báo các bảng dữ liệu), views.py (xử lý logic nghiệp vụ với hơn 30 view chi tiết), forms.py (xử lý validation biểu mẫu nhập liệu), tasks.py (chứa các job chạy ngầm), và vnpay.py (chứa logic ký bảo mật VNPay).",
            "- templates/: Chứa các file giao diện HTML được chia nhóm theo các vai trò người dùng (journalist/ cho phóng viên, editor/ cho biên tập viên, admin_panel/ cho quản trị viên và public/ cho độc giả).",
            "- static/: Chứa các file CSS tùy biến (`style.css`), các file JS điều khiển và thư viện bên ngoài."
        ]},

        {"type": "heading", "text": "4.2 Thuật Toán Và Luồng Hoạt Động Của Bot RPA", "level": 2},
        {"type": "text", "text": "Trái tim của module tự động hóa trong tòa soạn báo là Command Bot RPA được viết trong file `run_rpa.py`. Thuật toán cào tin tức tự động hoạt động theo các bước như sau:"},
        {"type": "list", "items": [
            "Bước 1: Khởi động - Kiểm tra tài khoản bot 'bot_rpa' trong cơ sở dữ liệu. Nếu chưa có, bot tự động tạo tài khoản với vai trò Phóng viên để có quyền đẩy bài viết mới vào hệ thống.",
            "Bước 2: Kết nối RSS - Bot gửi request lấy dữ liệu XML từ VnExpress RSS feed mới nhất. Sử dụng thư viện BeautifulSoup XML parser để trích xuất danh sách 3 bài viết mới nhất.",
            "Bước 3: Lọc trùng lặp - Đối chiếu tiêu đề bài viết cào được với các bài viết hiện tại trong CSDL. Bài nào đã tồn tại sẽ được bỏ qua để tránh trùng lặp nội dung.",
            "Bước 4: Trích xuất nội dung - Truy cập link chi tiết của bài báo. Tìm kiếm thẻ article có class 'fck_detail'. Tiến hành lọc bỏ toàn bộ mã độc hại, quảng cáo, script và giữ lại thẻ chứa nội dung chính dạng HTML để chèn trực tiếp vào RichTextEditor.",
            "Bước 5: Tải hình ảnh - Tìm ảnh đại diện chất lượng cao từ thẻ meta og:image. Tải ảnh về thông qua thư viện requests và lưu trữ trực tiếp vào thư mục media/articles/ của Django.",
            "Bước 6: Trí tuệ nhân tạo Gemini - Gửi văn bản thô cào được qua Gemini API kèm prompt yêu cầu tóm tắt chính xác trong 2 câu và phân tích trích xuất 3 thẻ tag liên quan dưới dạng chuỗi JSON. Dữ liệu trả về được parse và lưu trữ trực tiếp vào bảng BaiViet ở trạng thái Chờ duyệt."
        ]},

        {"type": "heading", "text": "4.3 Kết Quả Kiểm Thử Hệ Thống (Testing Matrix)", "level": 2},
        {"type": "text", "text": "Quá trình kiểm thử được thực hiện với các kịch bản kiểm định phân quyền và các luồng xử lý chính để đảm bảo hệ thống vận hành an toàn, chính xác tuyệt đối:"},
        {"type": "table", "headers": ["TC ID", "Chức năng", "Tác nhân", "Dữ liệu đầu vào", "Kết quả mong đợi", "Kết quả thực tế", "Trạng thái"], "rows": [
            ["TC01", "Đăng ký tài khoản", "Độc giả", "username='anngo', password='123'", "Tạo tài khoản thành công, mặc định vai trò Độc giả.", "Đúng như mong đợi", "Đạt"],
            ["TC02", "Đăng nhập hệ thống", "Độc giả", "Đăng nhập tài khoản 'anngo'", "Đăng nhập thành công, chuyển hướng về trang chủ.", "Đúng như mong đợi", "Đạt"],
            ["TC03", "Truy cập Dashboard PV", "Độc giả", "Vào đường dẫn /phong-vien/", "Bị chặn, hiển thị trang báo lỗi 403 Forbidden.", "Đúng như mong đợi", "Đạt"],
            ["TC04", "Soạn thảo bài viết", "Phóng viên", "Tiêu đề trống, click Gửi duyệt", "Báo lỗi yêu cầu điền Tiêu đề bài viết.", "Đúng như mong đợi", "Đạt"],
            ["TC05", "Gửi duyệt bài viết", "Phóng viên", "Bài viết đầy đủ thông tin", "Lưu bài viết thành công với trạng thái Chờ duyệt.", "Đúng như mong đợi", "Đạt"],
            ["TC06", "Kiểm duyệt bài viết", "Biên tập", "Click 'Xuất bản' bài viết", "Bài chuyển sang trạng thái Đã xuất bản, hiện trên trang chủ.", "Đúng như mong đợi", "Đạt"],
            ["TC07", "Từ chối duyệt bài", "Biên tập", "Click 'Từ chối', nhập lý do sửa", "Bài viết đổi về trạng thái Soạn thảo, gửi thông báo lý do cho PV.", "Đúng như mong đợi", "Đạt"],
            ["TC08", "Đọc tin Premium", "Độc giả", "Tài khoản thường đọc bài Premium", "Chặn đọc nội dung, hiển thị yêu cầu nâng cấp Premium.", "Đúng như mong đợi", "Đạt"],
            ["TC09", "Nâng cấp Premium", "Độc giả", "Click nâng cấp tài khoản", "Tạo transaction và chuyển hướng đến cổng VNPay Sandbox.", "Đúng như mong đợi", "Đạt"],
            ["TC10", "Thanh toán thành công", "Độc giả", "Giao dịch thành công trên VNPay", "VNPay redirect về, tài khoản được chuyển thành Premium.", "Đúng như mong đợi", "Đạt"],
            ["TC11", "Thanh toán thất bại", "Độc giả", "Hủy giao dịch tại VNPay Gateway", "Trang thông báo giao dịch thất bại, giữ nguyên tài khoản thường.", "Đúng như mong đợi", "Đạt"],
            ["TC12", "Bình luận tin tức", "Độc giả", "Nhập nội dung bình luận", "Bình luận được lưu ở trạng thái chờ Biên tập viên kiểm duyệt.", "Đúng như mong đợi", "Đạt"],
            ["TC13", "Duyệt bình luận", "Biên tập", "Click duyệt bình luận", "Bình luận chính thức hiển thị công khai dưới bài viết.", "Đúng như mong đợi", "Đạt"],
            ["TC14", "Chạy bot RPA", "Biên tập", "Kích hoạt cào tin tức từ Dashboard", "Cào thành công tin VnExpress, tạo bản nháp trạng thái Chờ duyệt.", "Đúng như mong đợi", "Đạt"],
            ["TC15", "Nhật ký hệ thống", "Admin", "Admin kiểm tra trang Audit Log", "Hiển thị đầy đủ lịch sử hoạt động nhạy cảm trong hệ thống.", "Đúng như mong đợi", "Đạt"]
        ]}
    ]

    ket_luan_content = [
        {"type": "heading", "text": "1. Những Kết Quả Đạt Được", "level": 2},
        {"type": "text", "text": "Sau thời gian nghiên cứu và thực hiện đề tài tại SDC, sinh viên đã hoàn thành xuất sắc các mục tiêu đề ra:"},
        {"type": "list", "items": [
            "- Về mặt học thuật: Làm chủ ngôn ngữ lập trình Python và Django Framework, hiểu rõ kiến trúc Model-View-Template (MVT); Nắm vững kỹ thuật lập trình web đáp ứng với Bootstrap 5; Làm chủ công nghệ tự động hóa RPA bằng Selenium WebDriver kết hợp API Trí tuệ nhân tạo Google Gemini để tự động hóa xử lý nội dung.",
            "- Về mặt sản phẩm: Xây dựng thành công ứng dụng Web tòa soạn báo điện tử \"Tin Tức 24h\" hoàn thiện với đầy đủ quy trình nghiệp vụ thực tế; Cơ chế phân quyền phân vai chặt chẽ, kiểm duyệt bài viết và bình luận khép kín; Triển khai thành công module RPA cào tin tự động giúp giảm tải nhân lực; Tích hợp thành công cổng thanh toán VNPay phục vụ kinh doanh nội dung số Premium."
        ]},
        
        {"type": "heading", "text": "2. Hạn Chế Của Hệ Thống", "level": 2},
        {"type": "text", "text": "Mặc dù đạt được những kết quả khả quan, hệ thống vẫn tồn tại một số hạn chế cần khắc phục:"},
        {"type": "list", "items": [
            "- Kịch bản RPA cào tin phụ thuộc nhiều vào cấu trúc mã HTML của trang web nguồn (VnExpress). Khi trang nguồn thay đổi thiết kế giao diện, kịch bản cào tin cần phải được cấu hình lại.",
            "- Chưa có hệ thống trao đổi thông tin trực tuyến (Real-time Chat) trực tiếp trên Web giữa Phóng viên và Biên tập viên để trao đổi sửa đổi bài viết nhanh hơn."
        ]},
        
        {"type": "heading", "text": "3. Hướng Phát Triển Tiếp Theo", "level": 2},
        {"type": "text", "text": "Để nâng cấp hệ thống trở nên chuyên nghiệp và đáp ứng nhu cầu thực tế tốt hơn, hướng phát triển tiếp theo bao gồm:"},
        {"type": "list", "items": [
            "- Xây dựng bộ cào tin thông minh tự học cấu trúc (AI-based Web Scraper) để tự động thích ứng với sự thay đổi giao diện của các trang nguồn.",
            "- Tích hợp hệ thống đề xuất bài viết tự động (Recommendation System) dựa trên hành vi đọc tin của độc giả bằng mô hình học máy (Machine Learning).",
            "- Phát triển ứng dụng di động (Mobile App) trên nền tảng Hybrid (React Native hoặc Flutter) sử dụng chung cơ sở dữ liệu và hệ thống API của Web."
        ]}
    ]

    loi_cam_on_content = [
        {"type": "text", "text": "Lời đầu tiên, em xin bày tỏ lòng biết ơn sâu sắc và chân thành nhất tới Ban Giám hiệu cùng toàn thể quý thầy cô giáo Trường Đại học Đà Nẵng, những người đã luôn tận tụy truyền đạt kiến thức, dạy dỗ và đồng hành cùng em trong suốt những năm học vừa qua. Những tri thức lý thuyết vững chắc cùng sự định hướng khoa học từ quý thầy cô chính là bệ phóng vững chãi, giúp em có đủ tự tin và năng lực chuyên môn để bước vào giai đoạn thực tập nghề nghiệp đầy thực tế và thử thách này."},
        {"type": "text", "text": "Đặc biệt, em xin gửi lời cảm ơn chân thành nhất tới Ban Giám đốc và toàn thể các anh chị cán bộ, kỹ sư đang công tác tại Trung tâm Phát triển Phần mềm Đại học Đà Nẵng (SDC) – đơn vị đã tiếp nhận, tạo điều kiện thuận lợi nhất và cung cấp một môi trường làm việc vô cùng năng động, chuyên nghiệp để em hoàn thành kỳ thực tập. Sự cởi mở, thân thiện và tinh thần trách nhiệm cao của mọi người tại SDC đã giúp em nhanh chóng hòa nhập, học hỏi thêm nhiều kiến thức mới và làm quen với quy trình phát triển dự án phần mềm thực tế."},
        {"type": "text", "text": "Trong suốt quá trình thực hiện đề tài thực tập tại Trung tâm, em đã nhận được sự hướng dẫn hết sức tận tâm, chỉ bảo chi tiết từ thầy hướng dẫn khoa học ThS. Đỗ Đắc Bình cùng kỹ sư hướng dẫn trực tiếp KS. Nguyễn Văn B. Các thầy và các anh đã không quản ngại thời gian bận rộn để định hướng đề tài, giải đáp những vướng mắc chuyên môn, truyền đạt những kinh nghiệm thực tế quý báu về thiết kế hệ thống, tối ưu hóa mã nguồn Django cũng như kỹ thuật xây dựng và kiểm thử robot RPA. Nhờ sự chỉ dẫn sát sao đó, em mới có thể từng bước làm chủ công nghệ, vượt qua các khó khăn kỹ thuật để hoàn thành hệ thống và báo cáo thực tập này một cách trọn vẹn."},
        {"type": "text", "text": "Khoảng thời gian thực tập tại SDC không chỉ giúp em củng cố, áp dụng những kiến thức đã học trên ghế nhà trường vào việc phát triển ứng dụng web thực tiễn mà còn giúp em rèn luyện những kỹ năng mềm vô cùng quan trọng như kỹ năng làm việc nhóm, kỹ năng giải quyết vấn đề, tư duy logic và phong cách làm việc chuyên nghiệp, có kỷ luật của một kỹ sư phần mềm thực thụ. Đây sẽ là những hành trang quý giá nhất giúp em vững vàng hơn trên con đường phát triển sự nghiệp sau này."},
        {"type": "text", "text": "Mặc dù đã cố gắng hết sức, nghiêm túc đầu tư nghiên cứu và hoàn thành đề tài dưới sự hướng dẫn của quý thầy cô và các anh chị tại đơn vị, nhưng do giới hạn về kiến thức và kinh nghiệm thực tiễn nên báo cáo thực tập nhận thức này chắc chắn không tránh khỏi những thiếu sót và hạn chế nhất định. Kính mong nhận được sự thông cảm, chỉ bảo và những ý kiến đóng góp quý báu từ quý thầy cô giáo cùng các chuyên gia để đề tài của em ngày càng hoàn thiện và có tính ứng dụng cao hơn."},
        {"type": "text", "text": "Một lần nữa, em xin kính chúc quý thầy cô giáo Trường Đại học Đà Nẵng cùng Ban Giám đốc, các anh chị đồng nghiệp tại Trung tâm Phát triển Phần mềm (SDC) luôn dồi dào sức khỏe, hạnh phúc và gặt hái được nhiều thành công hơn nữa trong sự nghiệp cao quý của mình."},
        {"type": "text", "text": "Em xin chân thành cảm ơn!"}
    ]

    references_content = [
        {"type": "text", "text": "[1] Nguyễn Hữu Thể (2022), Giáo trình Lập trình Web với Python và Django, Nhà xuất bản Khoa học và Kỹ thuật."},
        {"type": "text", "text": "[2] Django Software Foundation (2026), Django Documentation Version 5.1, https://docs.djangoproject.com/."},
        {"type": "text", "text": "[3] Al Sweigart (2020), Automate the Boring Stuff with Python, 2nd Edition, No Starch Press."},
        {"type": "text", "text": "[4] Selenium HQ (2025), Selenium Browser Automation Project Documentation, https://www.selenium.dev/documentation/."},
        {"type": "text", "text": "[5] Công ty Cổ phần Giải pháp Thanh toán Việt Nam - VNPAY (2025), Tài liệu tích hợp cổng thanh toán VNPAY-QR phiên bản 2.1.0, https://sandbox.vnpayment.vn/apis/docs/."}
    ]

    # ----------------------------------------------------
    # HÀM BỔ TRỢ CHÈN NỘI DUNG VỚI ĐỊNH DẠNG PHÙ HỢP
    # ----------------------------------------------------
    
    def add_custom_content(target_para, content_list):
        for item in content_list:
            if item["type"] == "text":
                new_p = target_para.insert_paragraph_before(item["text"])
                new_p.style = doc.styles['Normal']
                # Định dạng chuẩn: Times New Roman, 13pt, Giãn dòng 1.5
                for run in new_p.runs:
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(13)
                new_p.paragraph_format.line_spacing = 1.5
                new_p.paragraph_format.space_after = Pt(6)
                
            elif item["type"] == "heading":
                new_p = target_para.insert_paragraph_before(item["text"])
                level = item.get("level", 2)
                if level == 2:
                    new_p.style = doc.styles['demuclon']
                elif level == 3:
                    new_p.style = doc.styles['Normal']
                    # Làm đậm tiêu đề phụ
                    for run in new_p.runs:
                        run.bold = True
                        run.font.name = 'Times New Roman'
                        run.font.size = Pt(13)
                else:
                    new_p.style = doc.styles['Normal']
                
                # Định dạng chung cho tiêu đề
                for run in new_p.runs:
                    run.font.name = 'Times New Roman'
                    if level == 2:
                        run.font.size = Pt(14)
                        run.bold = True
                new_p.paragraph_format.space_before = Pt(12)
                new_p.paragraph_format.space_after = Pt(6)
                
            elif item["type"] == "list":
                for line in item["items"]:
                    new_p = target_para.insert_paragraph_before(line)
                    new_p.style = doc.styles['Style normal + First line:  0.63 cm1']
                    for run in new_p.runs:
                        run.font.name = 'Times New Roman'
                        run.font.size = Pt(13)
                    new_p.paragraph_format.line_spacing = 1.5
                    new_p.paragraph_format.space_after = Pt(4)
                    
            elif item["type"] == "table":
                headers = item["headers"]
                rows = item["rows"]
                
                # Tạo bảng
                table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
                # Set table borders
                set_table_borders(table)
                
                # Header row
                hdr_cells = table.rows[0].cells
                for idx, header in enumerate(headers):
                    hdr_cells[idx].text = str(header)
                    set_cell_margins(hdr_cells[idx], top=80, bottom=80, left=120, right=120)
                    # Định dạng ô header
                    p = hdr_cells[idx].paragraphs[0]
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for run in p.runs:
                        run.bold = True
                        run.font.name = 'Times New Roman'
                        run.font.size = Pt(11)
                
                # Data rows
                for r_idx, row_data in enumerate(rows):
                    row_cells = table.rows[r_idx + 1].cells
                    for c_idx, val in enumerate(row_data):
                        row_cells[c_idx].text = str(val)
                        set_cell_margins(row_cells[c_idx], top=80, bottom=80, left=120, right=120)
                        # Định dạng ô nội dung
                        p = row_cells[c_idx].paragraphs[0]
                        p.paragraph_format.line_spacing = 1.15
                        for run in p.runs:
                            run.font.name = 'Times New Roman'
                            run.font.size = Pt(10.5)
                
                # Di chuyển bảng về vị trí trước paragraph chỉ định
                target_para._p.addprevious(table._tbl)
                
                # Thêm khoảng trống nhỏ sau bảng bằng paragraph trống
                spacer = target_para.insert_paragraph_before("")
                spacer.paragraph_format.space_after = Pt(8)

    # ----------------------------------------------------
    # THỰC HIỆN DUYỆT VÀ THAY THẾ TRONG DOCUMENT TEMPLATE
    # ----------------------------------------------------
    
    paragraphs = list(doc.paragraphs)
    
    for i, p in enumerate(paragraphs):
        text = p.text.strip().upper()
        
        # 1. Thay thế thông tin trang bìa
        if 'TÊN ĐỀ TÀI / CÔNG VIỆC' in text:
            p.clear()
            run = p.add_run('ĐỀ TÀI: XÂY DỰNG HỆ THỐNG QUẢN LÝ TÒA SOẠN BÁO ĐIỆN TỬ TÍCH HỢP TỰ ĐỘNG HÓA RPA')
            run.bold = True
            run.font.name = 'Times New Roman'
            run.font.size = Pt(16)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
        elif 'SINH VIÊN THỰC HIỆN' in text:
            p.clear()
            run = p.add_run('Sinh viên thực hiện       : Ngô Đức An')
            run.font.name = 'Times New Roman'
            run.font.size = Pt(13)
            
        elif 'LỚP' in text and ':' in p.text:
            p.clear()
            run = p.add_run('Lớp                     : 26TTNN01-01')
            run.font.name = 'Times New Roman'
            run.font.size = Pt(13)

        elif 'GIẢNG VIÊN HƯỚNG DẪN' in text:
            p.clear()
            run = p.add_run('Giảng viên hướng dẫn    : ThS. Đỗ Đắc Bình')
            run.font.name = 'Times New Roman'
            run.font.size = Pt(13)
            
        elif 'ĐƠN VỊ THỰC TẬP' in text:
            p.clear()
            run = p.add_run('Đơn vị thực tập         : SDC – Software Development Centre')
            run.font.name = 'Times New Roman'
            run.font.size = Pt(13)

        elif 'NGƯỜI HƯỚNG DẪN' in text:
            p.clear()
            run = p.add_run('Người hướng dẫn         : KS. Nguyễn Văn B')
            run.font.name = 'Times New Roman'
            run.font.size = Pt(13)
            
        elif '<ĐÂY LÀ ĐỀ TÀI MÀ ĐƠN VỊ THỰC TẬP' in text or 'HOẶC LÀ PHẦN NGHIÊN CỨU' in text:
            p.clear()
            
        # 2. Thay thế nội dung các chương mục
        elif 'PHẦN MỞ ĐẦU' in text and not '<' in text:
            if i+1 < len(paragraphs) and '<NÊU ĐƯỢC SỰ CẦN THIẾT' in paragraphs[i+1].text.upper():
                paragraphs[i+1].clear()
                add_custom_content(paragraphs[i+2], mo_dau_content)
                
        elif text.startswith('CHƯƠNG I: GIỚI THIỆU VỀ'):
            p.clear()
            run = p.add_run('CHƯƠNG I: GIỚI THIỆU VỀ CƠ QUAN THỰC TẬP (SDC)')
            run.bold = True
            run.font.name = 'Times New Roman'
            run.font.size = Pt(15)
            # Dọn dẹp các mục mẫu
            j = i + 1
            while j < len(paragraphs) and paragraphs[j].text.strip().upper() not in ['CHƯƠNG II: < CƠ SỞ LÝ THUYẾT>', 'CHƯƠNG II: < CƠ SỞ LÝ THUYẾT']:
                p_text = paragraphs[j].text.strip().upper()
                if p_text in ['CƠ QUAN THỰC TẬP', 'GIỚI THIỆU CHUNG', 'MỤC TIÊU HOẠT ĐỘNG', 'TỔ CHỨC HOẠT ĐỘNG', 'LĨNH VỰC HOẠT ĐỘNG', 'CÁC SẢN PHẨM/PHƯƠNG ÁN/GIẢI PHÁP'] or p_text.startswith('TÊN CƠ QUAN:') or p_text.startswith('ĐỊA CHỈ:') or p_text.startswith('EMAIL:') or p_text.startswith('WEBSITE:') or p_text.startswith('(TỪ PHẦN 2 ĐẾN PHẦN 6'):
                    paragraphs[j].clear()
                j += 1
            add_custom_content(paragraphs[i+1], chuong1_content)
            
        elif text.startswith('CHƯƠNG II: <'):
            p.clear()
            run = p.add_run('CHƯƠNG II: CƠ SỞ LÝ THUYẾT')
            run.bold = True
            run.font.name = 'Times New Roman'
            run.font.size = Pt(15)
            add_custom_content(paragraphs[i+1], chuong2_content)
            
        elif text.startswith('CHƯƠNG III:  <'):
            p.clear()
            run = p.add_run('CHƯƠNG III: PHÂN TÍCH THIẾT KẾ HỆ THỐNG')
            run.bold = True
            run.font.name = 'Times New Roman'
            run.font.size = Pt(15)
            add_custom_content(paragraphs[i+1], chuong3_content)
            
        elif text.startswith('CHƯƠNG IV:  <'):
            p.clear()
            run = p.add_run('CHƯƠNG IV: CÀI ĐẶT VÀ KIỂM THỬ')
            run.bold = True
            run.font.name = 'Times New Roman'
            run.font.size = Pt(15)
            add_custom_content(paragraphs[i+1], chuong4_content)
            
        elif 'KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN' in text:
            if i+1 < len(paragraphs) and '<KẾT LUẬN VỀ NHỮNG GÌ' in paragraphs[i+1].text.upper():
                paragraphs[i+1].clear()
                add_custom_content(paragraphs[i+2], ket_luan_content)
                
        elif 'LỜI CẢM ƠN' in text:
            add_custom_content(paragraphs[i+1], loi_cam_on_content)
            
        elif 'TÀI LIỆU THAM KHẢO' in text:
            # Chèn tài liệu tham khảo dưới đề mục
            add_custom_content(paragraphs[i+1], references_content)

    # Retry saving to alternative filenames if locked
    saved = False
    suffix = 1
    current_output_path = output_path
    while not saved:
        try:
            doc.save(current_output_path)
            print(f"THÀNH CÔNG: Đã tạo và lưu báo cáo hoàn chỉnh tại {current_output_path}")
            saved = True
        except PermissionError:
            base, ext = os.path.splitext(output_path)
            current_output_path = f"{base}_v{suffix}{ext}"
            suffix += 1
            if suffix > 20: # prevent infinite loop
                print(f"Lỗi: Không thể lưu file vì file gốc và tất cả các phiên bản thay thế đều bị khóa.")
                break
        except Exception as e:
            print(f"Lỗi khi lưu file: {e}")
            break

if __name__ == '__main__':
    generate_report()
