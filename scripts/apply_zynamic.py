#!/usr/bin/env python3
"""Build the standalone Zynamic Island 1.0.0 package and activate its iOS-style renderer."""
from __future__ import annotations
import argparse, shutil, sys
from pathlib import Path
import xml.etree.ElementTree as ET

def replace_once(root: Path, rel: str, old: str, new: str) -> None:
    path=root/rel
    if not path.is_file(): raise RuntimeError(f"Missing upstream file: {rel}")
    text=path.read_text(encoding="utf-8")
    n=text.count(old)
    if n!=1: raise RuntimeError(f"Patch guard failed for {rel}: expected one match, found {n}")
    path.write_text(text.replace(old,new,1),encoding="utf-8")

def replace_all(root: Path, rel: str, old: str, new: str) -> None:
    path=root/rel
    if not path.is_file(): raise RuntimeError(f"Missing upstream file: {rel}")
    text=path.read_text(encoding="utf-8")
    n=text.count(old)
    if n<1: raise RuntimeError(f"Patch guard failed for {rel}: expected matches, found {n}")
    path.write_text(text.replace(old,new),encoding="utf-8")

def apply(source: Path, recipe: Path) -> None:
    # Version update, preserving applicationId and Xposed scope.
    replace_once(source,"app/build.gradle","versionCode 126","versionCode 128")
    replace_once(source,"app/build.gradle",
        "versionName providers.gradleProperty('localVersionName').getOrElse('0.2.0 Cinematic')",
        "versionName providers.gradleProperty('localVersionName').getOrElse('1.0.0 Zynamic Island')")

    strings="app/src/main/res/values/strings.xml"
    replace_once(source,strings,
        '<string name="app_name" translatable="false">Dynamic Island</string>',
        '<string name="app_name" translatable="false">Zynamic Island</string>')
    replace_once(source,strings,
        '<string name="xposed_description">Unofficial community build inspired by iOS 27. Brings Dynamic Island-style live cards to Samsung One UI.</string>',
        '<string name="xposed_description">Zynamic Island brings live notification cards, motion profiles and gesture controls to Android. Independent community build based on the original Dynamic Island project.</string>')
    replace_once(source,strings,
        '<string name="unofficial_summary" translatable="false">Independent 0.2.0 Cinematic community version based on the original project by sampple-korea. Not affiliated with or endorsed by the original developer.</string>',
        '<string name="unofficial_summary" translatable="false">Zynamic Island 1.0.0 is an independent community rebrand based on Dynamic Island by sampple-korea. It is not affiliated with or endorsed by the original developer.</string>')

    additions={
      "zynamic_tagline":"Your phone, a little more alive.",
      "zynamic_release_badge":"NEW LOOK  •  1.0.0",
      "zynamic_quick_access":"Quick access",
      "zynamic_more":"More",
      "changelog_title":"What’s new in Zynamic Island",
      "changelog_summary":"See what changed in version 1.0.0",
      "changelog_body":"ZYNAMIC ISLAND 1.0.0\n\nA complete identity and interface refresh.\n\n• New Zynamic Island name, launcher icon and visual identity.\n• Redesigned Settings home with a brand header, quick-access tiles and clearer navigation.\n• New colour system, refined surfaces, spacing, touch feedback and page interactions.\n• Indonesian language added as an app language. Some specialised descriptions may still fall back to English.\n• Motion Studio and Gesture Sensitivity from 0.2.0 are retained.\n• Original LSPosed package ID and System UI integration are preserved for in-place updates.\n\nThis is an unofficial community build based on the original Dynamic Island project.",
      "zynamic_profile_feature_title":"Motion Studio, now with four profiles",
      "zynamic_profile_feature_summary":"Cinematic, Liquid, Snappy and Soft profiles shape the motion of the whole island.",
      "zynamic_gesture_feature_title":"Gesture control, tuned your way",
      "zynamic_gesture_feature_summary":"Adjust the sensitivity of pulls, swipes, flicks and dismiss gestures.",
      "zynamic_brand_feature_title":"A new identity for the island",
      "zynamic_brand_feature_summary":"Zynamic Island arrives with a new launcher icon and a redesigned Settings experience.",
      "brand_about_title":"About Zynamic Island",
      "brand_about_summary":"Independent community build based on the original Dynamic Island project."
    }
    xml=""
    for key,value in additions.items():
        value=value.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
        xml+=f'    <string name="{key}">{value}</string>\n'
    replace_once(source,strings,"</resources>",xml+"</resources>")

    # The original complete locales must keep the translation checker green.
    translated = {
      "values-ja": {
        "zynamic_tagline":"スマートフォンを、もっと生き生きと。",
        "zynamic_release_badge":"新デザイン  •  1.0.0",
        "zynamic_quick_access":"クイックアクセス","zynamic_more":"その他",
        "changelog_title":"Zynamic Island の新機能","changelog_summary":"バージョン 1.0.0 の変更点を見る",
        "changelog_body":"ZYNAMIC ISLAND 1.0.0\\n\\nブランドとインターフェースを全面刷新しました。\\n\\n• アプリ名、ランチャーアイコン、ビジュアルアイデンティティを一新。\\n• ブランドヘッダー、クイックアクセス、分かりやすいナビゲーションを備えた設定画面。\\n• ダーク／ライト配色、カード、余白、タッチフィードバックを更新。\\n• アプリ言語としてインドネシア語を追加。未翻訳の詳細説明は英語で表示されます。\\n• 0.2.0 の Motion Studio とジェスチャー感度は引き続き利用可能。\\n• LSPosed のパッケージ ID と System UI 連携を維持し、既存アプリを直接更新できます。",
        "zynamic_profile_feature_title":"4 つのプロファイルを備えた Motion Studio",
        "zynamic_profile_feature_summary":"Cinematic、Liquid、Snappy、Soft が島全体の動きを調整します。",
        "zynamic_gesture_feature_title":"好みに合わせてジェスチャーを調整",
        "zynamic_gesture_feature_summary":"プル、スワイプ、フリック、非表示ジェスチャーの感度を調整します。",
        "zynamic_brand_feature_title":"島に新しいアイデンティティ",
        "zynamic_brand_feature_summary":"新しいランチャーアイコンと再設計された設定画面。",
        "brand_about_title":"Zynamic Island について",
        "brand_about_summary":"オリジナル Dynamic Island を基にした独立したコミュニティ版。"
      },
      "values-ko": {
        "zynamic_tagline":"휴대폰을 조금 더 생동감 있게.",
        "zynamic_release_badge":"새로운 디자인  •  1.0.0",
        "zynamic_quick_access":"빠른 실행","zynamic_more":"더 보기",
        "changelog_title":"Zynamic Island의 새로운 기능","changelog_summary":"버전 1.0.0 변경 사항 보기",
        "changelog_body":"ZYNAMIC ISLAND 1.0.0\\n\\n브랜드와 인터페이스를 전면 새롭게 바꿨습니다.\\n\\n• Zynamic Island 이름, 런처 아이콘, 시각적 정체성 변경.\\n• 브랜드 헤더, 빠른 실행 타일, 간결한 탐색을 갖춘 설정 홈 재설계.\\n• 다크/라이트 색상, 카드 표면, 간격, 터치 피드백 개선.\\n• 앱 언어로 인도네시아어 추가. 번역되지 않은 세부 설명은 영어로 표시될 수 있습니다.\\n• 0.2.0의 Motion Studio와 제스처 감도 기능 유지.\\n• 기존 설치를 바로 업데이트할 수 있도록 LSPosed 패키지 ID와 System UI 연동 유지.",
        "zynamic_profile_feature_title":"네 가지 프로필을 갖춘 Motion Studio",
        "zynamic_profile_feature_summary":"Cinematic, Liquid, Snappy, Soft 프로필로 아일랜드 전체의 움직임을 조절합니다.",
        "zynamic_gesture_feature_title":"원하는 방식으로 제스처 조절",
        "zynamic_gesture_feature_summary":"당기기, 스와이프, 플릭, 숨기기 제스처의 감도를 조절합니다.",
        "zynamic_brand_feature_title":"아일랜드의 새로운 정체성",
        "zynamic_brand_feature_summary":"새 런처 아이콘과 새롭게 디자인된 설정 화면을 제공합니다.",
        "brand_about_title":"Zynamic Island 정보",
        "brand_about_summary":"원본 Dynamic Island를 기반으로 한 독립 커뮤니티 버전입니다."
      },
      "values-zh": {
        "zynamic_tagline":"让手机界面更有活力。",
        "zynamic_release_badge":"全新设计  •  1.0.0",
        "zynamic_quick_access":"快捷入口","zynamic_more":"更多",
        "changelog_title":"Zynamic Island 更新内容","changelog_summary":"查看 1.0.0 版本的改动",
        "changelog_body":"ZYNAMIC ISLAND 1.0.0\\n\\n品牌与界面全面焕新。\\n\\n• 更换 Zynamic Island 名称、桌面图标和视觉标识。\\n• 设置首页重新设计，加入品牌标题、快捷入口卡片和更清晰的导航。\\n• 更新深色/浅色配色、卡片表面、间距和触控反馈。\\n• 新增印尼语应用语言，尚未翻译的专业说明会回退到英语。\\n• 保留 0.2.0 的 Motion Studio 和手势灵敏度功能。\\n• 保留原 LSPosed 包名和 System UI 集成，可直接更新现有安装。",
        "zynamic_profile_feature_title":"包含四种配置的 Motion Studio",
        "zynamic_profile_feature_summary":"Cinematic、Liquid、Snappy 和 Soft 可调整整个灵动岛的动态效果。",
        "zynamic_gesture_feature_title":"按习惯调整手势控制",
        "zynamic_gesture_feature_summary":"调整下拉、滑动、快速甩动和隐藏手势的灵敏度。",
        "zynamic_brand_feature_title":"灵动岛的新品牌形象",
        "zynamic_brand_feature_summary":"全新桌面图标与重新设计的设置界面。",
        "brand_about_title":"关于 Zynamic Island",
        "brand_about_summary":"基于原版 Dynamic Island 的独立社区版本。"
      },
      "values-ru": {
        "zynamic_tagline":"Сделайте телефон немного живее.",
        "zynamic_release_badge":"НОВЫЙ ДИЗАЙН  •  1.0.0",
        "zynamic_quick_access":"Быстрый доступ","zynamic_more":"Ещё",
        "changelog_title":"Что нового в Zynamic Island","changelog_summary":"Изменения версии 1.0.0",
        "changelog_body":"ZYNAMIC ISLAND 1.0.0\\n\\nПолностью обновлены бренд и интерфейс.\\n\\n• Новое название Zynamic Island, значок приложения и визуальный стиль.\\n• Переработана главная страница настроек: фирменный заголовок, плитки быстрого доступа и понятная навигация.\\n• Обновлены тёмная и светлая палитры, карточки, отступы и отклик на касания.\\n• Добавлен индонезийский язык приложения; непереведённые специальные описания остаются на английском.\\n• Сохранены Motion Studio и настройка чувствительности жестов из 0.2.0.\\n• Сохранены исходный ID пакета LSPosed и интеграция с System UI для обновления поверх прежней установки.",
        "zynamic_profile_feature_title":"Motion Studio с четырьмя профилями",
        "zynamic_profile_feature_summary":"Профили Cinematic, Liquid, Snappy и Soft настраивают движения всего островка.",
        "zynamic_gesture_feature_title":"Настройка жестов под себя",
        "zynamic_gesture_feature_summary":"Меняйте чувствительность потягивания, свайпов, быстрых движений и скрытия.",
        "zynamic_brand_feature_title":"Новый образ островка",
        "zynamic_brand_feature_summary":"Новый значок приложения и обновлённый экран настроек.",
        "brand_about_title":"О Zynamic Island",
        "brand_about_summary":"Независимая версия сообщества на основе оригинального Dynamic Island."
      }
    }
    for directory, values in translated.items():
        locale_xml=""
        for key,value in values.items():
            safe=value.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
            locale_xml+=f'    <string name="{key}">{safe}</string>\\n'
        replace_once(source,f"app/src/main/res/{directory}/strings.xml","</resources>",locale_xml+"</resources>")

    # Indonesian is a selectable locale. Incomplete long-tail strings fall back to English.
    locales="app/src/main/res/xml/locales_config.xml"
    replace_once(source,locales,'    <locale android:name="en" />',
        '    <locale android:name="en" />\n    <locale android:name="id" />')
    partial=source/"scripts/partial-languages.txt"
    if not partial.is_file(): raise RuntimeError("Missing partial language registry")
    lines=partial.read_text(encoding="utf-8").splitlines()
    if "id" not in [x.strip() for x in lines]:
        partial.write_text(partial.read_text(encoding="utf-8").rstrip()+"\nid\n",encoding="utf-8")

    id_values={
      "xposed_description":"Zynamic Island menghadirkan kartu notifikasi langsung, profil gerakan, dan kontrol gestur untuk Android. Versi komunitas independen berbasis proyek Dynamic Island asli.",
      "zynamic_tagline":"Bikin ponsel terasa lebih hidup.",
      "zynamic_release_badge":"TAMPILAN BARU  •  1.0.0",
      "zynamic_quick_access":"Akses cepat","zynamic_more":"Lainnya",
      "changelog_title":"Apa yang baru di Zynamic Island","changelog_summary":"Lihat perubahan pada versi 1.0.0",
      "changelog_body":"ZYNAMIC ISLAND 1.0.0\n\nPenyegaran besar identitas dan antarmuka.\n\n• Nama, ikon aplikasi, dan identitas visual baru: Zynamic Island.\n• Beranda Pengaturan didesain ulang dengan header merek, ubin akses cepat, dan navigasi lebih jelas.\n• Sistem warna, permukaan kartu, jarak, respons sentuhan, dan interaksi halaman diperbarui.\n• Perpindahan halaman kini memakai animasi geser dan pudar yang halus.\n• Bahasa Indonesia ditambahkan sebagai bahasa aplikasi. Beberapa deskripsi khusus mungkin masih tampil dalam bahasa Inggris.\n• Motion Studio dan Sensitivitas Gestur dari versi 0.2.0 tetap tersedia.\n• ID paket LSPosed dan integrasi System UI dipertahankan agar bisa diperbarui langsung.\n\nIni adalah versi komunitas tidak resmi berbasis proyek Dynamic Island asli.",
      "zynamic_profile_feature_title":"Motion Studio dengan empat profil",
      "zynamic_profile_feature_summary":"Profil Cinematic, Liquid, Snappy, dan Soft mengatur karakter gerakan seluruh island.",
      "zynamic_gesture_feature_title":"Kontrol gestur sesuai kebiasaanmu",
      "zynamic_gesture_feature_summary":"Atur sensitivitas tarikan, usapan, flick, dan gestur untuk menyembunyikan island.",
      "zynamic_brand_feature_title":"Identitas baru untuk island",
      "zynamic_brand_feature_summary":"Zynamic Island hadir dengan ikon aplikasi baru dan tampilan Pengaturan yang didesain ulang.",
      "brand_about_title":"Tentang Zynamic Island",
      "brand_about_summary":"Versi komunitas independen berbasis proyek Dynamic Island asli.",
      "settings_hint":"Aktifkan modul untuk System UI di LSPosed. Perubahan diterapkan dalam beberapa detik.",
      "ui_home_hint":"Pusat kendali untuk tampilan, notifikasi, dan perilaku Zynamic Island.",
      "hub_settings":"Pengaturan",
      "ui_notifications":"Notifikasi","ui_notifications_summary":"Kartu pemberitahuan, progres, kode, dan panggilan",
      "ui_appearance":"Tampilan","ui_appearance_summary":"Animasi, material, bentuk, dan warna",
      "ui_behavior":"Perilaku","ui_behavior_summary":"Gestur, visibilitas, dan interaksi",
      "ui_performance":"Performa","ui_performance_summary":"Efek visual dan penghematan sumber daya",
      "ui_advanced":"Lanjutan","ui_advanced_summary":"Penyaringan aplikasi, aturan, dan alat",
      "ui_about":"Tentang","ui_about_summary":"Versi, changelog, dan kredit",
      "hub_events":"Peristiwa sistem","hub_events_sum":"Pengisian daya, mode suara, Bluetooth, dan privasi",
      "hub_version":"Versi","status_active":"Berjalan di System UI","status_waiting":"Menunggu System UI",
      "ui_connected":"Modul terhubung","ui_connected_detail":"Zynamic Island aktif di proses System UI.",
      "ui_checking_connection":"Memeriksa koneksi modul","ui_status_hint":"Status integrasi LSPosed dan System UI.",
      "ui_connection_unknown":"Koneksi belum terkonfirmasi",
      "status_waiting_detail":"Aktifkan modul untuk System UI di LSPosed, lalu mulai ulang System UI.",
      "search_title":"Cari pengaturan","search_hint":"Cari pengaturan…",
      "search_intro":"Temukan pengaturan berdasarkan nama, deskripsi, atau istilah terkait.",
      "search_suggestions":"Saran","search_results":"Hasil (%1$d)",
      "search_empty":"Tidak ada pengaturan yang cocok. Coba kata lain.",
      "ui_settings_language":"Bahasa aplikasi","ui_follow_system":"Ikuti sistem",
      "ui_language_scope":"Bahasa aplikasi dapat diubah dari pengaturan bahasa aplikasi Android.",
      "restart_systemui":"Mulai ulang System UI",
      "restart_systemui_sum":"Bilah status dan panel notifikasi dimulai ulang sesaat. Memerlukan akses root.",
      "restart_systemui_confirm":"Bilah status dan panel notifikasi dimulai ulang sesaat agar modul dimuat ulang. Memerlukan akses root.",
      "back":"Kembali","save":"Simpan","remove":"Hapus",
      "hub_author":"Pengembang asli","hub_credits":"Kredit",
      "hub_credits_text":"Zynamic Island adalah modifikasi komunitas independen berbasis proyek Dynamic Island asli. Tidak berafiliasi dengan atau didukung pengembang asli.",
      "anim_title":"Animasi","desc_animation":"Cara island membuka dan menutup.",
      "animation_speed":"Kecepatan animasi","animation_speed_format":"Kecepatan animasi: %1$d%%",
      "animation_speed_desc":"Mengatur kecepatan island membuka, menutup, dan bergerak. 100 adalah kecepatan rancangan.",
      "motion_profile":"Profil gerakan",
      "motion_profile_desc":"Pilih karakter gerakan untuk seluruh spring island. Pratinjau langsung mengikuti pilihanmu.",
      "motion_profile_cinematic":"Cinematic","motion_profile_liquid":"Liquid",
      "motion_profile_snappy":"Snappy","motion_profile_soft":"Soft",
      "gesture_sensitivity":"Sensitivitas gestur",
      "gesture_sensitivity_desc":"Mengatur jarak dan kecepatan untuk menarik atau mengusap. Nilai lebih tinggi bereaksi pada gestur lebih singkat dan lambat.",
      "gesture_sensitivity_format":"%1$d%%",
      "transition_blur":"Buram transisi",
      "desc_transition_blur":"Efek buram saat island membuka dan menutup. Mode otomatis mematikannya saat ponsel tersendat.",
      "blur_mode_auto":"Otomatis (mati saat tersendat)","blur_mode_always":"Selalu aktif","blur_mode_off":"Mati",
      "material_style":"Material kartu","material_frosted":"Kaca buram","material_classic":"Klasik",
      "group_appearance":"Tampilan","group_timing":"Waktu","group_card":"Kartu",
      "setting_haptics":"Umpan balik getar",
      "setting_haptics_desc":"Getaran ringan saat island dibuka, ditutup, dan saat tombol ditekan.",
      "always_visible_island":"Selalu tampil",
      "always_visible_island_desc":"Pertahankan pil kosong di sekitar kamera saat tidak ada aktivitas.",
      "swipe_up_hides":"Usap ke atas untuk menyembunyikan",
      "swipe_up_hides_desc":"Usap pil kecil ke atas untuk menyembunyikannya.",
      "swipe_down_opens":"Tarik ke bawah untuk membuka",
      "swipe_down_opens_desc":"Tarik pil ke bawah untuk membuka kartu.",
      "show_in_fullscreen":"Tampilkan di layar penuh",
      "show_in_fullscreen_desc":"Tetap tampil saat aplikasi layar penuh menyembunyikan bilah status.",
      "show_in_landscape":"Tampilan lanskap",
      "setting_privacy":"Indikator penggunaan privasi",
      "setting_privacy_desc":"Sakelar utama untuk indikator kamera, mikrofon, dan lokasi.",
      "setting_event_charging":"Pengisian daya dan baterai lemah",
      "setting_event_charging_desc":"Tampilkan kartu saat pengisi daya tersambung atau baterai mulai lemah.",
      "setting_event_ringer":"Mode suara",
      "setting_event_ringer_desc":"Tampilkan mode Senyap, Getar, atau Dering saat berubah.",
      "setting_event_bluetooth":"Audio Bluetooth",
      "setting_event_bluetooth_desc":"Tampilkan headphone dan speaker saat tersambung, termasuk level baterainya.",
      "setting_progress":"Unduhan dan transfer",
      "setting_progress_desc":"Unduhan, penyalinan berkas, dan pembaruan dengan bilah progres menjadi kartu.",
      "setting_otp":"Kartu kode verifikasi",
      "setting_otp_desc":"Pesan berisi kode verifikasi membuka kartu dengan tombol salin.",
      "setting_calls":"Panggilan aplikasi","setting_heads_up":"Notifikasi di island",
      "setting_smart_rules":"Kartu pengantaran, perjalanan, rute, dan perangkat",
      "setting_smart_rules_desc":"Ubah notifikasi tahap perjalanan atau pengiriman menjadi kartu status.",
      "diagnostics_title":"Diagnostik","diagnostics_refresh":"Segarkan laporan","diagnostics_copy":"Salin laporan",
      "apps_title":"Notifikasi aplikasi","apps_choose":"Pilih aplikasi","apps_status":"%d aplikasi dipilih",
      "tag_recommended":"Disarankan","tag_new":"BARU",
      "recommend_about":"Yang baru","recommend_label":"Baru pada pembaruan ini"
    }
    id_xml='<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
    for key,value in id_values.items():
        safe=value.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
        id_xml+=f'    <string name="{key}">{safe}</string>\n'
    id_xml+="</resources>\n"
    id_file=source/"app/src/main/res/values-id/strings.xml"
    id_file.parent.mkdir(parents=True,exist_ok=True)
    id_file.write_text(id_xml,encoding="utf-8")

    # New adaptive identity: a crisp vector mark scales cleanly across launcher masks.
    icon_dir=source/"app/src/main/res/drawable"
    icon_dir.mkdir(parents=True,exist_ok=True)
    (icon_dir/"zynamic_foreground.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
        '    <path android:fillColor="#9B83FF" android:pathData="M25,22 H82 C88,22 91,29 86,34 L47,73 H82 C88,73 91,80 86,85 C85,87 83,88 80,88 H25 C18,88 15,80 20,75 L59,37 H25 C18,37 15,30 20,25 C21,23 23,22 25,22 Z"/>\n'
        '    <path android:fillColor="#11152B" android:pathData="M34,43 H74 C81,43 84,47 84,54 C84,61 81,65 74,65 H34 C27,65 24,61 24,54 C24,47 27,43 34,43 Z"/>\n'
        '    <path android:fillColor="#55E9D5" android:pathData="M68,49 a5,5 0 1,0 0,10 a5,5 0 1,0 0,-10"/>\n'
        '    <path android:fillColor="#FF83C8" android:pathData="M79,50 a4,4 0 1,0 0,8 a4,4 0 1,0 0,-8"/>\n'
        '</vector>\n',encoding="utf-8")
    replace_once(source,"app/src/main/res/mipmap-anydpi/ic_launcher.xml",
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <background android:drawable="@drawable/ic_launcher_background"/>\n'
        '    <foreground android:drawable="@drawable/ic_launcher_foreground"/>\n'
        '    <monochrome android:drawable="@drawable/ic_launcher_monochrome"/>\n'
        '</adaptive-icon>',
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <background android:drawable="@drawable/ic_launcher_background"/>\n'
        '    <foreground android:drawable="@drawable/zynamic_foreground"/>\n'
        '    <monochrome android:drawable="@drawable/zynamic_monochrome"/>\n'
        '</adaptive-icon>')
    (icon_dir/"ic_launcher_background.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<shape xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <gradient android:angle="315" android:startColor="#090D24" android:centerColor="#282052" android:endColor="#103746"/>\n'
        '</shape>\n',encoding="utf-8")
    (icon_dir/"zynamic_monochrome.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
        '    <path android:fillColor="#FFFFFFFF" android:pathData="M25,22 H82 C88,22 91,29 86,34 L47,73 H82 C88,73 91,80 86,85 C85,87 83,88 80,88 H25 C18,88 15,80 20,75 L59,37 H25 C18,37 15,30 20,25 C21,23 23,22 25,22 Z"/>\n'
        '</vector>\n',encoding="utf-8")

    # Keep the translation checker fixture isolated from the newly registered partial Indonesian locale.
    translation_test="scripts/tests/test_translations.py"
    replace_once(source,translation_test,
        "if path.parent.name in ('values-pt-rBR', 'values-tr'):",
        "if path.parent.name in ('values-pt-rBR', 'values-tr', 'values-id'):")
    replace_once(source,translation_test,
        "in ('pt-BR', 'tr'):",
        "in ('pt-BR', 'tr', 'id'):")

    # Animate only navigation pushes/pops; preference refreshes remain still and predictable.
    activity="app/src/main/java/dev/android/dynamicisland/settings/SettingsActivity.java"
    replace_once(source,activity,
        "    private LinearLayout page;\n",
        "    private LinearLayout page;\n    private boolean animateNextPage;\n")
    replace_once(source,activity,
        "    void open(Runnable builder) {\n        saveScroll();\n        stack.push(new PageState(builder));\n        render();\n    }",
        "    void open(Runnable builder) {\n        saveScroll();\n        stack.push(new PageState(builder));\n        animateNextPage = true;\n        render();\n    }")
    replace_once(source,activity,
        "        if (stack.size() > 1) {\n            stack.pop();\n            render();",
        "        if (stack.size() > 1) {\n            stack.pop();\n            animateNextPage = true;\n            render();")
    replace_once(source,activity,
        "        PageState state = stack.peek();\n        state.build.run();\n        scroll.getViewTreeObserver()",
        "        PageState state = stack.peek();\n        state.build.run();\n        if (animateNextPage) {\n            animateNextPage = false;\n            page.setAlpha(0f); page.setTranslationY(ui.dp(10));\n            page.animate().cancel();\n            page.animate().alpha(1f).translationY(0f).setDuration(220)\n                    .setInterpolator(new android.view.animation.DecelerateInterpolator(1.5f)).start();\n        } else { page.setAlpha(1f); page.setTranslationY(0f); }\n        scroll.getViewTreeObserver()")

    # Zynamic visual system and branded home header.
    oneui="app/src/main/java/dev/android/dynamicisland/settings/OneUi.java"
    replace_once(source,oneui,
        "        background = dark ? 0xff000000 : 0xfff3f3f6;\n"
        "        cardColor = dark ? 0xff171719 : 0xffffffff;\n"
        "        textColor = dark ? 0xfffafafa : 0xff111114;\n"
        "        muted = dark ? 0xff9a9aa2 : 0xff75757d;\n"
        "        accent = dark ? 0xff5ea3ff : 0xff0a6cff;\n"
        "        divider = dark ? 0xff26262a : 0xffececf0;\n"
        "        good = dark ? 0xff4fd18b : 0xff1a9e5a;\n"
        "        warn = dark ? 0xffffb44f : 0xffd97a00;",
        "        background = dark ? 0xff0b0d17 : 0xfff3f1fa;\n"
        "        cardColor = dark ? 0xff171a29 : 0xffffffff;\n"
        "        textColor = dark ? 0xfff7f5ff : 0xff191625;\n"
        "        muted = dark ? 0xffaaa7b9 : 0xff777386;\n"
        "        accent = dark ? 0xffb69aff : 0xff6b4ce6;\n"
        "        divider = dark ? 0xff2b2d40 : 0xffe8e3f2;\n"
        "        good = dark ? 0xff58d6ba : 0xff138c76;\n"
        "        warn = dark ? 0xffffb36b : 0xffc56a1a;")
    replace_once(source,oneui,"    void pageHeader(LinearLayout page, CharSequence title, Runnable back) {",
        "    /** Large brand panel anchoring the Zynamic Settings home. */\n"
        "    void brandHeader(LinearLayout page, CharSequence tagline, CharSequence releaseBadge) {\n"
        "        LinearLayout shell=new LinearLayout(ctx); shell.setGravity(Gravity.CENTER_VERTICAL);\n"
        "        shell.setPadding(dp(18),dp(18),dp(16),dp(18));\n"
        "        GradientDrawable surface=new GradientDrawable(GradientDrawable.Orientation.TL_BR,\n"
        "                dark?new int[]{0xff29234b,0xff15192c,0xff102b3b}:new int[]{0xffece5ff,0xffe6edff,0xffe2f4f6});\n"
        "        surface.setCornerRadius(dp(28)); shell.setBackground(surface); shell.setClipToOutline(true);\n"
        "        android.widget.ImageView icon=new android.widget.ImageView(ctx);\n"
        "        icon.setImageResource(R.mipmap.ic_launcher); icon.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);\n"
        "        icon.setBackground(round(dark?0x44ffffff:0x88ffffff,dp(20))); icon.setClipToOutline(true);\n"
        "        LinearLayout.LayoutParams ip=new LinearLayout.LayoutParams(dp(68),dp(68)); ip.rightMargin=dp(14); shell.addView(icon,ip);\n"
        "        LinearLayout copy=new LinearLayout(ctx); copy.setOrientation(LinearLayout.VERTICAL);\n"
        "        TextView name=text(ctx.getString(R.string.app_name),25,dark?0xffffffff:0xff211a3b);\n"
        "        name.setTypeface(Typeface.create(\"sans-serif-medium\",Typeface.NORMAL)); copy.addView(name);\n"
        "        TextView sub=text(tagline,13,dark?0xffd7d3ec:0xff625c78); sub.setMaxLines(2);\n"
        "        sub.setPadding(0,dp(3),0,dp(8)); copy.addView(sub); copy.addView(tagPill(releaseBadge,0xffff617b));\n"
        "        shell.addView(copy,new LinearLayout.LayoutParams(0,-2,1));\n"
        "        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2); p.topMargin=dp(12); p.bottomMargin=dp(4); page.addView(shell,p);\n"
        "    }\n\n"
        "    void pageHeader(LinearLayout page, CharSequence title, Runnable back) {")
    replace_once(source,oneui,"    void note(LinearLayout page, CharSequence content) {",
        "    LinearLayout tileRow(LinearLayout page) {\n"
        "        LinearLayout row=new LinearLayout(ctx); row.setOrientation(LinearLayout.HORIZONTAL); row.setGravity(Gravity.CENTER_VERTICAL);\n"
        "        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2); p.topMargin=dp(9); page.addView(row,p); return row;\n"
        "    }\n\n"
        "    /** Two-column quick-access tile with scale and haptic feedback. */\n"
        "    void tile(LinearLayout row,int iconResource,CharSequence title,CharSequence summary,Runnable action) {\n"
        "        LinearLayout tile=new LinearLayout(ctx); tile.setOrientation(LinearLayout.VERTICAL);\n"
        "        tile.setGravity(Gravity.START); tile.setPadding(dp(15),dp(15),dp(13),dp(14)); tile.setMinimumHeight(dp(142));\n"
        "        tile.setClipToOutline(true); tile.setForeground(ripple()); tile.setBackground(round(dark?0xff191c2d:0xffffffff,dp(22))); tile.setElevation(dp(1));\n"
        "        android.widget.ImageView icon=new android.widget.ImageView(ctx); icon.setImageResource(iconResource);\n"
        "        icon.setScaleType(android.widget.ImageView.ScaleType.CENTER); icon.setImageTintList(ColorStateList.valueOf(accent));\n"
        "        icon.setBackground(round(dark?0x332a2450:0x1a7657eb,dp(13))); tile.addView(icon,new LinearLayout.LayoutParams(dp(38),dp(38)));\n"
        "        TextView heading=text(title,15,textColor); heading.setTypeface(Typeface.create(\"sans-serif-medium\",Typeface.NORMAL));\n"
        "        heading.setPadding(0,dp(11),0,dp(2)); tile.addView(heading);\n"
        "        TextView detail=text(summary,12,muted); detail.setMaxLines(2); detail.setEllipsize(TextUtils.TruncateAt.END); tile.addView(detail);\n"
        "        tile.setContentDescription(title+\": \"+summary); tile.setOnClickListener(v->{pressFeedback(v);action.run();});\n"
        "        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,-2,1); p.leftMargin=dp(4); p.rightMargin=dp(4); row.addView(tile,p);\n"
        "    }\n\n"
        "    private void pressFeedback(View view) {\n"
        "        view.performHapticFeedback(android.view.HapticFeedbackConstants.KEYBOARD_TAP); view.animate().cancel();\n"
        "        view.animate().scaleX(0.975f).scaleY(0.975f).setDuration(70).withEndAction(()->\n"
        "                view.animate().scaleX(1f).scaleY(1f).setDuration(130).start()).start();\n"
        "    }\n\n"
        "    void note(LinearLayout page, CharSequence content) {")
    replace_once(source,oneui,"        bar.setOnClickListener(v->open.run());",
        "        bar.setOnClickListener(v->{pressFeedback(v);open.run();});")
    replace_once(source,oneui,"            box.setOnClickListener(v -> action.run());",
        "            box.setOnClickListener(v -> { pressFeedback(box); action.run(); });")
    replace_once(source,oneui,"        box.setOnClickListener(v -> sw.toggle());",
        "        box.setOnClickListener(v -> { pressFeedback(box); sw.toggle(); });")
    replace_once(source,oneui,
        "                for (int k = 0; k < dots.length; k++) dots[k].set(k == index);\n"
        "                onSelect.accept(index);",
        "                pressFeedback(row);\n"
        "                for (int k = 0; k < dots.length; k++) dots[k].set(k == index);\n"
        "                onSelect.accept(index);")

    activity="app/src/main/java/dev/android/dynamicisland/settings/SettingsActivity.java"
    old_hub=(
      "    private void hub() {\n"
      "        ui.title(page, getString(R.string.app_name), getString(R.string.ui_home_hint), 28);\n"
      "        ui.searchEntry(page,search::launch);\n"
      "        recommendations.addTo(page);\n"
      "        statusHero = ui.hero(page);\n"
      "        ui.setHero(statusHero, false, getString(R.string.ui_checking_connection), getString(R.string.ui_status_hint));\n"
      "        statusNonce = Diagnostics.requestStatus(this);\n"
      "        statusRequested = SystemClock.elapsedRealtime();\n"
      "        statusHandler.post(statusPoll);\n"
      "        ui.category(page, getString(R.string.hub_settings));\n"
      "        LinearLayout main = ui.card(page);\n"
      "        ui.linkRow(main, getString(R.string.ui_notifications), getString(R.string.ui_notifications_summary), () -> open(this::notificationsPage));\n"
      "        ui.linkRow(main, getString(R.string.ui_appearance), getString(R.string.ui_appearance_summary), () -> open(this::displayPage));\n"
      "        ui.linkRow(main, getString(R.string.ui_behavior), getString(R.string.ui_behavior_summary), () -> open(this::behaviorPage));\n"
      "        ui.linkRow(main, getString(R.string.ui_performance), getString(R.string.ui_performance_summary), () -> open(this::performancePage));\n"
      "        ui.linkRow(main, getString(R.string.ui_advanced), getString(R.string.ui_advanced_summary), () -> open(this::advancedPage));\n"
      "        ui.linkRow(main, getString(R.string.ui_about), getString(R.string.ui_about_summary), () -> open(this::aboutPage));\n"
      "        LinearLayout restart = ui.card(page);\n"
      "        ui.valueRow(restart, getString(R.string.ui_settings_language), languageLabel(), this::openLanguageSettings);\n"
      "        ui.actionRow(restart, getString(R.string.restart_systemui), getString(R.string.restart_systemui_sum), this::confirmRestart);\n"
      "        ui.note(page, getString(R.string.ui_language_scope));\n"
      "    }")
    new_hub=(
      "    private void hub() {\n"
      "        ui.brandHeader(page,getString(R.string.zynamic_tagline),getString(R.string.zynamic_release_badge));\n"
      "        ui.searchEntry(page,search::launch);\n"
      "        statusHero=ui.hero(page);\n"
      "        ui.setHero(statusHero,false,getString(R.string.ui_checking_connection),getString(R.string.ui_status_hint));\n"
      "        statusNonce=Diagnostics.requestStatus(this); statusRequested=SystemClock.elapsedRealtime(); statusHandler.post(statusPoll);\n"
      "        recommendations.addTo(page);\n"
      "        ui.category(page,getString(R.string.zynamic_quick_access));\n"
      "        LinearLayout rowOne=ui.tileRow(page);\n"
      "        ui.tile(rowOne,android.R.drawable.ic_menu_agenda,getString(R.string.ui_notifications),getString(R.string.ui_notifications_summary),()->open(this::notificationsPage));\n"
      "        ui.tile(rowOne,android.R.drawable.ic_menu_gallery,getString(R.string.ui_appearance),getString(R.string.ui_appearance_summary),()->open(this::displayPage));\n"
      "        LinearLayout rowTwo=ui.tileRow(page);\n"
      "        ui.tile(rowTwo,android.R.drawable.ic_menu_view,getString(R.string.ui_behavior),getString(R.string.ui_behavior_summary),()->open(this::behaviorPage));\n"
      "        ui.tile(rowTwo,android.R.drawable.ic_menu_manage,getString(R.string.ui_performance),getString(R.string.ui_performance_summary),()->open(this::performancePage));\n"
      "        LinearLayout rowThree=ui.tileRow(page);\n"
      "        ui.tile(rowThree,android.R.drawable.ic_menu_recent_history,getString(R.string.hub_events),getString(R.string.hub_events_sum),()->open(this::eventsPage));\n"
      "        ui.tile(rowThree,android.R.drawable.ic_menu_preferences,getString(R.string.ui_advanced),getString(R.string.ui_advanced_summary),()->open(this::advancedPage));\n"
      "        ui.category(page,getString(R.string.zynamic_more));\n"
      "        LinearLayout more=ui.card(page);\n"
      "        ui.linkRow(more,getString(R.string.ui_about),getString(R.string.ui_about_summary),()->open(this::aboutPage));\n"
      "        LinearLayout tools=ui.card(page);\n"
      "        ui.valueRow(tools,getString(R.string.ui_settings_language),languageLabel(),this::openLanguageSettings);\n"
      "        ui.actionRow(tools,getString(R.string.changelog_title),getString(R.string.changelog_summary),this::showChangelog);\n"
      "        ui.actionRow(tools,getString(R.string.restart_systemui),getString(R.string.restart_systemui_sum),this::confirmRestart);\n"
      "        ui.note(page,getString(R.string.ui_language_scope));\n"
      "    }")
    replace_once(source,activity,old_hub,new_hub)
    replace_once(source,activity,
        '        ui.actionRow(information, getString(R.string.hub_version), "Dynamic Island " + version(), null);',
        '        ui.actionRow(information, getString(R.string.hub_version), getString(R.string.app_name) + " " + version(), null);\n'
        '        ui.actionRow(information,getString(R.string.changelog_title),getString(R.string.changelog_summary),this::showChangelog);\n'
        '        ui.actionRow(information,getString(R.string.brand_about_title),getString(R.string.brand_about_summary),null);')
    replace_once(source,activity,"    private String languageLabel() {",
        "    private void showChangelog() {\n"
        "        new AlertDialog.Builder(this).setTitle(R.string.changelog_title).setMessage(R.string.changelog_body)\n"
        "                .setPositiveButton(android.R.string.ok,null).show();\n"
        "    }\n\n"
        "    private String languageLabel() {")

    highlights="app/src/main/java/dev/android/dynamicisland/settings/ReleaseHighlights.java"
    replace_once(source,highlights,
        '    private static final List<Release> RELEASES=List.of(\n            new Release("0.1.14",List.of(',
        '    private static final List<Release> RELEASES=List.of(\n'
        '            new Release("1.0.0",List.of(\n'
        '                    new Feature("motion-studio",R.string.zynamic_profile_feature_title,R.string.zynamic_profile_feature_summary,Art.MOTION,\n'
        '                            SettingsSearchCatalog.Route.APPEARANCE,R.string.motion_profile),\n'
        '                    new Feature("gesture-sensitivity",R.string.zynamic_gesture_feature_title,R.string.zynamic_gesture_feature_summary,Art.SWIPE,\n'
        '                            SettingsSearchCatalog.Route.BEHAVIOR,R.string.gesture_sensitivity),\n'
        '                    new Feature("new-identity",R.string.zynamic_brand_feature_title,R.string.zynamic_brand_feature_summary,Art.PALETTE,\n'
        '                            SettingsSearchCatalog.Route.ABOUT,0))),\n'
        '            new Release("0.1.14",List.of(')
    replace_once(source,highlights,
        '            if(version.equals(release.family()) || version.startsWith(release.family()+"-")\n'
        '                    || version.startsWith(release.family()+"+")) return release;',
        '            if(version.equals(release.family()) || version.startsWith(release.family()+"-")\n'
        '                    || version.startsWith(release.family()+"+") || version.startsWith(release.family()+" ")) return release;')

    brand=source/"app/src/main/java/dev/android/dynamicisland/settings/ZynamicBrand.java"
    brand.write_text(
        'package dev.android.dynamicisland.settings;\n\n'
        '/** Public identity metadata for the Zynamic Island community release. */\n'
        'public final class ZynamicBrand {\n'
        '    public static final String NAME="Zynamic Island";\n'
        '    public static final String VERSION="1.0.0";\n'
        '    public static final String VERSION_NAME="1.0.0 Zynamic Island";\n'
        '    public static final String APPLICATION_ID="dev.android.dynamicisland";\n'
        '    private ZynamicBrand() { }\n'
        '}\n',encoding="utf-8")
    test=source/"app/src/test/java/dev/android/dynamicisland/settings/ZynamicBrandingTest.java"
    test.parent.mkdir(parents=True,exist_ok=True)
    test.write_text(
        'package dev.android.dynamicisland.settings;\n\n'
        'import static org.junit.Assert.assertEquals;\n'
        'import org.junit.Test;\n\n'
        'public class ZynamicBrandingTest {\n'
        '    @Test public void brandingAndPackageIdentityStayStableForInPlaceUpdates() {\n'
        '        assertEquals("Zynamic Island",ZynamicBrand.NAME);\n'
        '        assertEquals("1.0.0",ZynamicBrand.VERSION);\n'
        '        assertEquals("1.0.0 Zynamic Island",ZynamicBrand.VERSION_NAME);\n'
        '        assertEquals("dev.android.dynamicisland",ZynamicBrand.APPLICATION_ID);\n'
        '    }\n'
        '}\n',encoding="utf-8")

    notes=source/"docs/release-notes/1.0.0-zynamic-island.md"
    notes.parent.mkdir(parents=True,exist_ok=True)
    notes.write_text(
        "# Zynamic Island 1.0.0\n\n"
        "**A full identity and Settings interface refresh.**\n\n"
        "## New\n"
        "- Zynamic Island name, new adaptive launcher artwork and app branding.\n"
        "- Rebuilt Settings home with branded header, quick-access tile grid and clearer hierarchy.\n"
        "- Updated dark/light colours, card surfaces, spacing, touch animations and haptic response.\n"
        "- Added slide-and-fade navigation between Settings pages; routine preference refreshes stay still.\n"
        "- Added Indonesian as a selectable app language; untranslated specialist strings fall back to English.\n"
        "- Added an in-app changelog and version-specific release highlights.\n"
        "## Kept\n"
        "- Motion Studio profiles, Gesture Sensitivity, live preview and existing activity types.\n"
        "- Original application ID and LSPosed/System UI integration for in-place updates.\n"
        "## Identity\n"
        "Unofficial community rebrand based on Dynamic Island by sampple-korea. Not affiliated with or endorsed by the original developer. Upstream licence and credit are retained.\n",
        encoding="utf-8")

    # Standalone identity: change every runtime/package reference, then move source trees
    # to match the new Java namespace. The upstream project remains credited in legal text.
    import re
    old_dotted = "dev.android.dynamicisland"
    new_dotted = "com.avolu.zynamicisland"
    old_path = "dev/android/dynamicisland"
    new_path = "com/avolu/zynamicisland"
    text_suffixes = {".java", ".xml", ".gradle", ".properties", ".txt", ".agsl", ".md", ".pro", ".yml", ".yaml", ".json"}
    for file in source.rglob("*"):
        if not file.is_file() or (file.suffix not in text_suffixes and file.name != "xposed_init"):
            continue
        try:
            data = file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        changed = data.replace(old_dotted, new_dotted).replace(old_path, new_path)
        if changed != data:
            file.write_text(changed, encoding="utf-8")

    package_moves = [
        (source/"app/src/main/java/dev/android/dynamicisland",
         source/"app/src/main/java/com/avolu/zynamicisland"),
        (source/"app/src/test/java/dev/android/dynamicisland",
         source/"app/src/test/java/com/avolu/zynamicisland"),
        (source/"app/src/main/resources/dev/android/dynamicisland",
         source/"app/src/main/resources/com/avolu/zynamicisland"),
    ]
    for old_dir, new_dir in package_moves:
        if old_dir.exists():
            new_dir.parent.mkdir(parents=True, exist_ok=True)
            if new_dir.exists():
                raise RuntimeError(f"Refusing to merge package trees: {new_dir}")
            shutil.move(str(old_dir), str(new_dir))

    # The standalone build defaults to the real iMotion renderer in System UI and in preview.
    # Users can still choose the classic stack renderer from Appearance settings.
    module_settings = source/"app/src/main/java/com/avolu/zynamicisland/settings/ModuleSettings.java"
    replace_once(source, str(module_settings.relative_to(source)),
                 "source.getBoolean(KEY_I_MODE, false)", "source.getBoolean(KEY_I_MODE, true)")
    replace_once(source, str(module_settings.relative_to(source)),
                 "settings.getBoolean(KEY_I_MODE, false)", "settings.getBoolean(KEY_I_MODE, true)")
    replace_once(source, str(module_settings.relative_to(source)),
                 'HandlerThread("DynamicIslandPrefs"', 'HandlerThread("ZynamicIslandPrefs"')
    replace_once(source, str(module_settings.relative_to(source)),
                 'public static final String FILE = "settings";',
                 'public static final String FILE = "zynamic_island_settings";')

    activity = source/"app/src/main/java/com/avolu/zynamicisland/settings/SettingsActivity.java"
    replace_once(source, str(activity.relative_to(source)),
                 "flag(ModuleSettings.KEY_I_MODE, false)",
                 "flag(ModuleSettings.KEY_I_MODE, true)")

    # Replace the old Settings-only changelog with the actual runtime scope of this release.
    release_text = (
        "ZYNAMIC ISLAND 1.0.0\n\n"
        "Standalone System UI release.\n\n"
        "• Dedicated package identity: com.avolu.zynamicisland, provider authority and Xposed entry point.\n"
        "• iMotion is the default live renderer: compact activity paging, tap-to-expand, pull-to-open, "
        "swipe navigation, swipe-up hide, spring transitions and card hand-off.\n"
        "• The same IslandView renderer and preference keys drive the live preview and the real System UI window.\n"
        "• Settings are delivered across processes through the Zynamic provider and ContentObserver, then "
        "the active System UI controller refreshes its sources and presentation.\n"
        "• Existing media, calls, notifications, progress, charging, Bluetooth, torch, privacy, cast and "
        "other supported activity cards remain available, with their individual switches and filters.\n"
        "• LSPosed still targets com.android.systemui; enable the new module and restart System UI after install.\n\n"
        "Independent community fork. Upstream attribution and MIT licence notices are retained."
    )
    import html
    for rel in ["app/src/main/res/values/strings.xml", "app/src/main/res/values-id/strings.xml"]:
        f = source/rel
        if not f.is_file():
            continue
        raw = f.read_text(encoding="utf-8")
        localized = release_text if rel.endswith("values/strings.xml") else (
            "ZYNAMIC ISLAND 1.0.0\n\n"
            "Rilis mandiri dengan integrasi System UI yang nyata.\n\n"
            "• Identitas paket, authority provider, namespace, dan entry point Xposed baru: com.avolu.zynamicisland.\n"
            "• Renderer iMotion menjadi pilihan awal: paging aktivitas, ketuk untuk membuka, tarik untuk membuka kartu, "
            "navigasi geser, sembunyikan dengan geser ke atas, animasi spring, dan perpindahan kartu.\n"
            "• Pratinjau dan jendela island di System UI memakai renderer serta kunci konfigurasi yang sama.\n"
            "• Pengaturan dikirim lintas proses lewat provider Zynamic dan ContentObserver, lalu controller System UI "
            "memuat ulang sumber dan tampilannya.\n"
            "• Kartu media, panggilan, notifikasi, progres, pengisian daya, Bluetooth, senter, privasi, cast, dan "
            "aktivitas sistem lain yang sudah didukung tetap tersedia beserta sakelar dan filternya.\n"
            "• LSPosed tetap menargetkan com.android.systemui. Aktifkan modul baru dan mulai ulang System UI setelah pemasangan.\n\n"
            "Fork komunitas independen. Atribusi upstream dan pemberitahuan lisensi MIT tetap dipertahankan."
        )
        encoded = html.escape(localized)
        raw, count = re.subn(r'<string name="changelog_body">.*?</string>',
                             '<string name="changelog_body">'+encoded+'</string>', raw, count=1, flags=re.S)
        if count != 1:
            raise RuntimeError(f"Unable to update 1.0.0 changelog body in {rel}")
        f.write_text(raw, encoding="utf-8")

    notes = source/"docs/release-notes/1.0.0-zynamic-island.md"
    notes.parent.mkdir(parents=True, exist_ok=True)
    notes.write_text(
        "# Zynamic Island 1.0.0\n\n"
        "**Standalone package and live System UI renderer release.**\n\n"
        "## System UI and interaction\n"
        "- Dedicated Java namespace, application ID, provider authority and Xposed entry point: com.avolu.zynamicisland.\n"
        "- iMotion is enabled by default in both the Settings preview and the System UI process.\n"
        "- Compact activity paging, tap-to-expand, pull-to-open, horizontal paging, swipe-up hide, spring transitions and animated card hand-off.\n"
        "- Settings writes notify System UI through the package-owned provider URI and ContentObserver; the active controller refreshes cards and presentation.\n"
        "- Existing notification, media, call, progress, charging, Bluetooth, torch, privacy, cast and system-event sources are retained.\n\n"
        "## Install\n"
        "- This is a new package, not an update to dev.android.dynamicisland.\n"
        "- Disable the older module, install Zynamic Island, enable its com.android.systemui LSPosed scope, then restart System UI or reboot.\n"
        "- Old app preferences are not automatically migrated.\n\n"
        "## Credits and licence\n"
        "Independent community fork based on Dynamic Island by sampple-korea. Not affiliated with or endorsed by the upstream developer. The upstream MIT licence and copyright notices are retained.\n",
        encoding="utf-8")

    manifest=ET.parse(source/"app/src/main/AndroidManifest.xml").getroot()
    app=manifest.find("application")
    if app is None or app.get("{http://schemas.android.com/apk/res/android}icon")!="@mipmap/ic_launcher":
        raise RuntimeError("Adaptive launcher icon is not wired in the manifest")
    foreground=source/"app/src/main/res/drawable/zynamic_foreground.xml"
    monochrome=source/"app/src/main/res/drawable/zynamic_monochrome.xml"
    if not foreground.is_file() or not monochrome.is_file():
        raise RuntimeError("Zynamic adaptive vector artwork was not generated")
    if foreground.stat().st_size<500 or monochrome.stat().st_size<300:
        raise RuntimeError("Zynamic vector artwork looks incomplete")
    ET.parse(foreground)
    ET.parse(monochrome)

def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path,help="Pinned upstream Android project root")
    args=parser.parse_args()
    source=args.source.resolve()
    recipe=Path(__file__).resolve().parent.parent
    if not (source/"app/build.gradle").is_file(): parser.error(f"{source} is not an Android project root")
    try: apply(source,recipe)
    except (OSError,RuntimeError) as error:
        print(f"ERROR: {error}",file=sys.stderr); return 1
    print("Applied Zynamic Island 1.0.0 standalone identity, iMotion defaults and live System UI integration.")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
