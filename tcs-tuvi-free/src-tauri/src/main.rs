// Gói desktop siêu nhẹ (Tauri v2) — chỉ mở giao diện PWA trong cửa sổ gốc.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

fn main() {
    tcs_tuvi_free_lib::run()
}
