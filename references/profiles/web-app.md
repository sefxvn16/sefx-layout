# Profile `web-app`

Dùng cho web (Next.js, Vite, Nuxt, SvelteKit, Astro), ứng dụng di động (Android, iOS, Flutter, React Native/Expo) và desktop (Electron, Tauri). Bên trong thư mục mã nguồn theo bố cục của framework.

## Bố cục mã nguồn theo framework

| Framework | Bố cục | Đánh dấu `(mở)` | Test |
| --- | --- | --- | --- |
| Next.js (App Router) | `src/app/` (route), `src/components/`, `src/lib/`, `public/`; file cấu hình ở gốc thư mục mã nguồn | `src/app/` (mỗi route một thư mục, nhóm `(group)`, thư mục riêng `_folder`), `public/` | Cạnh file (`*.test.ts`) hoặc `__tests__/`; e2e ở `e2e/` |
| Vite SPA (React, Vue, Svelte) | `src/` (`components/`, `pages/` hoặc `routes/`, `lib/`), `public/` | `public/`, thư mục route của router dùng file | Cạnh file hoặc `tests/` |
| Nuxt, SvelteKit, Astro | Theo bố cục chính thức (`pages/`, `src/routes/`, `src/pages/`) | Thư mục route, `public/` hoặc `static/` | Theo framework |
| Android (Kotlin) | `app/src/main/{java,kotlin}/<package>/`, `app/src/main/res/`, module `:feature-*` khi lớn | `src/main/java/`, `src/main/kotlin/` (cây package), `res/` | `src/test/`, `src/androidTest/` |
| iOS (SwiftUI/UIKit) | `<App>.xcodeproj`, `<App>/` (mã), `Assets.xcassets`, `<mã>.lproj/` | `Assets.xcassets`, `<App>/` khi chia theo nhóm Xcode | `<App>Tests/`, `<App>UITests/` |
| Flutter | `lib/`, `lib/l10n/*.arb`, `assets/`, `test/`, thư mục nền tảng `android/ ios/ web/ macos/ windows/ linux/` | `assets/`, thư mục nền tảng | `test/`, `integration_test/` |
| React Native / Expo | `app/` (expo-router) hoặc `src/`, `assets/`, `android/ ios/` khi prebuild | `app/`, `assets/`, `android/`, `ios/` | Cạnh file hoặc `__tests__/` |
| Electron, Tauri | `src/` (giao diện), `electron/` hoặc `src-tauri/` (tiến trình chính) | Thư mục tài sản | Theo framework giao diện |

Cây package, cây route và cấu trúc module bên trong là kiến trúc code, ngoài phạm vi skill: đánh dấu `(mở)` trong sơ đồ, khai thư mục cấp trên. Tên file: theo framework (Next.js route dùng tên đặc biệt `page.tsx`, `layout.tsx`); còn lại `kebab-case`; component React/Vue có thể `PascalCase` nếu dự án chọn, ghi một quy ước duy nhất trong sơ đồ. Kotlin, Swift: `PascalCase` theo tên kiểu.

Sơ đồ mẫu (Next.js):

```
app/
├── package.json
├── next.config.ts
├── public/            # (mở)
├── src/
│   ├── app/           # (mở) route
│   ├── components/
│   ├── lib/
│   └── locale/
└── e2e/
```

## `design/`

```
design/
├── README.md
├── open.md
├── product/           # người dùng, tính năng, luồng nghiệp vụ, quy tắc nghiệp vụ
├── ux/                # danh mục màn hình, luồng, trạng thái lỗi/rỗng
├── brand/             # màu, chữ, giọng văn
└── tech/              # kiến trúc, mô hình dữ liệu, hợp đồng API, xác thực
```

Danh sách màn hình và danh sách tính năng theo luật "Danh mục thực thể"; được kèm trạng thái từng mục. Hợp đồng API mà mã nguồn đọc lúc build (OpenAPI, GraphQL schema) nằm trong mã nguồn; `design/tech/` liên kết tới, không chép.

## `docs/` (mức `pro`)

Hướng dẫn cho người dùng cuối, tài liệu API công khai, ghi chú phát hành chi tiết. Không chứa thiết kế nội bộ; `CHANGELOG.md` ở gốc.

## Tài sản và ngôn ngữ

- Ảnh, icon, font bên thứ ba: `CREDITS.md` trong thư mục tài sản. Font có license riêng: ghi license.
- Ngôn ngữ: JSON (`locale/<mã>.json` hoặc `locales/<mã>/<namespace>.json` của i18next), ARB (Flutter), `strings.xml` (Android), `.strings` (iOS). `.xcstrings` kiểm tay.
- Mức `pro`: ảnh và video lớn nên qua LFS; script không bắt buộc LFS cho web-app vì phần lớn tài sản web nhỏ, chỉ áp ngưỡng 50/100 MB.

## Bí mật

`.env` trong thư mục mã nguồn, gitignore; `.env.example` liệt kê biến. Biến công khai của framework (`NEXT_PUBLIC_*`, `VITE_*`) không chứa bí mật vì được đóng gói vào bản build phía trình duyệt.

## Gitignore thêm

```
node_modules/
.next/
.nuxt/
.svelte-kit/
out/
dist/
coverage/
.expo/
.gradle/
local.properties
Pods/
DerivedData/
.dart_tool/
.env
.env.*
!.env.example
```
