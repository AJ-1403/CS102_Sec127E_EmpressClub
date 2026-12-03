import csv
import os
import unicodedata
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EQUIPMENT_FILE = os.path.join(BASE_DIR, "equipment.csv")
RECORDS_FILE = os.path.join(BASE_DIR, "borrow_records.csv")

EQUIPMENT_FIELDS = ["equipment_id", "name", "category",
                    "total_qty", "available_qty", "status"]
RECORD_FIELDS = ["borrow_id", "borrower_name", "borrower_contact",
                 "equipment_id", "equipment_name", "quantity",
                 "returned_qty", "borrow_datetime", "return_datetime", "status"]

DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"


STATUS_AVAILABLE = "Available"
STATUS_PARTIAL = "Partially Borrowed"
STATUS_OUT = "Out of Stock"
STATUS_BORROWED = "Borrowed"
STATUS_PARTIAL_RETURN = "Partially Returned"
STATUS_RETURNED = "Returned"


def load_csv(filename, fieldnames):
    
    try:
        with open(filename, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None:          
                save_csv(filename, fieldnames, [])
                return []
            missing = [name for name in fieldnames if name not in reader.fieldnames]
            if missing:
                print(f"[คำเตือน] ไฟล์ {os.path.basename(filename)} ไม่มีคอลัมน์: "
                      f"{', '.join(missing)} ข้อมูลอาจไม่ครบ")
            rows = list(reader)
        extra = [name for name in reader.fieldnames if name not in fieldnames]
        if extra:
            
            print(f"[คำเตือน] ไฟล์ {os.path.basename(filename)} มีคอลัมน์ที่โปรแกรมไม่ใช้: "
                  f"{', '.join(str(name) for name in extra)}")
            backup_file(filename)
        return rows
    except FileNotFoundError:
        print(f"[แจ้งเตือน] ไม่พบไฟล์ {os.path.basename(filename)} "
              "ระบบสร้างไฟล์ใหม่ให้แล้ว")
        save_csv(filename, fieldnames, [])
        return []
    except (OSError, csv.Error) as error:
        print(f"[ข้อผิดพลาด] อ่านไฟล์ {os.path.basename(filename)} ไม่ได้: {error}")
        return []


def save_csv(filename, fieldnames, rows):
    
    temp_name = filename + ".tmp"
    try:
        with open(temp_name, "w", encoding="utf-8-sig", newline="") as file:
            
            writer = csv.DictWriter(file, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
        os.replace(temp_name, filename)
        return True
    except (OSError, csv.Error, ValueError) as error:
        
        print(f"[ข้อผิดพลาด] บันทึกไฟล์ {os.path.basename(filename)} ไม่สำเร็จ: {error}")
        try:
            os.remove(temp_name)
        except OSError:
            pass
        return False


def read_file_bytes(filename):
    
    try:
        with open(filename, "rb") as file:
            return file.read()
    except OSError:
        return None


def write_file_bytes(filename, data):
    
    temp_name = filename + ".tmp"
    try:
        with open(temp_name, "wb") as file:
            file.write(data)
        os.replace(temp_name, filename)
        return True
    except OSError as error:
        print(f"[ข้อผิดพลาด] เขียนไฟล์ {os.path.basename(filename)} ไม่สำเร็จ: {error}")
        try:
            os.remove(temp_name)
        except OSError:
            pass
        return False


def backup_file(filename):
    
    data = read_file_bytes(filename)
    if data is None:
        return None
    name, extension = os.path.splitext(filename)
    backup_name = f"{name}_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}{extension}"
    if write_file_bytes(backup_name, data):
        print(f"[แจ้งเตือน] สำรองไฟล์เดิมไว้ที่ {os.path.basename(backup_name)}")
        return backup_name
    return None


def load_equipment():
    
    equipment_list = []
    seen_ids = set()
    skipped = 0
    for row in load_csv(EQUIPMENT_FILE, EQUIPMENT_FIELDS):
        try:
            if None in row:                      
                raise ValueError("จำนวนค่าเกินคอลัมน์")
            total = int(row["total_qty"])
            available = int(row["available_qty"])
            equipment_id = row["equipment_id"].strip().upper()
            if not equipment_id or total < 0 or not 0 <= available <= total:
                raise ValueError("ค่าไม่อยู่ในช่วงที่ถูกต้อง")
            if equipment_id in seen_ids:
                raise ValueError("รหัสอุปกรณ์ซ้ำ")
        except (ValueError, KeyError, TypeError, AttributeError):
            print(f"[คำเตือน] ข้ามข้อมูลอุปกรณ์ที่ไม่ถูกต้อง: {row}")
            skipped += 1
            continue
        seen_ids.add(equipment_id)
        equipment_list.append({
            "equipment_id": equipment_id,
            "name": (row.get("name") or "").strip(),
            "category": (row.get("category") or "").strip(),
            "total_qty": total,
            "available_qty": available,
            "status": get_equipment_status(total, available),
        })
    if skipped:
        backup_file(EQUIPMENT_FILE)
    return equipment_list


def load_records():
    
    records = []
    seen_ids = set()
    skipped = 0
    for row in load_csv(RECORDS_FILE, RECORD_FIELDS):
        try:
            if None in row:                        
                raise ValueError("จำนวนค่าเกินคอลัมน์")
            row["quantity"] = int(row["quantity"])
            row["returned_qty"] = int(row["returned_qty"])
            borrow_id = row["borrow_id"].strip().upper()
            if not borrow_id or row["quantity"] < 1 or not 0 <= row["returned_qty"] <= row["quantity"]:
                raise ValueError("ค่าไม่อยู่ในช่วงที่ถูกต้อง")
            if borrow_id in seen_ids:
                raise ValueError("Borrow ID ซ้ำ")
        except (ValueError, KeyError, TypeError, AttributeError):
            print(f"[คำเตือน] ข้ามรายการยืมที่ไม่ถูกต้อง: {row}")
            skipped += 1
            continue
        seen_ids.add(borrow_id)
        row["borrow_id"] = borrow_id
        for field in RECORD_FIELDS:            
            if row.get(field) is None:
                row[field] = ""
        row["status"] = get_record_status(row["quantity"], row["returned_qty"])
        records.append(row)
    if skipped:
        backup_file(RECORDS_FILE)
    return records


def save_all(equipment_list, records):
    old_equipment = read_file_bytes(EQUIPMENT_FILE)
    if not save_csv(EQUIPMENT_FILE, EQUIPMENT_FIELDS, equipment_list):
        return False
    if not save_csv(RECORDS_FILE, RECORD_FIELDS, records):
        if old_equipment is not None:
            write_file_bytes(EQUIPMENT_FILE, old_equipment)
        return False
    return True


def take_snapshot(equipment_list, records):
    return [dict(item) for item in equipment_list], [dict(record) for record in records]


def save_or_rollback(equipment_list, records, snapshot):
    if save_all(equipment_list, records):
        return True
    equipment_list[:] = snapshot[0]
    records[:] = snapshot[1]
    print("  ! บันทึกไฟล์ไม่สำเร็จ จึงยกเลิกรายการนี้ ข้อมูลยังเหมือนก่อนทำรายการ")
    return False


def input_text(prompt, allow_blank=False):

    while True:
        text = input(prompt).strip()
        if text and text[0] in "=+-@":
            print("  ! ห้ามขึ้นต้นด้วย = + - หรือ @ (Excel อาจตีความเป็นสูตร)")
        elif text or allow_blank:
            return text
        else:
            print("  ! ห้ามเว้นว่าง กรุณากรอกข้อมูล")


def input_contact(prompt):
    while True:
        text = input_text(prompt).replace("-", "").replace(" ", "")
        if text.isascii() and text.isdigit() and 9 <= len(text) <= 10:
            return text
        print("  ! กรุณากรอกตัวเลข 9-10 หลัก เช่น 6500000001 หรือ 0812345678")


def input_int(prompt, min_value, max_value=None, allow_blank=False):
    while True:
        text = input(prompt).strip()
        if text == "" and allow_blank:
            return None
        try:
            number = int(text)
        except ValueError:
            print("  ! กรุณากรอกเป็นตัวเลขจำนวนเต็มเท่านั้น")
            continue
        if number < min_value:
            print(f"  ! ต้องมีค่าอย่างน้อย {min_value}")
        elif max_value is not None and number > max_value:
            print(f"  ! ต้องมีค่าไม่เกิน {max_value}")
        else:
            return number


def confirm(prompt):
    while True:
        answer = input(prompt + " (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("  ! กรุณาตอบ y หรือ n")


def get_equipment_status(total_qty, available_qty):
    if available_qty == 0:
        return STATUS_OUT
    if available_qty < total_qty:
        return STATUS_PARTIAL
    return STATUS_AVAILABLE


def get_record_status(quantity, returned_qty):
    if returned_qty == quantity:
        return STATUS_RETURNED
    if returned_qty == 0:
        return STATUS_BORROWED
    return STATUS_PARTIAL_RETURN


def find_by_id(items, key, item_id):
    item_id = item_id.strip().upper()
    for item in items:
        if item[key] == item_id:
            return item
    return None


def generate_id(items, key, prefix, digits):
    max_number = 0
    for item in items:
        code = item[key]
        if code.startswith(prefix) and code[len(prefix):].isdigit():
            max_number = max(max_number, int(code[len(prefix):]))
    return prefix + str(max_number + 1).zfill(digits)


def fit(text, width):
    text = str(text)
    width -= 1                                   
    result = ""
    used = 0
    for char in text:
        char_width = 0 if unicodedata.category(char) == "Mn" else 1
        if used + char_width > width:
            break
        result += char
        used += char_width
    return result + " " * (width - used + 1)


def show_equipment_table(equipment_list):

    if not equipment_list:
        print("  (ไม่มีข้อมูลอุปกรณ์)")
        return
    line = "-" * 78
    print(line)
    print(fit("ID", 7) + fit("ชื่ออุปกรณ์", 24) + fit("หมวดหมู่", 14)
          + fit("ทั้งหมด", 8) + fit("คงเหลือ", 8) + "สถานะ")
    print(line)
    for item in equipment_list:
        print(fit(item["equipment_id"], 7) + fit(item["name"], 24)
              + fit(item["category"], 14) + fit(item["total_qty"], 8)
              + fit(item["available_qty"], 8) + item["status"])
    print(line)


def show_records_table(records):
    
    if not records:
        print("  (ไม่มีรายการ)")
        return
    line = "-" * 118
    print(line)
    print(fit("Borrow ID", 10) + fit("ผู้ยืม", 16) + fit("อุปกรณ์", 24)
          + fit("ยืม", 5) + fit("คืน", 5) + fit("วันเวลายืม", 20)
          + fit("วันเวลาคืน (ล่าสุด)", 20) + "สถานะ")
    print(line)
    for record in records:
        print(fit(record["borrow_id"], 10) + fit(record["borrower_name"], 16)
              + fit(record["equipment_id"] + " " + record["equipment_name"], 24)
              + fit(record["quantity"], 5) + fit(record["returned_qty"], 5)
              + fit(record["borrow_datetime"], 20)
              + fit(record["return_datetime"] or "-", 20) + record["status"])
    print(line)


def now_text():
    
    return datetime.now().strftime(DATETIME_FORMAT)


def add_equipment(equipment_list, records):
    
    print("\n--- เพิ่มอุปกรณ์ใหม่ ---")
    name = input_text("ชื่ออุปกรณ์: ")
    for item in equipment_list:
        if item["name"].lower() == name.lower():
            print(f"  ! มีอุปกรณ์ชื่อนี้แล้ว (รหัส {item['equipment_id']}) "
                  "ถ้าต้องการเพิ่มจำนวนให้ใช้เมนูแก้ไข")
            return
    category = input_text("หมวดหมู่: ")
    total = input_int("จำนวนทั้งหมด: ", 1)

    snapshot = take_snapshot(equipment_list, records)
    new_item = {
        "equipment_id": generate_id(equipment_list + records, "equipment_id", "EQ", 3),
        "name": name,
        "category": category,
        "total_qty": total,
        "available_qty": total,
        "status": get_equipment_status(total, total),
    }
    equipment_list.append(new_item)
    if save_or_rollback(equipment_list, records, snapshot):
        print(f"เพิ่มอุปกรณ์สำเร็จ รหัส {new_item['equipment_id']}")


def search_equipment(equipment_list):
    print("\n--- ค้นหาอุปกรณ์ ---")
    keyword = input_text("พิมพ์รหัสหรือชื่ออุปกรณ์: ").lower()
    results = []
    for item in equipment_list:
        if (item["equipment_id"].lower() == keyword
                or keyword in item["name"].lower()
                or keyword in item["category"].lower()):
            results.append(item)
    print(f"พบ {len(results)} รายการ")
    show_equipment_table(results)


def edit_equipment(equipment_list, records):
    print("\n--- แก้ไขข้อมูลอุปกรณ์ ---")
    item = find_by_id(equipment_list, "equipment_id", input_text("รหัสอุปกรณ์: "))
    if item is None:
        print("  ! ไม่พบรหัสอุปกรณ์นี้")
        return
    show_equipment_table([item])
    print("(กด Enter เพื่อใช้ค่าเดิม)")
    borrowed = item["total_qty"] - item["available_qty"]

    name = input_text(f"ชื่อใหม่ [{item['name']}]: ", allow_blank=True)
    category = input_text(f"หมวดหมู่ใหม่ [{item['category']}]: ", allow_blank=True)
    total = input_int(f"จำนวนทั้งหมดใหม่ [{item['total_qty']}] "
                      f"(ต้องไม่น้อยกว่า {max(borrowed, 1)} ที่ถูกยืมอยู่/ขั้นต่ำ): ",
                      max(borrowed, 1), allow_blank=True)

    if name:
        for other in equipment_list:
            if other is not item and other["name"].lower() == name.lower():
                print(f"  ! ชื่อนี้ซ้ำกับอุปกรณ์รหัส {other['equipment_id']} "
                      "ยกเลิกการแก้ไข")
                return
    snapshot = take_snapshot(equipment_list, records)
    if name:
        item["name"] = name
    if category:
        item["category"] = category
    if total is not None:
        item["total_qty"] = total
        item["available_qty"] = total - borrowed
    item["status"] = get_equipment_status(item["total_qty"], item["available_qty"])

    if save_or_rollback(equipment_list, records, snapshot):
        print("แก้ไขข้อมูลสำเร็จ")
        show_equipment_table([item])


def delete_equipment(equipment_list, records):
    """ลบอุปกรณ์ ทำได้เฉพาะเมื่อไม่มีชิ้นใดถูกยืมค้างอยู่ และต้องยืนยันก่อน"""
    print("\n--- ลบอุปกรณ์ ---")
    item = find_by_id(equipment_list, "equipment_id", input_text("รหัสอุปกรณ์: "))
    if item is None:
        print("  ! ไม่พบรหัสอุปกรณ์นี้")
        return
    if item["available_qty"] < item["total_qty"]:
        print("  ! ลบไม่ได้ เพราะยังมีอุปกรณ์นี้ถูกยืมอยู่ "
              f"{item['total_qty'] - item['available_qty']} ชิ้น")
        return
    show_equipment_table([item])
    if confirm("ยืนยันการลบอุปกรณ์นี้"):
        snapshot = take_snapshot(equipment_list, records)
        equipment_list.remove(item)
        if save_or_rollback(equipment_list, records, snapshot):
            print("ลบอุปกรณ์สำเร็จ (ประวัติการยืมเดิมยังเก็บไว้)")
    else:
        print("ยกเลิกการลบ")


def show_stock_summary(equipment_list):
    """แสดงจำนวนอุปกรณ์ทั้งหมด จำนวนคงเหลือ และจำนวนที่ถูกยืมของแต่ละรายการ"""
    print("\n--- ตรวจสอบจำนวนอุปกรณ์ ---")
    show_equipment_table(equipment_list)
    total = sum(item["total_qty"] for item in equipment_list)
    available = sum(item["available_qty"] for item in equipment_list)
    print(f"รวมทั้งหมด {total} ชิ้น | คงเหลือ {available} ชิ้น | "
          f"ถูกยืม {total - available} ชิ้น")



def borrow_equipment(equipment_list, records):
    print("\n--- ยืมอุปกรณ์ ---")
    available_items = [item for item in equipment_list if item["available_qty"] > 0]
    if not available_items:
        print("  ! ขณะนี้ไม่มีอุปกรณ์ที่พร้อมให้ยืม")
        return
    show_equipment_table(available_items)

    item = find_by_id(equipment_list, "equipment_id",
                      input_text("รหัสอุปกรณ์ที่ต้องการยืม: "))
    if item is None:
        print("  ! ไม่พบรหัสอุปกรณ์นี้ ยกเลิกการยืม")
        return
    if item["available_qty"] == 0:
        print("  ! อุปกรณ์นี้ถูกยืมหมดแล้ว ยกเลิกการยืม")
        return

    borrower_name = input_text("ชื่อผู้ยืม: ")
    borrower_contact = input_contact("รหัสนักศึกษาหรือเบอร์โทรผู้ยืม: ")
    quantity = input_int(f"จำนวนที่ต้องการยืม (คงเหลือ {item['available_qty']}): ",
                         1, item["available_qty"])

    snapshot = take_snapshot(equipment_list, records)
    record = {
        "borrow_id": generate_id(records, "borrow_id", "BR", 4),
        "borrower_name": borrower_name,
        "borrower_contact": borrower_contact,
        "equipment_id": item["equipment_id"],
        "equipment_name": item["name"],
        "quantity": quantity,
        "returned_qty": 0,
        "borrow_datetime": now_text(),
        "return_datetime": "",
        "status": STATUS_BORROWED,
    }
    item["available_qty"] -= quantity
    item["status"] = get_equipment_status(item["total_qty"], item["available_qty"])
    records.append(record)

    if save_or_rollback(equipment_list, records, snapshot):
        print(f"บันทึกการยืมสำเร็จ Borrow ID: {record['borrow_id']} "
              f"เวลา {record['borrow_datetime']}")


def return_equipment(equipment_list, records):
    print("\n--- คืนอุปกรณ์ ---")
    record = find_by_id(records, "borrow_id", input_text("Borrow ID: "))
    if record is None:
        print("  ! ไม่พบรายการยืมนี้")
        return
    if record["status"] == STATUS_RETURNED:
        print(f"  ! รายการนี้คืนครบแล้วเมื่อ {record['return_datetime']} "
              "ไม่สามารถคืนซ้ำได้")
        return
    show_records_table([record])

    remaining = record["quantity"] - record["returned_qty"]
    return_qty = input_int(f"จำนวนที่คืน (ค้างคืน {remaining}): ", 1, remaining)

    snapshot = take_snapshot(equipment_list, records)
    record["returned_qty"] += return_qty
    record["return_datetime"] = now_text()
    if record["returned_qty"] == record["quantity"]:
        record["status"] = STATUS_RETURNED
    else:
        record["status"] = STATUS_PARTIAL_RETURN

    item = find_by_id(equipment_list, "equipment_id", record["equipment_id"])
    if item is not None:
        item["available_qty"] += return_qty
        item["status"] = get_equipment_status(item["total_qty"], item["available_qty"])
    else:
        print("  ! ไม่พบอุปกรณ์นี้ในคลังแล้ว (อาจถูกลบ) จึงบันทึกเฉพาะประวัติการคืน")

    if save_or_rollback(equipment_list, records, snapshot):
        print(f"บันทึกการคืนสำเร็จ สถานะ: {record['status']} "
              f"(คืนแล้ว {record['returned_qty']}/{record['quantity']})")


def search_records(records):
    keyword = input_text("พิมพ์ Borrow ID หรือชื่อผู้ยืม: ").lower()
    results = [record for record in records
               if record["borrow_id"].lower() == keyword
               or keyword in record["borrower_name"].lower()]
    print(f"พบ {len(results)} รายการ")
    show_records_table(results)


def get_summary(equipment_list, records):
    total_items = sum(item["total_qty"] for item in equipment_list)
    available_items = sum(item["available_qty"] for item in equipment_list)
    returned = [r for r in records if r["status"] == STATUS_RETURNED]
    return {
        "equipment_types": len(equipment_list),
        "total_items": total_items,
        "available_items": available_items,
        "borrowed_items": total_items - available_items,
        "total_records": len(records),
        "not_returned": len(records) - len(returned),
        "returned": len(returned),
    }


def show_summary(equipment_list, records):
    summary = get_summary(equipment_list, records)
    rows = [
        ("จำนวนชนิดอุปกรณ์", summary["equipment_types"], "รายการ"),
        ("จำนวนอุปกรณ์ทั้งหมด", summary["total_items"], "ชิ้น"),
        ("จำนวนอุปกรณ์ที่กำลังถูกยืม", summary["borrowed_items"], "ชิ้น"),
        ("จำนวนอุปกรณ์ที่พร้อมใช้งาน", summary["available_items"], "ชิ้น"),
        ("จำนวนรายการยืมทั้งหมด", summary["total_records"], "รายการ"),
        ("จำนวนรายการที่ยังไม่คืน (ครบ)", summary["not_returned"], "รายการ"),
        ("จำนวนรายการที่คืนเรียบร้อยแล้ว", summary["returned"], "รายการ"),
    ]
    print("\n========== สรุปข้อมูลการใช้งาน ==========")
    for label, value, unit in rows:       # rows เป็น list ของ tuple (ชื่อ, ค่า, หน่วย)
        print(f"{fit(label, 32)}: {value} {unit}")
    print("=" * 42)


def equipment_menu(equipment_list, records):
    while True:
        print("\n----- จัดการอุปกรณ์ -----")
        print("1. แสดงอุปกรณ์ทั้งหมด")
        print("2. เพิ่มอุปกรณ์")
        print("3. ค้นหาอุปกรณ์")
        print("4. แก้ไขอุปกรณ์")
        print("5. ลบอุปกรณ์")
        print("6. ตรวจสอบจำนวนทั้งหมด/คงเหลือ")
        print("0. กลับเมนูหลัก")
        choice = input("เลือกเมนู: ").strip()
        if choice == "1":
            show_equipment_table(equipment_list)
        elif choice == "2":
            add_equipment(equipment_list, records)
        elif choice == "3":
            search_equipment(equipment_list)
        elif choice == "4":
            edit_equipment(equipment_list, records)
        elif choice == "5":
            delete_equipment(equipment_list, records)
        elif choice == "6":
            show_stock_summary(equipment_list)
        elif choice == "0":
            return
        else:
            print("  ! ไม่มีเมนูนี้ กรุณาเลือก 0-6")


def records_menu(records):

    while True:
        print("\n----- ประวัติการยืม-คืน -----")
        print("1. แสดงประวัติทั้งหมด")
        print("2. แสดงรายการที่ยังไม่คืน")
        print("3. ค้นหาด้วยชื่อผู้ยืมหรือ Borrow ID")
        print("0. กลับเมนูหลัก")
        choice = input("เลือกเมนู: ").strip()
        if choice == "1":
            show_records_table(records)
        elif choice == "2":
            show_records_table([r for r in records if r["status"] != STATUS_RETURNED])
        elif choice == "3":
            search_records(records)
        elif choice == "0":
            return
        else:
            print("  ! ไม่มีเมนูนี้ กรุณาเลือก 0-3")


def main():
    print("=" * 50)
    print("  Club Equipment Loans")
    print("  โปรแกรมจัดการยืม-คืนอุปกรณ์ชมรมนักศึกษา")
    print("=" * 50)
    equipment_list = load_equipment()
    records = load_records()
    print(f"โหลดข้อมูลอุปกรณ์ {len(equipment_list)} รายการ "
          f"และประวัติการยืม {len(records)} รายการ")

    while True:
        print("\n========== เมนูหลัก ==========")
        print("1. จัดการอุปกรณ์")
        print("2. ยืมอุปกรณ์")
        print("3. คืนอุปกรณ์")
        print("4. ประวัติการยืม-คืน")
        print("5. สรุปข้อมูลการใช้งาน")
        print("0. ออกจากโปรแกรม")
        choice = input("เลือกเมนู: ").strip()
        if choice == "1":
            equipment_menu(equipment_list, records)
        elif choice == "2":
            borrow_equipment(equipment_list, records)
        elif choice == "3":
            return_equipment(equipment_list, records)
        elif choice == "4":
            records_menu(records)
        elif choice == "5":
            show_summary(equipment_list, records)
        elif choice == "0":
            print("ข้อมูลถูกบันทึกไว้แล้ว ขอบคุณที่ใช้งาน")
            break
        else:
            print("  ! ไม่มีเมนูนี้ กรุณาเลือก 0-5")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nออกจากโปรแกรม (ข้อมูลที่บันทึกแล้วไม่สูญหาย)")
