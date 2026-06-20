import flet as ft
import sqlite3
from datetime import datetime

# قائمة البلديات
MUNICIPALITIES = [
    "تيسمسيلت", "أولاد بسام", "خميستي", "العيون", "ثنية الحد",
    "سيدي بوتشنت", "لرجام", "ملعب", "سيدي عابد", "تملاحت",
    "برج بونعامة", "بني شعيب", "بني لحسن", "سيدي سليمان",
    "عماري", "معصم", "الأزهرية", "بوقايد", "الأربعاء",
    "برج الأمير عبد القادر", "اليوسفية", "سيدي العنتري"
]

DB_NAME = "supporters_v2.db"

# --- دوال قاعدة البيانات ---
def init_db():
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS supporters (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    municipality TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
    except Exception as e:
        print(f"Error initializing DB: {e}")

def load_data():
    data = []
    try:
        with sqlite3.connect(DB_NAME) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, municipality FROM supporters ORDER BY id DESC")
            rows = cursor.fetchall()
            for row in rows:
                data.append({"id": row["id"], "name": row["name"], "mun": row["municipality"]})
    except Exception as e:
        print(f"Error loading data: {e}")
    return data

def save_data(name, mun):
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO supporters (name, municipality) VALUES (?, ?)", (name, mun))
            conn.commit()
    except Exception as e:
        print(f"Error saving data: {e}")

def delete_voter_from_db(voter_id):
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM supporters WHERE id = ?", (voter_id,))
            conn.commit()
    except Exception as e:
        print(f"Error deleting data: {e}")

# --- دالة التطبيق الرئيسية ---
def main(page: ft.Page):
    page.title = "نظام دعم ساعد ولد قدور"
    page.rtl = True
    page.padding = 0
    page.theme = ft.Theme(color_scheme_seed="#0277BD")
    page.bgcolor = "transparent" # تم إصلاح الخطأ هنا باستخدام النص
    
    init_db()
    current_filter = {"type": "all", "value": None}

    name_field = ft.TextField(
        label="الاسم واللقب (ضروري)", 
        width=350,
        border_radius=10,
        bgcolor="white", # تم إصلاح الخطأ هنا
        content_padding=15,
    )
    
    municipality_dropdown = ft.Dropdown(
        label="البلدية (ضروري)",
        width=350,
        border_radius=10,
        bgcolor="white", # تم إصلاح الخطأ هنا
        options=[ft.dropdown.Option(x) for x in MUNICIPALITIES],
        content_padding=15,
    )

    stats_column = ft.Column(spacing=10, scroll="auto")
    voters_column = ft.Column(spacing=10, scroll="auto")
    
    filter_indicator = ft.Container(
        visible=False,
        bgcolor="#E1F5FE",
        padding=10,
        border_radius=10,
        border=ft.border.all(1, "#0277BD"),
        content=ft.Row([
            ft.Icon("filter_list", color="#0277BD"),
            ft.Text("", color="#01579B", weight="bold", size=15),
            ft.IconButton("clear_rounded", icon_color="#BF360C", on_click=lambda e: reset_filter(e), tooltip="إلغاء التصفية")
        ], alignment="center")
    )

    def show_message(text, success=True):
        page.snack_bar = ft.SnackBar(
            content=ft.Text(text, color="white", weight="bold"), # تم إصلاح الخطأ هنا
            bgcolor="#00796B" if success else "red", # تم إصلاح الخطأ هنا
            duration=4000
        )
        page.snack_bar.open = True
        page.update()

    def reset_filter(e):
        nonlocal current_filter
        current_filter = {"type": "all", "value": None}
        refresh(apply_filter=False)

    def filter_voters_by_municipality(muni_name):
        nonlocal current_filter
        current_filter = {"type": "muni", "value": muni_name}
        refresh(apply_filter=True, filter_val=muni_name)
        show_message(f"جارٍ عرض مؤيدي: {muni_name}")

    def add_voter_handler(e):
        if not name_field.value or not name_field.value.strip():
            show_message("الرجاء إدخال الاسم واللقب", success=False)
            name_field.focus()
            page.update()
            return
        if not municipality_dropdown.value:
            show_message("الرجاء اختيار البلدية", success=False)
            municipality_dropdown.focus()
            page.update()
            return

        try:
            save_data(name_field.value.strip(), municipality_dropdown.value)
            name_field.value = ""
            municipality_dropdown.value = None
            refresh(apply_filter=False) 
            show_message("تم تسجيل المؤيد بنجاح! ✨")
        except Exception as ex:
            show_message(f"خطأ برمجـي أثناء الحفظ: {ex}", success=False)

    def delete_voter_handler(voter_id):
        try:
            delete_voter_from_db(voter_id)
            if current_filter["type"] == "muni":
                refresh(apply_filter=True, filter_val=current_filter["value"])
            else:
                refresh(apply_filter=False)
            show_message("تم حذف السجل نهائياً.")
        except Exception as ex:
            show_message(f"خطأ أثناء الحذف: {ex}", success=False)

    def refresh(apply_filter=False, filter_val=None):
        raw_data = load_data()
        stats_column.controls.clear()
        voters_column.controls.clear()
        
        if apply_filter:
            filter_indicator.content.controls[1].value = f"تم تصفية القائمة لبلدية: {filter_val}"
            filter_indicator.visible = True
        else:
            filter_indicator.visible = False

        total_count_global = len(raw_data)
        
        stats_column.controls.append(
            ft.Container(
                content=ft.Row([
                    ft.Text(f"📊 إجمالي الداعمين الكلي:", size=16, weight="bold", color="#546E7A"),
                    ft.Text(f"{total_count_global}", size=24, weight="bold", color="#1565C0"),
                    ft.Text("مؤيد موثق", size=15, color="#546E7A"),
                ], alignment="center", spacing=5),
                padding=10, border_radius=10, bgcolor="#F1F8E9",
            )
        )

        counts_by_muni = {}
        for item in raw_data:
            mun = item["mun"]
            counts_by_muni[mun] = counts_by_muni.get(mun, 0) + 1

        if total_count_global > 0:
            stats_column.controls.append(ft.Text("إحصائيات البلديات (اضغط للبحث عن الأسماء)", size=14, color="#78909C"))
            sorted_counts = sorted(counts_by_muni.items(), key=lambda item: item[1], reverse=True)
            
            for mun, count in sorted_counts:
                stats_column.controls.append(
                    ft.Container(
                        content=ft.Row([
                            ft.Icon("business_rounded", size=20, color="#29B6F6"),
                            ft.Text(f"{mun}:", size=16, weight="w500", color="#263238", expand=True),
                            ft.Text(f"{count} داعم", size=16, color="#0288D1", weight="bold"),
                            ft.Icon("chevron_left_rounded", color="#90A4AE", size=20),
                        ], alignment="start"),
                        padding=ft.padding.symmetric(12, 15),
                        bgcolor="#FFFFFF",
                        border_radius=10,
                        border=ft.border.all(1, "#ECEFF1"),
                        ink=True, 
                        on_click=lambda e, m=mun: filter_voters_by_municipality(m), 
                        tooltip=f"عرض الداعمين في {mun}"
                    )
                )
        else:
            stats_column.controls.append(ft.Text("قاعدة البيانات فارغة حالياً.", size=16, color="#78909C", text_align="center"))

        voters_to_display = raw_data
        if apply_filter:
            voters_to_display = [d for d in raw_data if d["mun"] == filter_val]

        if not voters_to_display:
            voters_column.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Icon("person_search_rounded", size=40, color="#B0BEC5"),
                        ft.Text("لا يوجد مؤيدين مسجلين في هذه البلدية." if apply_filter else "لا يوجد مؤيدين مسجلين حتى الآن.", size=16, color="#78909C")
                    ], horizontal_alignment="center"),
                    padding=20, width=350, alignment=ft.alignment.center
                )
            )
        else:
            for item in voters_to_display:
                voters_column.controls.append(
                    ft.Container(
                        padding=ft.padding.symmetric(15, 20),
                        border_radius=10,
                        bgcolor="white",
                        border=ft.border.all(1, "#F5F5F5"),
                        content=ft.Row(
                            controls=[
                                ft.Icon("account_circle_rounded", size=30, color="#81D4FA"),
                                ft.Column([
                                    ft.Text(f"{item['name']}", size=16, weight="bold", color="#263238", selectable=True),
                                    ft.Text(f"{item['mun']}", size=14, color="#546E7A"),
                                ], expand=True, spacing=2),
                                ft.IconButton(
                                    icon="delete_forever_rounded",
                                    icon_color="#BF360C",
                                    icon_size=24,
                                    tooltip="حذف نهائي لهذا الداعم",
                                    on_click=lambda e, voter_id=item['id']: delete_voter_handler(voter_id)
                                )
                            ]
                        )
                    )
                )
        page.update()

    def build_solid_panel(title, icon, content_column):
        return ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(icon, size=24, color="#01579B"),
                    ft.Text(title, size=20, weight="bold", color="#01579B"),
                ], alignment="start"),
                ft.Divider(height=10, color="#E1F5FE"),
                ft.Container(content=content_column, padding=ft.padding.only(top=10))
            ]),
            padding=20,
            border_radius=20,
            bgcolor="#FFFFFF",
            width=380,
            # تم استبدال ft.colors.with_opacity باللون بصيغة Hex (#1A000000 هو أسود بشفافية 10%)
            shadow=ft.BoxShadow(spread_radius=1, blur_radius=15, color="#1A000000"),
        )

    add_panel = build_solid_panel(
        "إضافة مؤيد جديد", 
        "person_add", 
        ft.Column([
            name_field, 
            municipality_dropdown, 
            ft.FilledButton(
                "تسجيل المؤيد في النظام ✨", 
                width=350, 
                bgcolor="#0288D1", 
                height=50, 
                on_click=add_voter_handler
            )
        ], horizontal_alignment="center")
    )

    stats_panel = build_solid_panel("📊 الإحصائيات وبحث البلديات", "query_stats", stats_column)
    voters_panel = build_solid_panel("👤 قائمة المؤيدين المعتمدة", "people_alt", voters_column)
    
    app_layout = ft.Column(
        controls=[
            ft.Container(height=30),
            # استخدام أكواد شفافة مباشرة #8001579B (أزرق بشفافية 50%)
            ft.Container(content=ft.Text("نظام دعم مسيرة الأخ ساعد ولد قدور", size=24, weight="bold", color="white", text_align="center"), bgcolor="#8001579B", padding=ft.padding.all(15), border_radius=15, width=380),
            add_panel,
            ft.Divider(height=20, color="transparent"),
            stats_panel,
            ft.Divider(height=10, color="transparent"),
            filter_indicator,
            ft.Divider(height=10, color="transparent"),
            voters_panel,
            ft.Container(height=10),
            # استخدام أكواد شفافة مباشرة #B3263238 (رمادي غامق بشفافية 70%)
            ft.Container(content=ft.Column([ft.Text("تم التطوير من طرف الأستاذ بارد رابح والأستاذ غبال محمد", size=12, color="white", weight="bold"), ft.Text("اللهم ارحم والدي واغفر لهما كما ربياني صغيراً", size=12, color="white", weight="bold")], horizontal_alignment="center"), bgcolor="#B3263238", padding=10, border_radius=10, width=380),
            ft.Container(height=30),
        ],
        horizontal_alignment="center",
        scroll="auto", 
        expand=True
    )

    page.add(
        ft.Stack(
            controls=[
                ft.Image(
                    src="background.png",
                    fit="cover",
                    expand=True,
                    width=page.width, 
                    height=page.height 
                ),
                ft.Container(
                    content=app_layout,
                    expand=True,
                    padding=0
                )
            ],
            expand=True
        )
    )

    refresh(apply_filter=False)
    page.update()

if __name__ == "__main__":
    ft.run(main, assets_dir="assets")