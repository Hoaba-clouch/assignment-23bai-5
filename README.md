# Secure Learning Portal API

This project implements a secure learning portal API using FastAPI, designed to manage learning resources with robust authentication and authorization features.

## 1. Hồ sơ sản phẩm (Product Profile)

### Tên sản phẩm
Secure Learning Portal API

### Nỗi đau của khách hàng (Customer Pain Points)
Đơn vị đào tạo cần một hệ thống:
*   **Bảo mật**: Đảm bảo rằng chỉ những người dùng được ủy quyền mới có thể truy cập thông tin và tài nguyên. Cần kiểm soát chặt chẽ quyền truy cập.
*   **Dễ kết nối với Frontend**: Cung cấp một API rõ ràng, dễ sử dụng, có cấu hình CORS phù hợp để tích hợp mượt mà với ứng dụng frontend.
*   **Kiểm soát người dùng**: Khả năng xác định và kiểm soát người dùng nào đang thực hiện thao tác trên hệ thống, quản lý quyền và theo dõi hoạt động.
*   **Quản lý tài nguyên**: Nhu cầu quản lý và phân phối tài nguyên học tập một cách hiệu quả cho người học.

### Nhóm người dùng (Target Users)
*   **Admin**: Quản lý hệ thống, người dùng, và tất cả tài nguyên học tập. Có quyền cao nhất để thêm, sửa, xóa mọi dữ liệu.
*   **User (Người học)**: Truy cập, xem, và quản lý các tài nguyên học tập thuộc quyền sở hữu của mình.

### Danh sách chức năng (Function List)

#### Nhóm 1: Xác thực người dùng
*   **Đăng nhập**: Người dùng cung cấp username và password để nhận về JWT token.
*   **Tạo JWT**: Hệ thống tạo và trả về JWT token có thời gian hết hạn.
*   **Lấy thông tin current user**: Endpoint cho phép người dùng đã xác thực lấy thông tin cá nhân của mình.
*   **Xử lý token hết hạn hoặc token không hợp lệ**: Trả về lỗi 401 Unauthorized khi token hết hạn, sai chữ ký, hoặc không hợp lệ.
*   **Chặn tài khoản không hoạt động**: Không cho phép người dùng với tài khoản bị khóa đăng nhập hoặc thực hiện thao tác.

#### Nhóm 2: Phân quyền
*   **Vai trò**: Hỗ trợ hai vai trò chính: Admin và User.
*   **Quy tắc tối thiểu**:
    *   Admin có quyền quản lý toàn bộ dữ liệu (người dùng, tài nguyên).
    *   User chỉ có thể xem hoặc thao tác trên dữ liệu thuộc quyền sở hữu của mình.
*   **Endpoint Admin-only**:
    *   `POST /users/`: Tạo người dùng mới.
    *   `GET /users/`: Lấy danh sách tất cả người dùng.
    *   `GET /users/{user_id}`: Lấy thông tin người dùng bất kỳ.
    *   `PUT /users/{user_id}`: Cập nhật thông tin người dùng bất kỳ.
    *   `DELETE /users/{user_id}`: Vô hiệu hóa tài khoản người dùng bất kỳ.
    *   Admin có thể tạo tài nguyên cho bất kỳ `owner_id` nào.
*   **Kiểm tra quyền sở hữu dữ liệu**: Được thực hiện khi User cố gắng truy cập hoặc thay đổi tài nguyên không thuộc về mình (`GET /resources/{resource_id}`, `PUT /resources/{resource_id}`, `DELETE /resources/{resource_id}`).

#### Nhóm 3: Tích hợp Frontend và giám sát request
*   **Cấu hình CORS**: Cấu hình chi tiết để cho phép truy cập từ các origin cụ thể, có hỗ trợ credentials.
*   **Middleware sinh Request ID**: Mỗi request sẽ có một ID duy nhất được sinh ra.
*   **Middleware đo thời gian xử lý**: Ghi lại thời gian cần thiết để xử lý mỗi request.
*   **Log request**: Ghi lại method, URL, status code, Request ID và thời gian xử lý vào console.
*   **Không chặn request OPTIONS**: Middleware CORS cho phép các preflight request (OPTIONS) đi qua.
*   **Endpoint kiểm tra tình trạng hệ thống**: `/health` trả về trạng thái hoạt động của API.

#### Phạm vi sản phẩm tự chọn: Quản lý tài nguyên học tập
*   **Tạo tài nguyên**: Thêm tài liệu, bài giảng, video...
*   **Xem tài nguyên**: Lấy thông tin chi tiết của một tài nguyên hoặc danh sách các tài nguyên.
*   **Cập nhật tài nguyên**: Thay đổi thông tin của tài nguyên.
*   **Xóa tài nguyên**: Xóa một tài nguyên.

### Quy tắc nghiệp vụ (Business Rules)
*   Người dùng phải có tài khoản và đăng nhập để truy cập hầu hết các chức năng.
*   Token JWT được yêu cầu cho các endpoint bảo mật.
*   Tài khoản Admin có quyền tối cao và không bị giới hạn bởi quyền sở hữu dữ liệu.
*   Tài khoản User chỉ có thể quản lý các tài nguyên mà họ sở hữu.
*   Mỗi tài nguyên phải có một người sở hữu (`owner_id`).
*   Tài khoản không hoạt động (`is_active=False`) không thể đăng nhập hoặc sử dụng API.
*   Admin không thể tự vô hiệu hóa tài khoản của chính mình.
*   Tài nguyên không tồn tại trả về 404 Not Found.
*   Khi tạo tài nguyên, nếu không phải Admin, `owner_id` mặc định là `current_user.id`.

### Danh sách API (API List)

| Method | Endpoint | Description | Roles |
| :----- | :-------------------------- | :------------------------------------------------ | :-------------------- |
| `POST` | `/auth/token` | Đăng nhập, nhận JWT token | Public |
| `GET` | `/auth/users/me` | Lấy thông tin người dùng hiện tại | Authenticated |
| `GET` | `/health` | Kiểm tra tình trạng API | Public |
| `POST` | `/users/` | Tạo người dùng mới | Admin |
| `GET` | `/users/` | Lấy danh sách tất cả người dùng | Admin |
| `GET` | `/users/{user_id}` | Lấy thông tin người dùng theo ID | Admin |
| `PUT` | `/users/{user_id}` | Cập nhật thông tin người dùng theo ID | Admin |
| `DELETE`| `/users/{user_id}` | Vô hiệu hóa tài khoản người dùng theo ID | Admin |
| `POST` | `/resources/` | Tạo tài nguyên học tập mới | Admin, User |
| `GET` | `/resources/` | Lấy danh sách tài nguyên (Tất cả cho Admin, của riêng cho User) | Authenticated |
| `GET` | `/resources/{resource_id}` | Lấy chi tiết tài nguyên theo ID | Admin, Resource Owner |
| `PUT` | `/resources/{resource_id}` | Cập nhật tài nguyên theo ID | Admin, Resource Owner |
| `DELETE`| `/resources/{resource_id}` | Xóa tài nguyên theo ID | Admin, Resource Owner |

### Phân tích Input/Output
Mỗi endpoint được định nghĩa với các Pydantic schema (Input: `ResourceCreate`, `LoginRequest`, etc. Output: `Token`, `UserPublic`, `ResourcePublic`, etc.) để đảm bảo validate dữ liệu đầu vào/đầu ra rõ ràng và tự động sinh ra tài liệu Swagger.
Các trường hợp lỗi được xử lý bằng `HTTPException` với các mã trạng thái HTTP phù hợp (400, 401, 403, 404, 422).

### Sơ đồ kiến trúc (Conceptual Architecture Diagram)
```
+----------------+       +-------------------+       +-------------------+
|    Frontend    | ----> |  CORS Middleware  | ----> | Custom Middleware |
| (Web/Mobile App)|       |                   |       | (ReqID, Timing, Log)|
+----------------+       +-------------------+       +-------------------+
        ^                                                    |
        |                                                    v
        |                                            +----------------+
        +--------------------------------------------|    FastAPI     |
                                                     |   Application  |
                                                     +----------------+
                                                             |
                                                             v
                                                     +----------------+
                                                     |    Routers     |
                                                     | (Auth, User, Res)|
                                                     +----------------+
                                                             |
                                                             v
                                             +-------------------------+
                                             | Authentication/         |
                                             | Authorization           |
                                             | Dependencies            |
                                             | (get_current_user,      |
                                             |  get_current_admin_user,|
                                             |  check_resource_ownership)|
                                             +-------------------------+
                                                             |
                                                             v
                                                     +----------------+
                                                     |    Services    |
                                                     | (Auth, Resource)|
                                                     +----------------+
                                                             |
                                                             v
                                                     +----------------+
                                                     |   Data Store   |
                                                     | (In-memory DB) |
                                                     +----------------+
```

### Sơ đồ luồng xác thực và phân quyền (Authentication and Authorization Flow)

#### Luồng xử lý JWT
1.  **Client gửi yêu cầu đăng nhập (`POST /auth/token`)**: Gửi username và password.
2.  **Auth Service**:
    *   Xác thực username/password.
    *   Nếu thành công, tạo JWT chứa `sub` (username) và `role`.
    *   Ký token bằng `SECRET_KEY` và `ALGORITHM`.
    *   Đặt thời gian hết hạn (`exp`) cho token.
3.  **Client nhận JWT**: Nhận `access_token` và `token_type` (Bearer).
4.  **Client gửi request bảo mật**: Đính kèm `access_token` vào header `Authorization: Bearer <token>`.

#### Luồng lấy Current User
1.  **Request đến Router**: FastAPI nhận request có header `Authorization`.
2.  **`OAuth2PasswordBearer` (Dependency)**: Trích xuất token từ header. Nếu không có token hoặc định dạng sai, raise `HTTPException` (401).
3.  **`get_current_user` (Dependency)**:
    *   Gọi `auth_service.decode_access_token` để giải mã token.
    *   **Nếu token lỗi (hết hạn, sai chữ ký, thiếu `sub`/`role`)**: Raise `HTTPException` (401).
    *   **Nếu giải mã thành công**: Lấy `username` từ `sub` và `role` từ token.
    *   Tìm user trong database bằng `username`.
    *   **Nếu user không tồn tại**: Raise `HTTPException` (401).
    *   **Nếu user tồn tại nhưng `is_active=False`**: Raise `HTTPException` (403).
    *   Trả về đối tượng `User` cho endpoint.

#### Luồng kiểm tra Role
1.  **Endpoint yêu cầu quyền Admin**: Sử dụng `get_current_admin_user` dependency.
2.  **`get_current_admin_user`**:
    *   Gọi `get_current_user` để lấy `User` hiện tại.
    *   Kiểm tra `current_user.role`.
    *   **Nếu `current_user.role` không phải là `ADMIN`**: Raise `HTTPException` (403).
    *   Trả về đối tượng `User` cho endpoint (đảm bảo là Admin).

#### Luồng kiểm tra quyền sở hữu dữ liệu
1.  **Endpoint yêu cầu quyền sở hữu**: Sử dụng `check_resource_ownership` dependency, truyền `resource_id`.
2.  **`check_resource_ownership`**:
    *   Lấy `User` hiện tại từ `get_current_user`.
    *   Tìm `Resource` bằng `resource_id`.
    *   **Nếu `Resource` không tồn tại**: Raise `HTTPException` (404).
    *   **Nếu `current_user.role` là `ADMIN`**: Bỏ qua kiểm tra quyền sở hữu, trả về `Resource`.
    *   **Nếu `current_user.id` không khớp với `resource.owner_id`**: Raise `HTTPException` (403).
    *   Trả về đối tượng `Resource` cho endpoint (đảm bảo user có quyền).

#### Vị trí Middleware trong quá trình xử lý request
```
Request (Frontend)
   ↓
(1) CORS Middleware: Kiểm tra Origin, Methods, Headers. Nếu preflight (OPTIONS), trả về headers.
   ↓
(2) Custom Middleware (`RequestLogMiddleware`):
     - Gán `X-Request-ID`.
     - Ghi log request đầu vào.
     - Bắt đầu tính thời gian xử lý.
   ↓
(3) Router: Định tuyến request đến endpoint tương ứng.
   ↓
(4) Authentication Dependency (`get_current_user`): Xác thực JWT, lấy User.
   ↓
(5) Authorization Dependency (`get_current_admin_user` / `check_resource_ownership`): Kiểm tra quyền.
   ↓
(6) Service: Thực hiện logic nghiệp vụ, tương tác với Data Store.
   ↓
(7) Data Store (Database): Lưu trữ và truy xuất dữ liệu.
   ↓
(8) Service: Xử lý kết quả từ Data Store.
   ↓
(9) Response: Trả về dữ liệu cho Router.
   ↓
(10) Custom Middleware (`RequestLogMiddleware`):
      - Dừng tính thời gian xử lý.
      - Gán `X-Request-ID` và `X-Process-Time` vào header response.
      - Ghi log response đầu ra.
   ↓
(11) CORS Middleware: Thêm CORS headers vào response.
   ↓
Response (Frontend)
```

## 2. Sản phẩm hoàn chỉnh (Complete Product)

### Cấu trúc thư mục
```
secure-learning-portal/
├── main.py                     # Khởi tạo ứng dụng FastAPI, cấu hình middlewares, routers
├── requirements.txt            # Danh sách các thư viện cần thiết
├── README.md                   # Tài liệu sản phẩm và hướng dẫn chạy
├── .env.example                # File cấu hình biến môi trường mẫu
├── routers/                    # Định nghĩa các API endpoint
│   ├── auth_router.py          # Endpoint liên quan đến xác thực (login, me)
│   ├── user_router.py          # Endpoint quản lý người dùng (Admin only)
│   └── resource_router.py      # Endpoint quản lý tài nguyên học tập
├── dependencies/               # Các hàm Dependency Injection cho xác thực và phân quyền
│   ├── authentication.py       # Dependency để lấy người dùng hiện tại từ JWT
│   └── authorization.py        # Dependency để kiểm tra quyền Admin và quyền sở hữu
├── middleware/                 # Các Middleware tùy chỉnh
│   └── request_middleware.py   # Middleware cho Request ID, đo thời gian xử lý, và logging
├── models/                     # Các Pydantic model cho cấu trúc dữ liệu cơ bản (User, Resource)
│   └── models.py
├── schemas/                    # Các Pydantic schema cho Input/Output của API
│   └── schemas.py
├── services/                   # Logic nghiệp vụ
│   ├── auth_service.py         # Logic liên quan đến JWT và mật khẩu
│   └── resource_service.py     # Logic CRUD cho tài nguyên học tập
└── data/                       # Mô phỏng cơ sở dữ liệu (in-memory)
    └── database.py             # Dữ liệu mẫu và các hàm thao tác với data
```

### Hướng dẫn chạy chương trình
1.  **Clone repository:**
    ```bash
    git clone <URL_TO_THIS_REPO>
    cd secure-learning-portal
    ```

2.  **Tạo và kích hoạt môi trường ảo (khuyên dùng):**
    ```bash
    python -m venv venv
    # Trên Windows:
    .\venv\Scripts\activate
    # Trên macOS/Linux:
    source venv/bin/activate
    ```

3.  **Cài đặt các thư viện cần thiết:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Tạo file `.env` từ `.env.example`:**
    Sao chép `.env.example` thành `.env` và tùy chỉnh `SECRET_KEY` cũng như `CORS_ORIGINS`.
    ```bash
    cp .env.example .env
    ```
    Nội dung `.env` (ví dụ):
    ```
    SECRET_KEY="your-very-secret-key-that-should-be-random-and-long"
    ALGORITHM="HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES=60
    CORS_ORIGINS=["http://localhost:3000", "http://127.0.0.1:3000"]
    ```
    *Lưu ý:* `SECRET_KEY` cần được thay đổi thành một chuỗi ngẫu nhiên, mạnh mẽ trong môi trường thực tế. `CORS_ORIGINS` nên chứa các URL của frontend của bạn.

5.  **Chạy ứng dụng FastAPI:**
    ```bash
    uvicorn main:app --reload --port 8000
    ```
    Ứng dụng sẽ chạy tại `http://127.0.0.1:8000`.

6.  **Truy cập tài liệu Swagger UI:**
    Mở trình duyệt và truy cập `http://127.0.0.1:8000/docs` để xem tài liệu API tương tác.

### Tài khoản mẫu để kiểm thử
Dữ liệu mẫu được khởi tạo trong `data/database.py` khi ứng dụng khởi động.

*   **Tài khoản Admin:**
    *   **Username:** `adminuser`
    *   **Password:** `adminpass`
    *   **Role:** `admin`
    *   **ID:** `adminuser_id` (được sinh ra trong `database.py`)

*   **Tài khoản User:**
    *   **Username:** `testuser`
    *   **Password:** `userpass`
    *   **Role:** `user`
    *   **ID:** `testuser_id` (được sinh ra trong `database.py`)

*   **Tài khoản User không hoạt động:**
    *   **Username:** `inactiveuser`
    *   **Password:** `inactivepass`
    *   **Role:** `user`
    *   **ID:** `inactiveuser_id` (được sinh ra trong `database.py`)
    *   _Lưu ý: Tài khoản này không thể đăng nhập hoặc sử dụng API._

### Kiểm thử bằng Swagger UI
1.  **Đăng nhập Admin:**
    *   Vào `/auth/token` (POST).
    *   Nhập `username: adminuser`, `password: adminpass`.
    *   Nhấn "Execute" để nhận `access_token`.
    *   Nhấn nút "Authorize" (ổ khóa) ở góc trên bên phải, chọn "BearerAuth", dán `access_token` vào và "Authorize".

2.  **Thử các API Admin-only:**
    *   `GET /users/`: Lấy danh sách tất cả người dùng.
    *   `POST /users/`: Tạo người dùng mới.

3.  **Đăng nhập User:**
    *   Đăng xuất khỏi tài khoản Admin bằng cách nhấn "Authorize" -> "Logout".
    *   Lặp lại bước 1 với `username: testuser`, `password: userpass`.
    *   Nhấn "Authorize" và dán token của `testuser`.

4.  **Thử các API User và kiểm tra quyền sở hữu:**
    *   `GET /auth/users/me`: Xem thông tin của `testuser`.
    *   `POST /resources/`: Tạo một tài nguyên mới (sẽ tự động gán `owner_id` là `testuser_id`).
    *   `GET /resources/`: Chỉ hiển thị các tài nguyên của `testuser`.
    *   `GET /resources/{resource_id}`: Thử truy cập một tài nguyên của `testuser_id` (sẽ thành công) và một tài nguyên của `adminuser_id` (sẽ lỗi 403 Forbidden).

### Dữ liệu mẫu
Dữ liệu người dùng và tài nguyên được khởi tạo trong `data/database.py` để dễ dàng kiểm thử. Các ID được sinh ra ngẫu nhiên hoặc có prefix để dễ nhận biết.

### Không để chương trình bị crash
Mã nguồn đã được thiết kế để xử lý các ngoại lệ (exception) và lỗi đầu vào bằng cách sử dụng `HTTPException` của FastAPI, đảm bảo API trả về các mã trạng thái HTTP thích hợp (400, 401, 403, 404, 422, 500) thay vì crash.