@'
# Project2_code

Mã nguồn mô phỏng phần tử hữu hạn (**P1** và **P2**) bằng **FreeFEM**, kèm lưới (`.mesh`), script Python trực quan hóa và thư mục kết quả (`Results/`).

## Cấu trúc chính
- `Ex1_Example41_P1_FreeFEM.edp`, `Ex1_Example41_P2_FreeFEM.edp` — Example 1 / 4.1 (P1 & P2)
- `Ex2_Example42_P1_FreeFEM.edp`, `Ex2_Example42_P2_FreeFEM.edp` — Example 2 / 4.2 (P1 & P2)
- `Ex3_Example43_P1_FreeFEM.edp`, `Ex3_Example43_P2_FreeFEM.edp` — Example 3 / 4.3 (P1 & P2)
- `plot_moving_interface_results.py`, `plot_moving_interface_results_P2.py` — Script vẽ/xử lý kết quả
- `mesh/` — Các file lưới `N3`–`N10` và `mesh_summary.csv`
- `Results/` — Kết quả CSV, `.vtu`, `.msh`, `.dat`, `.eps` và ảnh `plots/`, `plots_P2/`

## Cách chạy nhanh
```powershell
FreeFem++ Ex1_Example41_P1_FreeFEM.edp
python plot_moving_interface_results.py
python plot_moving_interface_results_P2.py