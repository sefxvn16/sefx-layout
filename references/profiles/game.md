# Profile `game`

Dùng cho Godot, Unity, Unreal và web game. Bên trong thư mục mã nguồn theo bố cục của engine; skill chỉ quy định ranh giới, sơ đồ, tên, tài sản.

## Bố cục mã nguồn theo engine

Thư mục mã nguồn (ví dụ `app/`) là thư mục gốc của project engine: chứa `project.godot`, hoặc `Assets/` + `Packages/` + `ProjectSettings/` của Unity, hoặc file `.uproject`.

| Engine | Bố cục | Đánh dấu `(mở)` | Vendor | Tên file |
| --- | --- | --- | --- | --- |
| Godot 4 | Chia theo tính năng hoặc theo loại, chọn một: `scenes/`, `scripts/`, `assets/`, `data/`, `locale/`, `tests/` | `assets/` | `addons/` | `snake_case` cho file và thư mục (hướng dẫn style của Godot); tên class `PascalCase` |
| Unity | Nội dung tự làm trong `Assets/<Tên dự án>/` (`Scripts/`, `Scenes/`, `Prefabs/`, `Art/`, `Audio/`); asset bên thứ ba ở thư mục riêng | `Assets/<Tên dự án>/Art/`, `Audio/`, thư mục asset bên thứ ba | `Assets/Plugins/`, thư mục Asset Store | `PascalCase`, tên file C# trùng tên class; không dấu cách |
| Unreal | `Source/<Module>/{Public,Private}/`, `Content/`, `Config/`, `Plugins/` | `Content/` | `Plugins/` (bên thứ ba) | `PascalCase`; tiền tố tài sản theo quy ước đội, ghi trong sơ đồ |
| Web game (Vite + Phaser/Three/PixiJS) | `src/` (code), `public/` (tài sản phục vụ thẳng), `tests/` | `public/` | `vendor/` | `kebab-case` |

Chọn một kiểu chia trong mã nguồn (theo tính năng hoặc theo loại) và ghi trong sơ đồ. Unity: commit mọi file `.meta`; di chuyển asset trong Editor, không bằng lệnh shell, để giữ GUID. Godot 4 theo dõi bằng UID: di chuyển trong FileSystem dock của editor. Unreal: di chuyển trong Content Browser rồi Fix Up Redirectors.

Sơ đồ mẫu (Godot):

```
app/
├── project.godot
├── scenes/
├── scripts/
├── assets/            # (mở) ảnh, âm thanh, font; CREDITS.md
├── data/              # bảng chỉ số JSON đọc lúc chạy
├── locale/
├── addons/            # vendor
└── tests/
```

## `design/`

```
design/
├── README.md
├── open.md
├── gameplay/          # cơ chế, vòng lặp, kinh tế, cân bằng
├── narrative/         # cốt truyện, nhân vật, lore
├── ux/                # màn hình, luồng, điều khiển
├── brand/             # phong cách hình ảnh, giọng văn
├── audio/             # định hướng âm thanh, danh mục SFX
└── tech/              # kiến trúc, định dạng save, nền tảng
```

Danh mục thực thể (nhân vật, quái, vật phẩm, màn) theo luật "Danh mục thực thể" trong SKILL. Con số cân bằng đã chốt mà game đọc lúc chạy nằm trong `<src>/data/`; `design/gameplay/` mô tả và liên kết tới file dữ liệu, không chép số.

## Tài sản

- Tài sản tự làm: file nguồn (`.psd`, `.kra`, `.blend`, project âm thanh) ở `refs/` hoặc thư mục nguồn tài sản khai trong sơ đồ; file xuất dùng trong game ở thư mục tài sản của mã nguồn.
- Tài sản bên thứ ba: `CREDITS.md` trong thư mục tài sản, mỗi file một dòng: tên, nguồn, tác giả, license, ngày tải.
- Mức `pro`: tài sản nhị phân qua Git LFS. `.gitattributes` mẫu:

  ```
  *.png filter=lfs diff=lfs merge=lfs -text
  *.psd filter=lfs diff=lfs merge=lfs -text
  *.wav filter=lfs diff=lfs merge=lfs -text
  *.ogg filter=lfs diff=lfs merge=lfs -text
  *.mp3 filter=lfs diff=lfs merge=lfs -text
  *.fbx filter=lfs diff=lfs merge=lfs -text
  *.glb filter=lfs diff=lfs merge=lfs -text
  *.blend filter=lfs diff=lfs merge=lfs -text
  *.ttf filter=lfs diff=lfs merge=lfs -text
  *.uasset filter=lfs diff=lfs merge=lfs -text
  *.umap filter=lfs diff=lfs merge=lfs -text
  ```

  Script mức `pro` báo lỗi với ảnh, âm thanh, video, font, model, archive trong mã nguồn chưa có luật LFS.

## Ngôn ngữ

Godot: CSV (`keys,en,vi`) hoặc `.po`; JSON khi tự viết loader. Unity: package Localization (bảng là asset, kiểm tay). Unreal: Localization Dashboard (kiểm tay). Text trong scene dùng khóa (`MENU_START`), không viết câu.

## Gitignore thêm

```
.godot/
*.translation
Library/
Temp/
Logs/
obj/
Build/
Builds/
UserSettings/
Binaries/
Intermediate/
Saved/
DerivedDataCache/
.vs/
```

Script tự bỏ qua các thư mục sinh của engine (`.godot`, `Library`, `Temp`, `Binaries`, `Intermediate`, `Saved`, `DerivedDataCache`...).
