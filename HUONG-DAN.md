# HM Ai Office 2.0 — hướng dẫn

## Cài đặt
1. Chạy bộ cài `HM-Ai-Office-Setup-….exe`, rồi mở app bằng biểu tượng "HM Ai Office" trong menu Start hoặc trên Desktop. Lên bản mới thì đóng app rồi chạy bộ cài mới. Gỡ ở Settings → Apps.
   - **Dùng bản zip:** bấm đúp `cai-dat.bat`, lối tắt "HM Ai Office" trên Desktop sẽ mở bản này. Máy chưa có Python thì tệp này hỏi rồi mở trang tải; cài xong bấm đúp lại.
   - **Không phải cài sẵn mọi thứ.** Dùng tới tính năng nào mà máy thiếu phần mềm thì app hiện hộp "Cần cài thêm…": bấm **Mở trang tải** để tới trang chính thức, cài xong bấm **Cài xong, làm tiếp**, không phải mở lại app. Bấm **Để sau** thì thôi, phần khác của app vẫn chạy.
   - Git cần cho mọi dự án. Claude Code, Antigravity, Codex chỉ cần khi có người trong đội dùng AI đó. Node.js chỉ cần khi cho AI dùng trình duyệt riêng.
   - Nhắn cho người mà máy chưa có AI của họ thì tin vẫn giữ. Cài xong bấm nút **Cài …** trong khung chat của người đó là tin tự chạy.
2. Chỉ có trong bản zip: bấm đúp `chay-thu-tu-dong.bat` để chạy bộ kiểm tra tự động. Bộ này dùng AI giả lập, không tốn lượt.
3. Bấm đúp `thu-cli-that.bat` để thử với Claude và agy **thật**:
   - chạy trong một dự án tạm, tốn khoảng 5–8 lượt AI;
   - kết quả ghi vào `thu-cli-that-ket-qua.txt`, gửi tệp này cho AI đang sửa app giúp bạn.

## Cách làm việc
1. **Mở dự án.** Ở thanh bên (thu nhỏ hay mở rộng bằng nút khung có vạch dọc ở góc trên bên trái), bấm "Mở thư mục" hoặc "Dự án mới".
   - **Dự án mới:** ghi mục đích dự án, chọn AI dùng trong dự án, AI làm trưởng nhóm và AI dự phòng. App gợi ý đội theo ngành (SEO, marketing, phần mềm…), mỗi người có sẵn AI và model hợp với vai kèm một dòng lý do. Bạn sửa tên, chức danh, AI, model, bỏ bớt người rồi bấm "Lập đội". Trưởng nhóm tự bắt đầu ngay: đọc tài liệu, hỏi lại bạn, rồi trình kế hoạch. Ngành lạ thì trưởng nhóm tra một lần, lần sau app nhớ sẵn.
     - **Tài liệu tham khảo** (không bắt buộc): mỗi dòng một link hoặc một thư mục trên máy. Ô bên dưới ghi bạn muốn làm gì với nó, ví dụ "xem rồi lấy phần skill hợp với dự án". Trưởng nhóm xem xong sẽ hỏi lại bạn rồi mới lập kế hoạch. Trang cần đăng nhập thì app không mở được; tệp PDF, Word trên web thì tải về rồi đưa thư mục.
   - **Mở thư mục có sẵn:** lần đầu mở, đội gồm Trưởng nhóm (Claude) và Lập trình 1 (Antigravity). Thư mục đã có dự án (kể cả do người khác làm) thì app hỏi "Để Trưởng nhóm tìm hiểu?". Bấm "Tìm hiểu dự án" thì Trưởng nhóm đọc tài liệu, lịch sử và code (chỉ đọc, tốn một lượt), rồi tóm tắt đã xong gì, còn dở gì và đề xuất mục đích. Sửa cho đúng rồi bấm "Đúng rồi, lưu" để cả đội cùng biết. Phần đang sửa dở mà chưa commit thì nhân viên không thấy, nên commit trước khi giao việc. Muốn đội theo ngành thì vào Cài đặt dự án, ghi mục đích rồi bấm "Gợi ý đội theo mục đích".
   - App hiện thẻ "Lệnh kiểm tra cho cổng tự động". Duyệt lệnh test mà app đoán, hoặc tự sửa. Chưa có lệnh test thì thẻ duyệt việc ghi "⚠ Chưa có lệnh test": code chưa được chạy thử tự động. Về sau dự án có test (thường do trưởng nhóm giao viết ở giai đoạn đầu) thì app tự hiện lại thẻ này để bạn duyệt.
2. **Nói với Trưởng nhóm.** Cột bên phải trang Văn phòng có hai tab: **Chat** (mở sẵn với Trưởng nhóm) và **Phòng chung** (tin của cả đội). Bấm ô của ai thì Chat chuyển sang người đó, tin bạn đang gõ dở vẫn giữ. Trên điện thoại hay cửa sổ hẹp, cột này mở ra khi bấm vào một người hoặc nút "Phòng chung".
   - Trưởng nhóm hỏi lại bằng thẻ chọn: lựa chọn nên dùng đứng đầu, ghi "(khuyên dùng)".
   - Trưởng nhóm lập kế hoạch rồi trình cho bạn: thẻ "Duyệt kế hoạch" ở khối màu lớn đầu trang Văn phòng. Mọi việc cần bạn quyết đều hiện ở khối này, nhiều việc thì bấm tab ở đáy khối để chọn. Đang ở trang khác (Tài khoản, Bảng việc…) thì khối này bung to ra giữa màn hình; bấm "Thu gọn thẻ" thì còn một nút nhỏ để mở lại.
3. **Trưởng nhóm giao việc.** Thanh "Xong 1/4 · 25%" ở đầu trang cho biết đội làm tới đâu, bấm vào thì mở Bảng việc.
   - Ô **Tệp đang khóa** ở đầu Bảng việc (chữ xám, có ổ khóa) cho biết tệp nào đang có nhân viên giữ, việc nào và đang ở bước nào. Trong lúc đó app không cho giao việc khác sửa các tệp này. Việc xong (đã gộp) hay bị hủy thì tệp tự mở.
   - Mỗi việc làm trong một thư mục riêng `.van-phong-ai\viec\<mã>`, trên nhánh riêng `vp/viec-<mã>`.
   - Nhân viên chỉ được sửa tệp trong phạm vi được giao. Chưa rõ thì nhân viên hỏi trưởng nhóm, không hỏi bạn.
4. **Nhân viên làm xong.** App tự commit vào nhánh của việc, rồi chạy cổng kiểm tra:
   - phạm vi tệp;
   - lệnh test;
   - lệnh kiểm lỗi.

   Trượt thì app tự trả việc lại cho nhân viên. Qua thì trưởng nhóm rà soát.
5. **Thẻ "Đưa vào dự án chính".** Thẻ hiện ở khối màu lớn của trang Văn phòng khi trưởng nhóm đã hết lỗi. Nút "… thẻ chờ bạn quyết" ở đầu trang đưa bạn tới thẻ.
   - Thẻ có các nút: "Xem thay đổi", "Trả lại" (kèm lý do) và "Nhờ rà độc lập" (một AI khác hãng đọc lại code).
   - **Chỉ khi bạn bấm "Đưa vào dự án chính" thì mới gộp.** Gộp xong, app chạy lại lệnh kiểm tra trên dự án chính. Hỏng thì app tự hoàn tác lần gộp.
6. **Nhắn thẳng cho nhân viên.** Bấm bàn của nhân viên.
   - Nhân viên đang rảnh thì tin nhắn trở thành một "việc giao thẳng".
   - Việc giao thẳng không qua trưởng nhóm rà, nhưng vẫn vào dự án chính qua thẻ duyệt.

## Đọc một ô AI
- **Vòng quanh ảnh:** lượt 5 giờ **còn lại** (Codex miễn phí: lượt 30 ngày). Còn nguyên thì vòng đầy, dùng tới đâu rút tới đó. **Số bên phải, ví dụ 95% / 43%:** lượt 5 giờ còn lại / lượt tuần còn lại. Ngữ cảnh xem trong khung chat hoặc bấm vào số %. Đầy thì AI tự tóm tắt những gì đã bàn (nén) rồi làm tiếp ở phiên mới, tốn thêm một lượt. Trưởng nhóm còn nén sớm lúc chuyển giai đoạn (nếu đã quá nửa ngưỡng), và việc bị trả lại từ lần 2 thì nhân viên nén để làm lại với đầu óc sạch.
- Xanh là còn trên 50%, vàng từ 50% trở xuống, đỏ từ 20% trở xuống. Bấm ảnh hoặc số % để xem bảng hạn mức.
- Trong bảng đó, vạch đứng trên thanh tuần là mức nên còn nếu dùng đều mỗi ngày. **Vượt 13%** là đang dùng nhanh hơn mức đó.
- App tự hỏi lại số mỗi phút khi cửa sổ đang mở, không tốn lượt; nút ↻ để hỏi ngay. Riêng Codex chỉ có số mới khi đang kết nối. Giờ của số nằm ở đầu bảng.
- **Xem chi tiết và ngữ cảnh** cho biết ngữ cảnh gồm những phần nào (chỉ Claude cho biết từng phần).
- **Dòng thời gian** bên phải mỗi người: thanh màu là lúc người đó thật sự làm, màu theo hãng AI. Vạch dọc là bây giờ. Sau vạch, ô vàng là việc đợi bạn quyết (bấm để mở thẻ), ô nét đứt là việc chưa tới. Ngày dài thì kéo ngang để xem lại buổi sáng.
- **Thông báo:** khi bạn đang ở cửa sổ khác mà có việc cần bạn quyết hoặc AI nhắn tin, biểu tượng app ở thanh tác vụ sáng lên và Windows hiện thông báo nổi; bấm vào thông báo thì mở app. Bật tắt trong **Cài đặt**.
- **Sao lưu:** vào **Cài đặt**, mục “Sao lưu”, chọn một thư mục (nên là OneDrive hoặc Google Drive). App tự lưu mỗi ngày một lần khi mở app và giữ 10 bản gần nhất; nút “Sao lưu ngay” để lưu liền. Bản sao có chat, việc, bộ nhớ, bài học, kỹ năng và cài đặt; **không có code của dự án**, key hay đăng nhập của các AI. **Khôi phục:** cũng ở mục này, chọn một bản sao rồi bấm “Xem rồi khôi phục…”. App tự lưu hiện trạng trước, nên khôi phục nhầm thì chọn bản “lưu trước lần khôi phục” để quay lại. Sang máy mới: mở thư mục dự án trong app trước, chọn thư mục sao lưu, rồi khôi phục; sau đó đăng nhập lại các AI.
- **Sáu bố cục:** vào **Cài đặt**, mục “Bố cục trang Văn phòng”, bấm là đổi ngay. Điện thoại và cửa sổ hẹp luôn dùng bố cục Văn phòng.
- **Chủ đề màu:** cũng trong **Cài đặt**, mục “Chủ đề sáng” và “Chủ đề tối”. Ba chủ đề có họa tiết kiểu Trung Quốc: **Thủy mặc** (giấy, mực, núi), **Cung đình** (đỏ son viền vàng), **Thanh Hoa** (men trắng hoa lam). Ba chủ đề có họa tiết Việt Nam: **Đông Hồ** (giấy điệp, nét khắc gỗ, đầm sen), **Đông Sơn** (mặt trống đồng), **Phố Hội** (tường vàng, mái ngói, đèn lồng). Mỗi cái có thêm bản đêm.
  - **Văn phòng:** việc cần bạn quyết ở trên, đội ở dưới, chat mở sẵn bên phải.
  - **Văn phòng cổ điển:** phòng chung ở giữa, dãy bàn của đội ở đáy. Bấm vào bàn thì mở cửa sổ chat, bấm lần nữa thì đóng.
  - **Trò chuyện:** chọn người bên trái, nhắn ở giữa, xem kế hoạch bên phải.
  - **Dòng thời gian:** mỗi giai đoạn của dự án một hàng, bấm vào để mở ra từng việc. Thanh màu là giờ làm thật trong hôm nay. Bên phải vạch hiện tại là bước đang tới của việc, ô vàng là việc đợi bạn quyết. Giai đoạn đã xong ghi luôn đã có những gì.
  - **Sơ đồ việc:** mỗi giai đoạn một khung, các việc trong khung nối với nhau theo thứ tự phải đợi. Khung xanh lá là đã xong, khung viền xanh dương là đang làm, khung nét đứt là chưa tới. Bốn vạch nhỏ dưới mỗi việc là bốn bước: làm, kiểm tra, rà soát, đưa vào dự án. Việc AI đang chạy có tia cầu vồng. Có thẻ mới cần bạn quyết thì thẻ tự bật ra; đã thu gọn thì bấm việc màu vàng để mở lại; việc khác bấm để xem nhật ký. Kéo nền để di chuyển, hoặc bấm **Vừa màn hình**, **Tới chỗ đang làm**. Sơ đồ có mọi kế hoạch của dự án, mỗi kế hoạch một hàng; bấm **Cả dự án** để nhìn hết một lượt. Cuối mỗi hàng có ô **Báo cáo**, bấm để mở báo cáo đầy đủ; nút **Báo cáo** ở đầu trang mở báo cáo mới nhất trong mọi bố cục.
  - **Văn phòng 3D:** cả đội là nhân vật trong một văn phòng 3D. Ai đang làm thì ngồi vào bàn, rảnh thì đi lại nghỉ ngơi, chờ bạn quyết thì có nhãn vàng. Bấm vào người để mở chat. **Đi dạo trong phòng** để đi bằng phím W A S D, lại gần ai bấm **E** là mở chat với người đó, **Esc** để ra. Hai mục riêng của bố cục này nằm trong **Cài đặt**, ngay dưới chỗ chọn bố cục:
    - **Độ đẹp 3D:** Cao, Vừa, Nhẹ. Máy giật hoặc nóng thì chọn Nhẹ.
    - **Ánh sáng trong phòng 3D:** **Theo app** (chủ đề sáng là ban ngày, chủ đề tối là ban đêm); **Theo giờ thật** (nắng, bầu trời, đèn đổi dần theo đồng hồ máy); **Vòng 1 tiếng** (60 phút đi hết một ngày: đầu giờ là sáng sớm, phút 15 trưa, phút 30 hoàng hôn, phút 45 nửa đêm). Chỉ đổi ánh sáng trong phòng, màu của app giữ nguyên.
    - **Người rảnh làm gì:** ai rảnh thỉnh thoảng đi lại trong phòng. **Khoảng trống phía trước** là chỗ ra nhảy và tập thể dục cho đỡ mỏi: sáu điệu nhảy (Macarena, con gà, chuột Mickey, robot, gấu, kiến), cứ hai điệu lại có một lượt thể dục, có người ra thì người khác hay ra cùng. **Hai cabin** để gọi điện và xem laptop. **Góc đọc sách** cạnh cửa sổ. **Góc máy in** để lấy tài liệu. Giao việc là họ về bàn. Muốn thêm bài nhảy mới (cần bản zip, Blender, Node và git): quay hoặc chọn video có đúng một người, thấy cả đầu lẫn chân, máy quay đứng yên, rồi chạy `powershell -ExecutionPolicy Bypass -File bai-nhay\lam-bai-nhay.ps1 -Tep D:\nhay.mp4 -Ten bai_moi -Tu 5 -Den 25` (lấy từ giây 5 đến giây 25). Nhận cả tệp FBX, BVH.
  - Ở ba kiểu này, cả đội nằm ở đáy trang. Bấm vào một người thì mở chat, bấm lần nữa thì đóng. Thiếu chỗ thì mọi người co lại còn ảnh tròn, bấm vào ai thì người đó bung đầy đủ.
  - Ở mọi bố cục, khi AI xin quyền thì thẻ có nút **Cho phép** và **Từ chối** tự hiện ra.
- **Ảnh đại diện** theo chức danh (lập trình, kiểm thử, thiết kế, kế toán… 42 ảnh), màu viền theo AI. Đổi chức danh thì ảnh tự đổi; chức danh lạ thì dùng ảnh “Hành chính Văn phòng”. Muốn đổi ảnh riêng một người: mở Cài đặt người đó → **Đổi ảnh** (chọn trong 42 ảnh) hoặc **Tải ảnh lên**; **Về ảnh theo chức danh** để bỏ.
- **Nhân vật 3D:** mỗi người trong Văn phòng 3D có một nhân vật, mặc định theo ảnh đại diện. Muốn chọn riêng: mở Cài đặt người đó → **Đổi nhân vật**, bấm một trong 42 nhân vật là đổi ngay; **Về nhân vật theo ảnh đại diện** để bỏ.
- **Đang làm gì:** ai đang chạy thì phòng chung và khung chat có một dòng mờ, ví dụ "Đang chạy lệnh… 6 giây ›". Bấm vào để xem các bước.
- **Viền sáng chạy quanh ô:** người đó đang làm. Rảnh thì không có.
- Bấm vào tên để mở chat. Lập kế hoạch và Nhờ phân vai nằm trong khung chat của Trưởng nhóm.

## Khi AI gần hết hoặc hết lượt
- **Gần hết:** app hỏi "Đổi sang…" hay "Giữ nguyên". Bấm "Giữ nguyên" thì vẫn còn nút hai mũi tên nhỏ trên ô của người đó để đổi sau. Nhóm vẫn làm tiếp.
- **Hết hẳn:** người đã chọn AI dự phòng thì app tự đổi và làm tiếp. Chưa chọn hoặc dự phòng cũng hết thì app dừng và hỏi.
- **Đợi rồi tự làm tiếp:** bấm nút này thì tới giờ có lượt lại, app tự cho người đó làm tiếp việc dở, bạn không phải canh. Nhớ để app mở và máy không ngủ. Ô của người đó ghi giờ có lượt lại. Lỡ tắt app thì mở lại, bấm **Làm tiếp**.
- **Có lượt lại:** người đó làm xong việc đang dở rồi tự quay về AI ban đầu.
- Chọn AI dự phòng trong ⚙ ở khung chat của từng người.

## Danh sách dự án
- Tên thư mục dự án (và thư mục chứa nó) không dùng dấu phẩy hay dấu chấm phẩy, vì app làm ra dễ bị lỗi "no Qt platform plugin". Tạo dự án mới thì app tự đặt thư mục không dấu, ví dụ "Bán hàng, kho" thành `ban-hang-kho`. Mở thư mục có sẵn mà có hai dấu đó thì app nhắc bạn đổi tên trước.
- Bấm tên dự án để mở, các trang của nó bung ra ngay bên dưới. Thứ tự dự án giữ nguyên.
- Bấm nút ≡ cạnh tên dự án để **ghim** lên đầu, đóng dự án, hoặc bỏ khỏi danh sách. Nút vạch dài ngắn cạnh chữ DỰ ÁN để sắp xếp.
- Mọi thao tác xóa, bỏ, hủy, đóng dự án, Dừng cả nhóm đều hỏi lại một lần trước khi làm, để khỏi bấm nhầm.
- **Trợ lý** là bong bóng tròn nổi trên mọi trang. Kéo đi đâu cũng được, bấm để mở, thả vào dấu ✕ ở đáy để ẩn. Bấm “Trợ lý” ở cuối thanh bên để hiện lại. Trên điện thoại, bong bóng nằm ở góc dưới bên phải, kéo đi không làm đổi chỗ trên máy tính. Nút “Tới đâu rồi?” cho xem việc của mọi dự án, không tốn lượt AI. Số đỏ là số thẻ mới đang chờ bạn; mở trợ lý ra là coi như đã xem, số chỉ hiện lại khi có thẻ mới.
- **Lỗi của app:** app tự ghi lại khi chính nó bị lỗi. Bấm **Lỗi của app** ở cuối cửa sổ Trợ lý, bấm **Viết báo cáo**, rồi **Chép báo cáo** và dán cho người sửa app. Báo cáo đã bỏ tên dự án, đường dẫn, email, và cũng được lưu thành một tệp trong máy. App không tự gửi đi đâu.
- Thấy một bước **lâu quá** thì nhắn trợ lý, ví dụ “hỏi @Lập trình 1 sao lâu thế, có kẹt không”. Trợ lý nói ngay tình trạng app thấy, rồi hỏi thẳng người đó và tóm tắt câu trả lời cho bạn. AI đang dở tay thì trả lời khi xong lượt đang chạy. Trợ lý chỉ hỏi, không giao việc hay bảo sửa; cần sửa gì thì bảo trợ lý soạn tin cho trưởng nhóm. Mỗi lần hỏi tốn một lượt của người được hỏi và một lượt tóm tắt.
- Muốn **hỏi trợ lý** bất cứ điều gì (việc tới đâu, kỹ năng nào dùng cho việc gì, tra cứu trên mạng) thì chọn AI cho trợ lý trong **Cài đặt**, mục “AI của trợ lý”. Trợ lý chỉ xem và tra cứu: không sửa tệp, không chạy lệnh, không giao việc. Muốn mở một trang web thì nó hỏi bạn trước (riêng Codex tự mở trang, app có ghi cảnh báo). Antigravity có thể tự sửa tệp mà không hỏi; hễ thấy vậy app dừng nó ngay và báo đỏ tên tệp. Trợ lý **tự nhớ** điều lâu dài (sở thích của bạn, việc của công ty) và báo một dòng “Đã nhớ… Bỏ” trong chat; bấm Bỏ nếu nó nhớ sai. Xem, sửa, xóa hay tự thêm điều nhớ trong Cài đặt, mục Trợ lý; ở đó cũng chọn model cho trợ lý. Đổi AI thì trợ lý vẫn nhớ. Nó không ghi mật khẩu. **Phòng Kiểm định:** kế hoạch xong, app hỏi có đưa vào kiểm định không. Bấm **Kiểm định** thì mỗi AI còn lượt rà toàn dự án (chỉ đọc), một AI khác hãng với trưởng nhóm gộp lỗi. Sau đó trưởng nhóm trả lời từng lỗi (đồng ý sửa hoặc bác bỏ), hai bên bàn tối đa 3 vòng. Lỗi chưa thống nhất hiện trong một thẻ ở Văn phòng, bạn chọn **Sửa** hoặc **Bỏ qua**. Bàn xong thì trưởng nhóm giao người sửa. Sửa xong, app hỏi **Kiểm lại?**: AI đã tìm ra mỗi lỗi xem lại lỗi đó; sửa chưa đạt thì bàn lại với trưởng nhóm. Thẻ này cũng ghi lỗi nào trưởng nhóm chưa giao, kèm nút nhắc; bấm **Kết thúc kiểm định** nếu không cần kiểm lại. Mục **Kiểm định** (dưới Bộ nhớ) có các đợt, AI nào đã rà, bảng lỗi lọc theo trạng thái; bấm vào một lỗi để xem hai bên đã trao đổi gì, lỗi "chờ bạn" bấm Sửa / Bỏ qua ngay tại đó. Nhờ trợ lý **nhắn một phòng** làm việc (nút “Nhờ một phòng”): nó soạn tin, hiện thẻ **Gửi / Sửa / Bỏ**; bấm Gửi thì tin tới trưởng nhóm phòng đó như bạn tự nhắn. Phòng đang đóng thì tin chờ, mở phòng đó app nhắc bạn gửi. Nhờ trợ lý “cài kỹ năng” thì nó soạn rồi hiện thẻ: bạn xem nội dung, bỏ bớt vai nếu muốn, bấm “Lưu vào kho” thì kỹ năng mới vào kho chung và nhân viên các vai đó ở mọi dự án đều có. Mỗi câu hỏi tính một lượt. “Chuyện mới” để bắt đầu cuộc chat mới; chat cũ vẫn giữ để trợ lý tra lại.
- **Điều khiển từ điện thoại** (khi ra ngoài mà máy tính vẫn bật): điện thoại không cần cài gì, app đi qua tài khoản Cloudflare miễn phí của bạn. Vào **Cài đặt**, mục “Điều khiển từ điện thoại”, bấm **Chép câu hướng dẫn cho AI** rồi dán cho một AI bất kỳ; AI chỉ từng bước (chỉ làm một lần, cần Node.js trên máy tính lúc cài). Xong thì dán địa chỉ nhận được vào ô, bấm **Lưu địa chỉ**, bật công tắc. Bấm **Mở trên điện thoại**, quét mã QR bằng camera trong 2 phút. Từ đó điện thoại nhớ luôn, mở lại app trên máy tính cũng không phải quét lại. Mục này ghi số điện thoại đã vào và lần cuối vào (giờ, loại máy); thấy lạ thì bấm **Đổi mã**, mọi điện thoại bị chặn ngay. Máy tính phải bật, không ngủ, và để app mở. Cloudflare về kỹ thuật đọc được dữ liệu đi qua.
- Văn phòng, Bảng việc, Kỹ năng, Bộ nhớ là riêng từng dự án. **Kho kỹ năng**, Tài khoản, Cài đặt ở cuối thanh bên là của cả app.
- **Chạy nhiều dự án cùng lúc:** bấm dự án khác ở thanh bên thì dự án cũ vẫn chạy tiếp ở nền. Dưới tên mỗi dự án đang mở có chữ "đang làm" và số thẻ chờ bạn; thanh bên thu nhỏ thì hiện chấm xanh và số đỏ. Muốn dừng hẳn thì bấm nút ≡ cạnh tên dự án, chọn **Đóng dự án**. Các dự án dùng chung hạn mức gói AI, nên chạy càng nhiều thì càng mau hết lượt. Tắt app rồi mở lại thì các dự án đang mở được mở lại, việc dở chờ bạn bấm Làm tiếp.

## Trưởng nhóm làm việc với bạn thế nào
1. Bạn nói ý muốn, nói sơ cũng được. Trưởng nhóm hỏi lại bằng thẻ chọn, bằng lời thường. Câu nào không biết thì bấm **Bỏ qua câu này**, trưởng nhóm tự chọn.
2. Trưởng nhóm trình **kế hoạch**: bạn sẽ có gì, không làm gì, điều nó tự quyết, rủi ro. Bạn bấm **Duyệt kế hoạch**, hoặc ghi góp ý rồi bấm **Chưa duyệt**. Chưa duyệt thì app không cho giao việc. Làm xong cả kế hoạch thì có thẻ **Báo cáo hoàn thành**, xem mục “Báo cáo cuối của Thư ký”.
   - **Phản biện trước khi trình bạn:** một AI khác hãng với trưởng nhóm đọc kế hoạch và code, chỉ ra chỗ sai, chỗ thiếu; trưởng nhóm sửa hoặc nói lý do giữ nguyên, tối đa 2 vòng. Vì vậy thẻ duyệt hiện chậm hơn vài phút và tốn thêm 1 đến 3 lượt.
   - Chỗ hai bên chưa thống nhất nằm ở phần **Phản biện** trên thẻ: bấm **Giữ như kế hoạch** hoặc **Theo người phản biện** cho từng chỗ. Không chọn thì giữ như kế hoạch.
   - Sửa nhanh và bản kế hoạch sửa theo góp ý của bạn thì không phản biện lại. Tắt ở **Cài đặt dự án**, mục “Phản biện kế hoạch trước khi trình bạn”.
   - **Cần dùng:** trưởng nhóm ghi sẵn ai cần trình duyệt, cần phần mềm nào, cái nào máy đã có. Bạn duyệt kế hoạch là app tự bật trình duyệt cho đúng người và đội được chạy đúng lệnh cài ghi trong đó, không hỏi lại. Không muốn mục nào thì gạt tắt trước khi duyệt. Trang web cần đăng nhập thì bạn vẫn tự đăng nhập một lần ở trang Tài khoản.
   - **Sơ đồ chia việc:** dưới phần chữ của kế hoạch là sơ đồ các việc: ai làm, việc nào làm ngay, việc nào phải đợi việc nào. Sơ đồ rộng quá thì kéo ngang.
   - **Thiếu người:** một người ôm nhiều việc lẽ ra làm được cùng lúc thì thẻ báo và có nút **Thêm 1 người**. Bấm thì app thêm một người cùng vai và chia lại việc ngay trên sơ đồ; không bấm thì người đó làm lần lượt. Người mới dùng cùng AI với người đang ôm việc (AI đó gần hết lượt thì app chọn AI khác), đổi được ở ô bên cạnh. Hai người cùng một AI thì dùng chung hạn mức.
3. Duyệt xong, trưởng nhóm tự giao việc, tự trả lời nhân viên. Nó chỉ hỏi lại khi đổi thứ bạn sẽ thấy, có thể mất dữ liệu, tốn tiền, gửi gì ra ngoài, đụng mật khẩu hoặc khó quay lại.
4. Nhân viên sửa tệp đúng phạm vi thì không hỏi bạn. Lệnh kiểm tra bạn đã đặt trong Cài đặt dự án cũng không hỏi. Lệnh khác:
   - chỉ xem thông tin thì app cho qua;
   - lệnh thường (chạy thử, kiểm tra, tải thư viện, đọc hoặc chạy thứ ở ngoài dự án, tệp tạm, xóa tệp trong thư mục riêng của việc) thì Trưởng nhóm đọc rồi duyệt thay bạn. Trước khi xóa, app tự lưu một mốc. Xem lại ở Bảng việc, nút "Chi tiết";
   - lệnh nhạy cảm (xóa hoặc sửa tệp của bạn ở ngoài, cài vào máy, đổi cài đặt Windows, gửi ra mạng, đụng mật khẩu, thu âm…) thì vẫn hỏi bạn, thẻ ghi rõ "Vì sao cần bạn quyết".
5. Nhân viên báo xong thì ô của họ ghi **Chờ rà soát** (trưởng nhóm đang xem) hoặc **Chờ bạn duyệt** (có thẻ cho bạn bấm). Trưởng nhóm xem mãi không kết luận thì app tự đưa thẻ cho bạn, có ghi "CHƯA rà soát xong": nên bấm Trả lại hoặc nhờ rà soát độc lập trước.
6. Việc xong, thẻ **Đưa vào dự án chính** ghi bạn được gì, thử thế nào, rủi ro gì. Bạn bấm thì mới vào dự án.

7. Làm hết việc của một giai đoạn, app giao người vai **Kiểm thử** chạy thử như người dùng thật (việc “Chạy thử giai đoạn N”). Còn lỗi thì trưởng nhóm giao sửa rồi app cho thử lại một lần. Đội chưa có người vai Kiểm thử thì bỏ qua bước này; tắt ở **Cài đặt dự án**, mục “Chạy thử cuối mỗi giai đoạn”. Người Kiểm thử không được giao làm ra sản phẩm và không thấy phần bàn bạc của đội, để không tự chấm bài của mình.
8. Trưởng nhóm chia việc để nhiều người làm cùng lúc nhất. Chỉ việc cần kết quả của người khác mới phải đợi, và nó tự bắt đầu ngay khi đúng việc đó xong.
9. Xong một giai đoạn, trưởng nhóm tự giao giai đoạn kế theo kế hoạch bạn đã duyệt. Các AI trao đổi quá số lượt liền đã đặt trong Cài đặt thì app vẫn dừng hỏi bạn.

## Hỏi trưởng nhóm mà chưa muốn làm
- Cứ hỏi bình thường: trưởng nhóm trả lời, nêu phương án, rồi hỏi bạn có làm không.
- Muốn chắc chắn thì bấm **Chỉ hỏi** cạnh ô nhập tin. Lượt đó app chặn giao việc và sửa tệp. Gửi xong nút tự tắt.

## Dùng DeepSeek
1. Máy cần có Claude Code. DeepSeek chạy nhờ nó, nhưng không dùng tới gói Claude của bạn.
2. Vào **Tài khoản**, phần DeepSeek, dán key rồi bấm **Lưu**. App hỏi số dư để thử key. Đừng gửi key vào chat.
3. Bấm ⚙ ở người muốn đổi, chọn AI là DeepSeek. Dự án khác thì bật DeepSeek trong Cài đặt dự án trước.
- DeepSeek **trả tiền theo token**. Cạnh tên người dùng DeepSeek có số **đã xài / còn lại**. DeepSeek chỉ cho app biết số dư, nên số đã xài do app đếm từ lúc bắt đầu theo dõi, đếm lại mỗi tháng, gồm cả phần bạn dùng cùng tài khoản ở ngoài app. Giới hạn số lượt mỗi giờ đặt trong Cài đặt.
- Nội dung AI đọc được gửi tới máy chủ DeepSeek. Dự án cần giữ kín thì đừng dùng.
- **Xóa key** cũng ở trang Tài khoản.

## Cho AI dùng trình duyệt riêng (tạo ảnh, video trên Google Flow)
AI làm việc trên trang web trong một trình duyệt riêng của app, không đụng Chrome bạn đang dùng. App dùng Microsoft Edge có sẵn trong Windows với hồ sơ riêng, nên Edge bạn hay dùng (nếu có) cũng không bị ảnh hưởng. Claude, Antigravity và Codex đều dùng được. Cần có Node.js trên máy; máy không có Edge thì app dùng Google Chrome, không có cả hai thì dùng trình duyệt nhân Chromium khác đã cài (Cốc Cốc, Brave…).
1. Vào trang **Tài khoản**, mục **Trình duyệt riêng cho AI**, bấm **Mở trình duyệt để đăng nhập**. Bạn tự đăng nhập, rồi **đóng cửa sổ đó lại** thì AI mới dùng được. Đăng nhập một lần, mọi dự án dùng chung, tắt app hay tắt máy vẫn còn. Phải đăng nhập lại khi trang tự hết hạn, khi bạn đăng xuất, khi chép app sang máy khác, hoặc khi app đổi sang trình duyệt khác. Chỉ nên dùng tài khoản dành riêng cho việc này, vì AI thấy được mọi thứ đã đăng nhập ở đó.
2. Bấm **⚙ trong khung chat** của nhân viên cần dùng, bật **Cho dùng trình duyệt riêng của app**, bấm **Lưu**. Lần đầu app tải bộ công cụ của Google, khoảng 11 MB.
3. Nhắn việc cho nhân viên hoặc trưởng nhóm như bình thường, ghi rõ số lượng ảnh, video cần tạo.
- **App hỏi bạn** khi AI mở một trang mới, và mỗi lần AI sắp bấm nút tạo, gửi, mua, xóa hay tải tệp lên. Thẻ ghi rõ nút nào và nội dung đã điền. Bật Tự duyệt thì các lần bấm này vẫn chờ bạn.
- **Xem AI đang làm gì:** Trình duyệt riêng chạy ẩn. Khi AI đang dùng, khung chat của người đó có nút **Xem trình duyệt** để cửa sổ hiện ra trên màn hình máy tính, bấm **Ẩn trình duyệt** để cất đi. Mỗi trang AI mở là một cửa sổ, nên có thể thấy vài cửa sổ. Cứ để cửa sổ mở rồi làm việc ở phần mềm khác đè lên cũng được, AI vẫn làm và không dùng tới chuột, bàn phím của bạn. Bấm thu nhỏ thì lần làm tiếp theo app tự chuyển sang ẩn.
- **Lần đầu làm trên một trang thường lâu hơn**, vì AI phải dò từng nút. Xong lần đầu, AI ghi lại đường đi vào Bộ nhớ của dự án để lần sau làm nhanh hơn.
- **Trang nào cũng dùng được**, không riêng Flow. Trang cần tài khoản thì đăng nhập trước như bước 1, vì trình duyệt riêng không có sẵn đăng nhập từ Chrome của bạn.
- **Tệp tải về** nằm trong thư mục `tai-ve-chrome` của dự án, trùng tên thì tự thêm số. Git được dặn bỏ qua thư mục này.
- Mỗi lúc một dự án dùng được trình duyệt riêng. Gặp trang đòi đăng nhập hay mã xác minh thì AI dừng lại báo bạn.

## Báo cáo cuối của Thư ký
Xong cả kế hoạch thì có thẻ báo cáo:
- **Sản phẩm** nằm trên cùng, chỉ gồm kết quả cuối kế hoạch đã hứa. Ảnh, video, âm thanh xem và nghe ngay tại chỗ. Bấm **Mở** để mở bằng chương trình trên máy, **Thư mục** để mở nơi chứa tệp.
- Bên dưới là phần chữ do **Thư ký** (AI bạn chọn cho Trợ lý) viết: tóm tắt, đã làm gì, ai làm gì, đã kiểm và chưa kiểm phần nào, vướng mắc xử lý ra sao, bạn cần làm gì tiếp. Tốn 1 lượt cho mỗi kế hoạch. Trong lúc chờ hoặc khi AI hết lượt thì thẻ hiện lời Trưởng nhóm, có nút **Nhờ Thư ký viết lại**.
- Xem lại lúc nào cũng được: nút **Báo cáo** ở đầu trang. Kế hoạch cũ chưa có báo cáo thì bấm **Nhờ Thư ký viết chi tiết**.

**Hai thư mục trong dự án:** `san-pham` chỉ chứa kết quả cuối, `dang-lam` chứa mọi thứ tạo ra trong lúc làm (cảnh rời, giọng đọc, bản nháp). Báo cáo lấy link từ `san-pham`. Dự án phần mềm thì mã nguồn vẫn nằm như cũ.

## Xem ảnh, video AI làm ra
AI nhắc tới ảnh, video, âm thanh nào trong dự án thì tệp đó hiện **ngay dưới tin**, bấm là xem hoặc phát, bấm tên để xem lớn. Tên tệp trong tin cũng bấm được: tài liệu thì mở bằng chương trình trên máy, tệp chạy được như `.exe` thì app chỉ mở thư mục chứa nó. Trên điện thoại, bấm ▶ để tải và xem video; tài liệu thì có nút **Tải về**. Tệp trên 300 MB thì xem trên máy tính. Chỉ mở được tệp nằm trong dự án.

Khi AI cần bạn nhìn bằng mắt (ảnh mẫu, ảnh chụp giao diện), ảnh hiện **ngay trên thẻ cần duyệt**, cả trên máy tính và điện thoại. Bấm vào ảnh để xem lớn, bấm lần nữa để phóng to rồi kéo xem. AI chỉ nhắc tới ảnh trong khung chat thì app bung một thẻ "Xem ảnh". App hoặc Trợ lý duyệt thay bạn thì ảnh vẫn được giữ lại chờ bạn xem. Mỗi thẻ tối đa 20 ảnh.

## Gửi ảnh
Trong khung chat của từng người: bấm nút ảnh, dán bằng Ctrl+V, hoặc kéo thả ảnh vào. Mỗi tin tối đa 6 ảnh, gửi mỗi ảnh không cũng được. Bấm ảnh trong tin để xem lớn.

## Mất điện, hết lượt, quay lại
- **Làm tiếp:** app tự ghi tiến độ của từng việc sau mỗi lượt, và khoảng mỗi phút khi đang làm (tệp đã đổi, bước gần nhất, câu cuối). Mở lại app thì bấm **Làm tiếp** ở thẻ hiện ra, nhân viên đọc phần đó rồi làm tiếp. App không tự chạy khi bạn chưa bấm.
- **Quay lại một việc:** bấm **Quay lại** trong khung chat của nhân viên hoặc ở Bảng việc, chọn mốc. Tệp về đúng lúc đó, nhân viên dừng và được báo là bạn bỏ hướng vừa làm. Bạn nhắn hướng mới.
- **Quay lại dự án chính:** Bảng việc, nút **Quay lại mốc cũ**. Mỗi lần đưa một việc vào dự án là một mốc.
- Bản trước khi quay lại cũng được giữ. Mỗi việc giữ 40 mốc gần nhất; việc đóng thì xóa mốc của việc đó. Tệp Git bỏ qua (như `.venv`) không nằm trong mốc.

## Chọn model cho từng người
- Trong khung chat của từng người, bấm nút tên model (ban đầu ghi "Model mặc định") rồi chọn model và mức suy nghĩ. Trong ⚙ cũng chọn được.
- Có hiệu lực từ lượt sau. Đổi model thì app mở phiên mới kèm bản bàn giao; chỉ đổi mức suy nghĩ thì giữ phiên.
- Đổi tài khoản Antigravity lúc nhân viên đang mở: họ còn dùng tài khoản cũ cho tới khi tài khoản đó hết lượt, rồi app tự mở lại bằng tài khoản mới và làm tiếp. Muốn đổi ngay thì bấm nút "Kết nối lại" trong khung chat của người đó.
- Antigravity có hai hạn mức riêng: một cho Gemini (gồm Orchestrator), một cho Claude và GPT. Mỗi người tính theo model đang chọn, nên Gemini hết lượt thì có thể đổi sang Claude trong Antigravity để làm tiếp.
- Việc sửa 2 lần chưa hết lỗi thì app tự cho sửa bằng model mạnh nhất (Claude Opus, Gemini Carbon, GPT-6-Luna), nút model trong khung chat hiện dấu ↑. Việc xong thì về model cũ.
- **Fable** của Claude đòi mua thêm lượt ngoài gói, nên app không tự chuyển sang.
- **Orchestrator** của Antigravity dùng một model lập kế hoạch, model khác làm. Chậm hơn, hợp với việc khó.

## Các nút hay dùng
- **Tự duyệt** (nút ở đầu trang Văn phòng, bấm vào để chọn mức, riêng từng dự án): có ba mức. **Tắt** (đỏ): hỏi bạn. **Bật** (xanh lá): lệnh trong dự án chạy luôn không hỏi, việc trưởng nhóm đã rà soát tự vào dự án chính. App vẫn hỏi khi AI muốn xóa hoặc sửa tệp ở ngoài, gỡ phần mềm, đổi cài đặt Windows, tắt chương trình khác, thanh toán, đụng mật khẩu, gửi dữ liệu lên mạng hay đọc thư mục riêng (Documents, Desktop…). App chỉ đọc được mặt chữ của lệnh, không hiểu hết việc một script làm, nên chỉ bật ở dự án bạn tin. Muốn bỏ một việc đã tự vào thì dùng **Quay lại mốc cũ** ở Bảng việc.
  - **Trợ lý** (xanh dương): như mức Bật, thêm: thẻ nào chờ 1 phút mà bạn không thao tác trong app thì Trợ lý đọc rồi quyết thay, gồm lệnh xin chạy (cả mic, camera), câu hỏi, kế hoạch và đưa việc vào dự án chính. Cần chọn AI cho Trợ lý trong Cài đặt trước. Mỗi lần đọc tốn một lượt AI ngắn, riêng câu hỏi thì không.
  - Mức Trợ lý vẫn luôn chờ bạn: xóa tệp hệ thống, chạy bộ cài lạ tải từ bên ngoài, gỡ phần mềm, gửi dữ liệu ra ngoài, thanh toán, mật khẩu, đổi cài đặt quan trọng của Windows (tường lửa, quyền, dịch vụ). App do chính dự án làm ra thì chạy bộ cài luôn; cài đặt lặt vặt đổi lại được, cài phần mềm từ kho chính thức (winget, npm, pip) và tải ảnh, nhạc, font về dự án thì Trợ lý đọc rồi quyết. Thẻ loại này ghi rõ vì sao chỉ bạn bấm được. Câu hỏi về việc chỉ bạn mới làm được (ví dụ “Mình đã tắt app”) và thẻ Trợ lý không chắc cũng để lại cho bạn. AI của Trợ lý hết lượt thì dùng **AI dự phòng** nếu bạn đã chọn trong Cài đặt; không có thì thẻ nằm chờ tới khi có lượt lại, hoặc bạn bấm luôn. AI của nhân viên hết lượt lúc bạn vắng thì app tự đợi có lượt lại rồi làm tiếp. **Xem lại Trợ lý đã quyết gì:** bấm **Đã duyệt gì?** ở cuối cửa sổ Trợ lý, hoặc dòng “Xem lại Trợ lý đã duyệt gì” trong bảng Tự duyệt.
  - Bạn vắng lâu thì nhóm vẫn dừng khi chạm giới hạn số lượt AI tự trao đổi. Muốn đội làm lâu hơn thì tăng số này trong Cài đặt.
- **Sửa nhanh:** chạy thử thấy lỗi hay muốn chỉnh một chỗ thì cứ nhắn Trưởng nhóm. Trưởng nhóm tự tìm đúng chỗ sai rồi giao thẳng cho người phụ trách, không lập kế hoạch và không chạy thử cả giai đoạn nên đỡ tốn token. Thêm tính năng mới hoặc sửa nhiều chỗ thì vẫn trình kế hoạch. Muốn bắt buộc có kế hoạch thì bấm **Lập kế hoạch** trước.
- **Lập kế hoạch:** bật lại chế độ lập kế hoạch của trưởng nhóm.
- **Nhờ phân vai:** trưởng nhóm đề xuất cách sắp đội, mỗi người kèm AI, model và lý do; bạn bấm áp dụng. Người bạn đã tự sắp (kể cả người lập từ thẻ Lập đội) thì giữ nguyên.
- **⚙ trong khung chat:** đổi tên, vai, AI, model, ngưỡng token riêng, hoặc bỏ người đó khỏi đội.
- **⏹ trong khung chat:** dừng lượt đang chạy. **"Dừng cả nhóm"** ở đầu trang (nút ô vuông khi không ai đang chạy) dừng mọi người.
- **"Kết nối lại":** dùng khi AI mất kết nối hoặc bị treo.
- **Bảng việc:** việc xếp theo giai đoạn. Mỗi việc có nút Chi tiết, Kẹt, Hủy.
- **Bộ nhớ:**
  - bộ nhớ chung và sổ tay riêng;
  - bài học tầng 1 (sửa được);
  - kinh nghiệm chung, chia theo vai, dùng cho mọi dự án: trưởng nhóm tự ghi và app báo một dòng ở phòng chung; bạn sửa, xóa được;
  - bộ bài thử, nút "Đề xuất cải tiến…" (tự nâng cấp tầng 2, chỉ chạy khi bạn bấm).
- **Kho kỹ năng** (cuối thanh bên, chung cho mọi dự án, có sẵn 24 kỹ năng): thêm kỹ năng từ một thư mục, gắn cho vai nào dùng. Gõ tên vai mới vào ô “Thêm vai…” là có vai đó. Lập dự án hay thêm người thì app tự chia theo vai. Vai mới, hoặc kỹ năng chưa gắn vai nào, thì trưởng nhóm chọn một lần (tốn một lượt) rồi app nhớ.
- **Kỹ năng** (trong dự án): chỉ hiện kỹ năng của đội này. Mỗi người chỉ thấy tên kỹ năng của mình, cần mới mở. Thêm, bỏ cho từng người ở đây; ô “Thêm” chỉ hiện kỹ năng của vai đó, muốn vai có thêm kỹ năng khác thì gắn ở **Kho kỹ năng**. Dự án cũ thì bấm **Chia theo vai**. Phía dưới là **kỹ năng riêng từng người**: mỗi người tự đúc kết khi làm, chỉ người đó dùng trong dự án này; bạn xem và bỏ được. Việc lặp lại y hệt thì họ lưu kèm script, lần sau chạy lại cho đỡ tốn lượt; chạy vẫn qua bước duyệt lệnh.
- **Tài khoản:** xem email đang đăng nhập của từng AI (DeepSeek dùng key nên không có), đăng nhập, thêm tài khoản Claude, chọn tài khoản cho dự án, tải AI. Ở mục Claude, dòng có chấm xanh là tài khoản mà lệnh `claude` trên máy đang đăng nhập, các dòng khác ghi rõ là không đăng nhập trên CLI hoặc cùng tài khoản với CLI; app Claude trên máy tính đăng nhập riêng nên có thể là tài khoản khác. Vừa đăng nhập lại ở cửa sổ khác thì bấm **Kiểm tra lại**. Nút **Cập nhật AI** tìm và cài bản mới cho Claude và Antigravity (app không tự cập nhật; Codex do Microsoft Store lo). Cần lúc không có AI nào đang làm; cập nhật lỗi thì vẫn dùng bản cũ.
- **Cài đặt dự án:** mục đích, tài liệu tham khảo, các AI được dùng, lệnh test, lệnh kiểm lỗi, lệnh build (nút "Chạy build"), quyền sửa code của trưởng nhóm.

## Nơi lưu
Thư mục `du-lieu` nằm trong thư mục của app. Cài bằng bộ cài thì đó là `%LOCALAPPDATA%\Programs\HM Ai Office\du-lieu`, trừ khi bạn chọn chỗ khác lúc cài.
- **Cài đặt của app:** `du-lieu\cai-dat.json`. **Key DeepSeek (đã mã hóa):** `du-lieu\deepseek.khoa`. **Chức danh theo ngành đã nhớ:** `du-lieu\nganh-nghe.json`.
- **Dữ liệu của mỗi dự án:** `<dự án>\.van-phong-ai\`. Git được dặn bỏ qua thư mục này. Trong đó gồm:
  - `van-phong.db`: đội, việc, tin;
  - `viec\`: thư mục riêng của từng việc;
  - `luot\`: nhật ký từng lượt chạy;
  - `bo-nho\`;
  - `ky-nang\`: kỹ năng riêng của từng người;
  - `kien-thuc\`;
  - `ban-giao\`.
