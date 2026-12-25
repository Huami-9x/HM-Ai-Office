<img src="giao_dien/logo.png" alt="Logo HM Ai Office" width="96">

# HM Ai Office

**[Tiếng Việt](#tiếng-việt)** · **[English](#english)**

Windows · Python 3.11+ · [MIT](LICENSE)

> Tài liệu có tiếng Việt và tiếng Anh. Cần ngôn ngữ khác thì cứ fork kho này về rồi tự dịch.
> This README is in Vietnamese and English. Need another language? Fork the repo and translate it yourself.

---

## Tiếng Việt

App Windows giúp bạn điều phối một đội AI như một công ty nhỏ. Bạn là giám đốc, mỗi dự án là một phòng có trưởng nhóm và nhân viên. Bạn nói việc cần làm với trưởng nhóm, trưởng nhóm lập kế hoạch và giao việc, còn bạn duyệt trước khi thay đổi được đưa vào dự án chính.

App chạy trên máy của bạn và dùng các công cụ AI bạn đã cài và đăng nhập sẵn: **Claude Code**, **Antigravity**, **Codex**. Có thể gắn thêm **DeepSeek** bằng key của bạn.

> Đây là dự án cá nhân, đang phát triển. Hãy sao lưu dự án quan trọng trước khi dùng.

[![Xem video giới thiệu HM Ai Office](video/bia-2.jpg)](https://cdn.jsdelivr.net/gh/Huami-9x/HM-Ai-Office@master/video/gioi-thieu-2.mp4)

Bấm vào ảnh để xem video khoảng một phút, có nhạc, quay trên bố cục **Sơ đồ việc**. Video dùng dự án mẫu và AI mô phỏng, đã tua nhanh.

### App làm được gì
**Đội và kế hoạch**
- **Lập đội theo ngành:** phần mềm, SEO, marketing, kế toán… App gợi ý người, AI và model hợp từng vai, kèm lý do. Đổi được tên, vai, AI, model của từng người. Nút **Nhờ phân vai** để trưởng nhóm sắp lại đội.
- **Duyệt kế hoạch trước khi làm:** trưởng nhóm hỏi lại bằng thẻ chọn (lựa chọn nên dùng đứng đầu), một AI khác hãng phản biện kế hoạch, rồi bạn đồng ý thì mới giao việc. Chỗ hai bên chưa thống nhất thì bạn chọn. Thẻ duyệt có **sơ đồ chia việc** (ai làm gì, việc nào làm cùng lúc, việc nào phải đợi); thiếu người thì bấm **Thêm 1 người**, app chia lại việc. Kế hoạch ghi sẵn ai cần trình duyệt, cần cài gì, bạn duyệt một lần là xong. Xong kế hoạch có **báo cáo hoàn thành**: đã làm gì, kiểm gì, bạn cần làm gì tiếp.
- **Sửa nhanh:** thấy lỗi thì nhắn trưởng nhóm, nó tìm đúng chỗ rồi giao thẳng người phụ trách, không lập lại cả kế hoạch, đỡ tốn lượt.
- **Làm song song:** trưởng nhóm chia việc cho nhiều người làm cùng lúc; việc nào cần kết quả của người khác mới phải đợi. Mỗi việc có thư mục và nhánh Git riêng, nhân viên chỉ sửa tệp trong phạm vi được giao.
- **Chạy nhiều dự án cùng lúc:** mỗi dự án có đội riêng, đổi qua lại thì dự án kia vẫn làm ở nền.

**Kiểm tra và an toàn**
- **Nhiều lớp kiểm tra:** app chạy lệnh test, trưởng nhóm rà soát, người vai Kiểm thử chạy thử cuối mỗi giai đoạn. **Phòng Kiểm định** cho nhiều AI cùng rà toàn dự án, bàn với trưởng nhóm, rồi giao sửa và kiểm lại.
- **Chỉ gộp khi bạn đồng ý:** thẻ "Đưa vào dự án chính" ghi bạn được gì, thử thế nào, rủi ro gì. Gộp xong mà test hỏng thì app tự hoàn tác.
- **Tự duyệt ba mức:** Tắt (hỏi bạn), Bật (lệnh trong dự án chạy luôn), Trợ lý (bạn vắng 1 phút thì Trợ lý đọc rồi quyết thay). Việc nhạy cảm như xóa tệp hệ thống, chạy bộ cài lạ, gửi dữ liệu ra ngoài, mật khẩu, thanh toán thì luôn chờ bạn. Có sổ xem lại Trợ lý đã duyệt gì, vì sao.
- **Hỏi lại trước khi xóa:** mọi thao tác xóa, hủy, đóng dự án, dừng cả nhóm đều hỏi một lần nữa.
- **Quay lại mốc cũ:** mỗi việc giữ 40 mốc, dự án chính có mốc sau mỗi lần gộp. Mất điện giữa chừng thì bấm **Làm tiếp**.

**Theo dõi**
- **Xem kết quả ngay trong app:** ảnh, video, âm thanh AI làm ra hiện ngay trong chat và báo cáo, cả trên điện thoại. Xong kế hoạch thì có báo cáo của Thư ký, sản phẩm đứng đầu, bấm là mở.
- **Sáu bố cục:** Văn phòng, Văn phòng cổ điển, Trò chuyện, Dòng thời gian, **Văn phòng 3D** (mỗi người trong đội là một nhân vật, chọn được trong 42 nhân vật, ánh sáng đổi được theo giờ trong ngày), **Sơ đồ việc** (các việc nối nhau như sơ đồ luồng, thấy việc nào đang chạy, việc nào đợi, kèm ô báo cáo cuối mỗi kế hoạch). Thẻ cần bạn quyết tự bung ra to, rõ ở mọi bố cục, kể cả ảnh AI cần bạn xem.
- **Nhiều chủ đề màu:** sáng, tối, ba chủ đề họa tiết Việt Nam (Đông Hồ, Đông Sơn, Phố Hội) và ba chủ đề họa tiết Trung Quốc (Thủy mặc, Cung đình, Thanh Hoa), mỗi cái có bản đêm.
- **Hạn mức:** thấy lượt còn lại của từng AI (5 giờ, tuần), DeepSeek thì thấy tiền đã xài và còn lại. Gần hết thì hỏi đổi, hết hẳn thì chuyển sang AI dự phòng bạn đã chọn, hoặc bấm đợi để có lượt lại app tự làm tiếp.
- **Trợ lý nổi:** xem mọi dự án tới đâu (không tốn lượt), tra cứu, hỏi thẳng một nhân viên vì sao lâu rồi tóm tắt cho bạn, soạn tin gửi trưởng nhóm, soạn kỹ năng mới, viết báo cáo khi chính app bị lỗi. Trợ lý chỉ hỏi và xem, không giao việc.
- **Thông báo Windows**, ảnh đại diện theo chức danh (42 ảnh), gửi ảnh vào chat.

**Nhớ và học**
- Bộ nhớ dự án, bài học từ lỗi, kinh nghiệm chung theo vai cho mọi dự án.
- **Kho kỹ năng** có sẵn 24 kỹ năng, chia theo vai. Nhân viên tự đúc kết kỹ năng riêng, kèm script để chạy lại việc lặp cho đỡ tốn lượt.
- **Sao lưu** mỗi ngày vào thư mục bạn chọn (nên là OneDrive, Google Drive), khôi phục được sang máy mới.

**Điều khiển từ điện thoại** khi ra ngoài mà máy vẫn bật, qua tài khoản Cloudflare miễn phí của bạn, không cần cài gì trên điện thoại.

### Cần có
- Windows 10 hoặc 11, bản 64-bit.
- Các phần dưới đây **không phải cài sẵn hết**: dùng tới tính năng nào mà thiếu thì app hỏi rồi mở trang tải chính thức, cài xong làm tiếp ngay.
  - [Git](https://git-scm.com/downloads/win): mở hoặc tạo dự án nào cũng cần.
  - Ít nhất một công cụ AI đã cài và đăng nhập. DeepSeek chạy nhờ Claude Code nên cần có Claude Code trên máy. Đội mặc định dùng Claude Code làm trưởng nhóm và Antigravity làm nhân viên, đổi được trong app.
  - [Node.js](https://nodejs.org/en/download): chỉ cần khi cho AI dùng trình duyệt riêng, hoặc lúc cài điều khiển từ điện thoại.

### Cài đặt
**Bằng bộ cài (dễ nhất, không cần Python, không cần quyền quản trị)**
1. Tải `HM-Ai-Office-Setup-<phiên bản>.exe` ở trang [Releases](https://github.com/Huami-9x/HM-Ai-Office/releases/latest), bấm đúp rồi làm theo từng bước.
2. Bộ cài chưa có chữ ký số nên Windows có thể cảnh báo. Đã tải đúng từ trang Releases thì bấm **More info** → **Run anyway**. Muốn chắc hơn thì so mã `sha256` như ở phần bản zip bên dưới.
3. Mở app bằng biểu tượng **HM Ai Office** trong menu Start hoặc trên Desktop. Muốn ghim xuống thanh tác vụ: khi app đang mở, bấm chuột phải biểu tượng của app ở đó rồi chọn ghim.

- **Lên bản mới:** đóng app, chạy bộ cài mới. Cài đặt, tài khoản và kỹ năng bạn thêm được giữ nguyên.
- **Gỡ:** Settings → Apps → Installed apps → **HM Ai Office** → Uninstall. Bộ gỡ hỏi có xóa luôn dữ liệu của app không, còn thư mục dự án của bạn thì không bị đụng tới.
- **Đang dùng bản zip:** bộ cài tạo một bản riêng, chưa có dữ liệu cũ. Đăng nhập lại các AI rồi mở lại thư mục dự án là thấy lại đội và phiếu việc. Bản zip cũ vẫn chạy được, lối tắt của nó đổi tên thành "HM Ai Office (bản zip cũ)". Đừng mở cùng một dự án ở cả hai bản.

**Bằng bản zip (cần [Python](https://www.python.org/downloads/) 3.11 trở lên, khi cài đánh dấu ô "Add python.exe to PATH")**
1. Tải tệp `HM-Ai-Office-<phiên bản>.zip` ở trang [Releases](https://github.com/Huami-9x/HM-Ai-Office/releases/latest) rồi giải nén vào một thư mục cố định, hoặc dùng lệnh:
   ```powershell
   git clone https://github.com/Huami-9x/HM-Ai-Office.git
   ```
   Muốn chắc tệp zip không bị ai sửa: mở PowerShell ở thư mục chứa tệp, chạy lệnh dưới (đổi số phiên bản), rồi so mã in ra với dòng `sha256` cạnh tệp trên trang Releases. Khác nhau thì đừng cài.
   ```powershell
   Get-FileHash .\HM-Ai-Office-2.9.1.zip
   ```
2. Bấm đúp `cai-dat.bat`, chờ tới khi báo "Xong". Windows có thể hỏi trước khi chạy tệp tải từ mạng.
3. Mở app bằng biểu tượng **HM Ai Office** trên Desktop.

Cửa sổ app không mở được thì bấm đúp `chay-trinh-duyet.bat` để mở bằng trình duyệt Edge.

### Bắt đầu nhanh
1. Bấm **Dự án mới**, ghi mục đích, xem đội app gợi ý rồi bấm **Lập đội**. Đã có thư mục sẵn thì bấm **Mở thư mục**.
2. Nhắn cho **Trưởng nhóm** việc bạn muốn, rồi trả lời các thẻ hỏi.
3. Xem kế hoạch, bấm **Duyệt kế hoạch**.
4. Khi có thẻ **Đưa vào dự án chính**, xem thay đổi rồi bấm đồng ý hoặc **Trả lại**.

Cách dùng từng phần: [HUONG-DAN.md](HUONG-DAN.md).

### Ngôn ngữ
Giao diện app và hướng dẫn chi tiết chỉ có tiếng Việt. Ai cần ngôn ngữ khác thì fork kho này về rồi tự dịch: chữ người dùng thấy nằm trong `giao_dien/js/` và `HUONG-DAN.md`.

### Điều khiển từ điện thoại
Khi ra ngoài mà máy tính vẫn bật, bạn có thể mở app trên điện thoại, không cần cài gì trên điện thoại. App đi qua tài khoản Cloudflare miễn phí của riêng bạn:

1. Trong app, mở **Cài đặt**, mục "Điều khiển từ điện thoại".
2. Bấm **Chép câu hướng dẫn cho AI**, dán cho một AI bất kỳ. AI chỉ bạn từng bước. Lúc cài cần có [Node.js](https://nodejs.org) trên máy tính; công cụ của Cloudflare chỉ hỗ trợ chính thức Windows 11.
3. Dán địa chỉ nhận được vào app, bấm **Lưu địa chỉ**, bật công tắc.
4. Bấm **Mở trên điện thoại** rồi quét mã QR.

Hãy lấy câu hướng dẫn **trong app của bạn**, đừng dùng câu của người khác: mỗi app có một khóa riêng.

Điện thoại chưa quét mã QR thì bị chặn. Thấy thiết bị lạ thì bấm **Đổi mã**. Cloudflare về kỹ thuật đọc được dữ liệu đi qua, vì app chưa mã hóa hai đầu.

### Dữ liệu và riêng tư
- Cài đặt của app nằm trong thư mục `du-lieu` của app, dữ liệu từng dự án nằm trong `.van-phong-ai` của dự án đó. Cả hai không được đưa lên git.
- App không đọc mã đăng nhập của các công cụ AI. Key DeepSeek (nếu có) được Windows mã hóa.
- Nội dung bạn gửi cho AI vẫn đi tới hãng của AI đó, như khi bạn dùng trực tiếp.
- Bản sao lưu không có key và đăng nhập, cũng không có code của dự án.

### Giới hạn và rủi ro
- **Chưa ký số:** các tệp `.bat` và bộ cài chưa có chữ ký số, nên Windows (SmartScreen) có thể cảnh báo. Hãy tải từ trang Releases và kiểm mã sha256 như ở mục Cài đặt.
- **Dựa vào công cụ của từng hãng:** app điều khiển Claude Code, Antigravity, Codex qua dòng lệnh chính thức của họ. Hãng đổi cách công cụ chạy thì một phần app có thể hỏng cho tới khi được sửa.
- **Dùng hạn mức của bạn:** mọi lượt AI trong app trừ vào gói của chính bạn, như khi bạn dùng trực tiếp. Đội nhiều người, làm song song thì hết lượt nhanh hơn. DeepSeek tính tiền theo token.
- **Mới thử chủ yếu trên máy tác giả:** chưa thử nhiều trên máy khác, trên điện thoại thật hay với mọi phiên bản của các công cụ AI. Gặp lỗi thì báo ở mục Issues.
- **AI vẫn có thể sai:** app có test, rà soát và chờ bạn duyệt trước khi gộp, nhưng không thay được việc bạn tự xem lại thay đổi quan trọng.

### Dành cho người sửa code
| Thư mục | Nội dung |
|---|---|
| `vanphong/` | Phần lõi bằng Python: dự án, việc, kết nối AI, xét duyệt lệnh |
| `giao_dien/` | Giao diện Preact + htm, không cần build |
| `ky-nang/` | 24 kỹ năng có sẵn cho các vai |
| `trung-gian/` | Cloudflare Worker cho phần điện thoại |
| `tests/` | Bộ kiểm tra |

Chạy bộ kiểm tra (dùng AI giả lập, không tốn lượt, mất khoảng 10 phút):
```powershell
.venv\Scripts\python -m unittest discover -s tests
```

### Giấy phép
Code của dự án theo giấy phép [MIT](LICENSE). Các phần dưới đây giữ giấy phép riêng của chúng:
- Một số kỹ năng trong `ky-nang` lấy từ các dự án khác, giấy phép nằm ở [`ky-nang/giay-phep`](ky-nang/giay-phep).
- Thư viện giao diện và phông chữ trong `giao_dien/thu-vien`, nguồn ghi ở [`NGUON.txt`](giao_dien/thu-vien/NGUON.txt).
- Cảnh Văn phòng 3D dựng từ [agent-office-3d](https://github.com/vitormenoli/agent-office-3d) của Vitor Menoli (MIT), giấy phép kèm trong [`giao_dien/van-phong-3d`](giao_dien/van-phong-3d).
- Sáu điệu nhảy trong Văn phòng 3D dựng từ dữ liệu chuyển động của [CMU Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu), được phép sửa và chia sẻ lại. Dữ liệu này được làm với tài trợ của NSF EIA-0196217.

<p align="right"><a href="#hm-ai-office">Về đầu trang</a></p>

---

## English

HM Ai Office is a Windows app for running a team of AI agents like a small company. You are the director, and each project is a department with a team lead and staff. You tell the lead what you need, the lead plans and assigns the work, and you approve changes before they reach the main project.

The app runs on your own computer and uses the AI tools you have already installed and signed in to: **Claude Code**, **Antigravity** and **Codex**. You can also add **DeepSeek** with your own API key.

> This is a personal project under active development. Back up important projects before using it.
>
> **The app and its full guide are in Vietnamese only.** The button names below are shown in Vietnamese with an English translation.

[![Watch the HM Ai Office intro video](video/bia-2.jpg)](https://cdn.jsdelivr.net/gh/Huami-9x/HM-Ai-Office@master/video/gioi-thieu-2.mp4)

Click the image to watch the one-minute video (with music), recorded on the **Task map** layout. It shows a sample project with simulated AI, sped up.

### What it does
**Team and planning**
- **Industry-based teams:** software, SEO, marketing, accounting and more. The app suggests people, an AI and a model for each role, with a reason. You can change anyone's name, role, AI and model. **Nhờ phân vai** (Suggest roles) lets the lead rearrange the team.
- **Approve the plan first:** the lead asks follow-up questions as choice cards (the recommended option first), has an AI from another vendor challenge the plan, and assigns work only after you approve. Where the two disagree, you choose. The approval card draws a **task map** (who does what, what runs in parallel, what has to wait); if the team is short-handed, click **Thêm 1 người** (Add 1 person) and the app splits the work again. The plan also lists who needs the browser and what has to be installed, so you approve it all at once. A **completion report** at the end says what was done, what was checked and what you should do next.
- **Quick fixes:** report a bug to the lead and it finds the exact spot and hands it to the right person, without a whole new plan, which saves usage.
- **Parallel work:** the lead splits work so as many people as possible work at once; only tasks that need someone else's result wait. Each task has its own folder and Git branch, and staff may only edit files in their assigned scope.
- **Several projects at once:** each project has its own team and keeps working in the background while you switch.

**Checks and safety**
- **Layered checks:** the app runs your tests, the lead reviews, and a tester role tries the result at the end of each stage. The **Audit room** lets several AIs review the whole project, discuss findings with the lead, then fix and re-check.
- **Nothing merges without you:** the merge card says what you get, how to try it and the risks. If tests fail after a merge, the app rolls it back.
- **Three auto-approve levels:** Off (asks you), On (commands inside the project run directly), Assistant (after 1 minute without you, the assistant reads and decides). Sensitive actions such as deleting system files, running unknown installers, sending data out, passwords and payments always wait for you. A log shows what the assistant approved and why.
- **Confirm before deleting:** every delete, cancel, close-project and stop-all action asks once more.
- **Roll back:** each task keeps 40 checkpoints, and the main project gets one after each merge. After a power cut, click **Làm tiếp** (Continue).

**Monitoring**
- **See results inside the app:** images, video and audio made by the AIs appear right in the chat and in reports, on your phone too. When a plan is done, a secretary report lists the final products first, one click to open.
- **Six layouts:** Office, Classic office, Chat, Timeline, **3D office** (every team member is a character you pick from 42, and the lighting can follow the time of day) and **Task map** (tasks linked like a flow chart, showing what is running and what is waiting, with a report box at the end of each plan). Cards that need your decision pop up large in every layout, including images the AI wants you to look at.
- **Color themes:** light, dark, three Vietnamese-style themes (Dong Ho woodcut, Dong Son bronze drum, Hoi An old town) and three Chinese-style themes (Ink wash, Imperial, Blue-and-white porcelain), each with a night version.
- **Usage limits:** see each AI's remaining usage (5-hour and weekly), and for DeepSeek the money spent and left. Near the limit the app offers to switch; at the limit it moves to the backup AI you chose, or waits and continues by itself once usage resets.
- **Floating assistant:** shows how every project is doing (no usage cost), looks things up, asks a staff member directly why a step is slow and sums up the answer, drafts messages to the lead, drafts new skills and writes a report when the app itself has errors. The assistant only asks and reads; it never assigns work.
- **Windows notifications**, avatars by job title (42 images), images in chat.

**Memory and learning**
- Project memory, lessons from bugs, and shared experience by role across all projects.
- A **skill library** with 24 built-in skills, sorted by role. Staff write their own skills, with scripts to repeat routine work at lower cost.
- **Daily backup** to a folder you choose (OneDrive or Google Drive recommended), restorable on a new computer.

**Phone control** while you are away and the computer stays on, through your own free Cloudflare account, with nothing to install on the phone.

### Requirements
- Windows 10 or 11, 64-bit.
- You **do not need to install everything below up front**. When a feature needs something that is missing, the app asks and opens the official download page, then continues once it is installed.
  - [Git](https://git-scm.com/downloads/win): needed to open or create any project.
  - At least one AI tool, installed and signed in. DeepSeek runs through Claude Code, so it needs Claude Code installed. The default team uses Claude Code as the lead and Antigravity as staff. You can change this in the app.
  - [Node.js](https://nodejs.org/en/download): only for the AI browser, or while setting up phone control.

### Installation
**With the installer (easiest, no Python or administrator rights needed)**
1. Download `HM-Ai-Office-Setup-<version>.exe` from the [Releases](https://github.com/Huami-9x/HM-Ai-Office/releases/latest) page, double-click it and follow the steps. The installer is in Vietnamese: **Tiếp tục** is Next, **Cài đặt** is Install, **Xong** is Finish.
2. The installer is not code-signed yet, so Windows may warn you. If you downloaded it from the Releases page, click **More info** → **Run anyway**. To be sure, compare the `sha256` as described for the zip below.
3. Open the app with the **HM Ai Office** icon in the Start menu or on your desktop. To pin it to the taskbar, right-click the app's taskbar icon while it is open and choose pin.

- **Updating:** close the app and run the new installer. Your settings, accounts and added skills are kept.
- **Uninstalling:** Settings → Apps → Installed apps → **HM Ai Office** → Uninstall. It asks whether to delete the app's data too. Your project folders are never touched.
- **Already using the zip:** the installer creates a separate copy without your old data. Sign in to your AI tools again and reopen your project folders to get the teams and tasks back. The zip copy still works, and its shortcut is renamed "HM Ai Office (bản zip cũ)". Do not open the same project in both copies.

**With the zip (needs [Python](https://www.python.org/downloads/) 3.11 or later, tick "Add python.exe to PATH" during setup)**
1. Download `HM-Ai-Office-<version>.zip` from the [Releases](https://github.com/Huami-9x/HM-Ai-Office/releases/latest) page and extract it to a permanent folder, or run:
   ```powershell
   git clone https://github.com/Huami-9x/HM-Ai-Office.git
   ```
   To make sure the zip has not been tampered with, open PowerShell in its folder, run the command below (change the version), and compare the output with the `sha256` shown next to the file on the Releases page. If they differ, do not install it.
   ```powershell
   Get-FileHash .\HM-Ai-Office-2.9.1.zip
   ```
2. Double-click `cai-dat.bat` and wait until it says "Xong" (done). Windows may ask for confirmation before running a downloaded file.
3. Open the app with the **HM Ai Office** icon on your desktop.

If the app window does not open, double-click `chay-trinh-duyet.bat` to use the Edge browser instead.

### Quick start
1. Click **Dự án mới** (New project), describe its purpose, review the suggested team and click **Lập đội** (Create team). For an existing folder, click **Mở thư mục** (Open folder).
2. Send your request to **Trưởng nhóm** (Team lead) and answer the question cards.
3. Read the plan and click **Duyệt kế hoạch** (Approve plan).
4. When the **Đưa vào dự án chính** (Merge into main project) card appears, review the changes, then accept them or click **Trả lại** (Send back).

Full guide, in Vietnamese: [HUONG-DAN.md](HUONG-DAN.md).

### Language
The app interface and the full guide are in Vietnamese only. If you need another language, fork this repo and translate it yourself: the text users see lives in `giao_dien/js/` and `HUONG-DAN.md`.

### Phone control
While your computer is on, you can open the app from your phone without installing anything on the phone. Traffic goes through your own free Cloudflare account:

1. In the app, open **Cài đặt** (Settings) and find "Điều khiển từ điện thoại" (Phone control).
2. Click **Chép câu hướng dẫn cho AI** (Copy instructions for AI) and paste the text into any AI assistant, which will guide you step by step. Setup needs [Node.js](https://nodejs.org) on the computer. Cloudflare's tool officially supports Windows 11 only.
3. Paste the address you receive into the app, click **Lưu địa chỉ** (Save address) and turn on the switch.
4. Click **Mở trên điện thoại** (Open on phone) and scan the QR code.

Always copy the instructions **from your own app**, never from someone else: each app has its own secret key.

Phones that have not scanned the QR code are blocked. If you see an unknown device, click **Đổi mã** (Change code). Cloudflare can technically read the traffic, because the app does not use end-to-end encryption yet.

### Data and privacy
- App settings are stored in the app's `du-lieu` folder, and project data in each project's `.van-phong-ai` folder. Neither is committed to Git.
- The app does not read the sign-in credentials of your AI tools. A DeepSeek key, if you add one, is encrypted by Windows.
- Anything you send to an AI still goes to that AI's provider, just as when you use it directly.
- Backups contain no keys or sign-ins, and no project source code.

### Limitations and risks
- **Not code-signed:** the `.bat` files and the package are not digitally signed, so Windows (SmartScreen) may warn you. Download from the Releases page and check the sha256 as shown under Installation.
- **Depends on each provider's tools:** the app drives Claude Code, Antigravity and Codex through their official command-line tools. If a provider changes how its tool works, parts of the app may break until they are fixed.
- **Uses your own limits:** every AI turn in the app counts against your own plan, just as when you use it directly. Bigger teams working in parallel use up limits faster. DeepSeek charges per token.
- **Tested mainly on the author's machine:** not yet widely tested on other computers, on real phones, or with every version of the AI tools. Please report problems under Issues.
- **AI can still be wrong:** the app runs tests, reviews, and waits for your approval before merging, but that does not replace reviewing important changes yourself.

### For developers
| Folder | Contents |
|---|---|
| `vanphong/` | Python core: projects, tasks, AI connections, command review |
| `giao_dien/` | Preact + htm interface, no build step |
| `ky-nang/` | 24 built-in skills for team roles |
| `trung-gian/` | Cloudflare Worker for phone control |
| `tests/` | Test suite |

Run the tests. They use simulated AIs, cost no usage and take about 10 minutes:
```powershell
.venv\Scripts\python -m unittest discover -s tests
```

Identifiers and comments in the code are in Vietnamese.

### License
The project's code is released under the [MIT](LICENSE) license. These parts keep their own licenses:
- Some skills in `ky-nang` come from other projects. Their licenses are in [`ky-nang/giay-phep`](ky-nang/giay-phep).
- The interface libraries and fonts in `giao_dien/thu-vien`. Sources are listed in [`NGUON.txt`](giao_dien/thu-vien/NGUON.txt).
- The 3D office scene is built from [agent-office-3d](https://github.com/vitormenoli/agent-office-3d) by Vitor Menoli (MIT). Its licenses are in [`giao_dien/van-phong-3d`](giao_dien/van-phong-3d).
- The six dances in the 3D office: the data used in this project was obtained from [mocap.cs.cmu.edu](http://mocap.cs.cmu.edu). The database was created with funding from NSF EIA-0196217.

<p align="right"><a href="#hm-ai-office">Back to top</a></p>
