# Club Equipment Loans - โปรแกรมจัดการยืม-คืนอุปกรณ์ชมรมนักศึกษา
# CS102 Mini Project

from datetime import datetime

EQUIPMENT_FILE = "equipment.csv"
RECORDS_FILE = "borrow_records.csv"

# โครงสร้างข้อมูล (list ซ้อน list)
# อุปกรณ์ 1 ชิ้น   = [equipment_id, name, category, total_qty, available_qty]
# รายการยืม 1 รายการ = [borrow_id, borrower_name, contact, equipment_id,
#                      quantity, returned_qty, borrow_date, return_date, status]


# ---------- ส่วนอ่าน/บันทึกไฟล์ ----------

def load_equipment():
    """อ่านข้อมูลอุปกรณ์จากไฟล์ แล้วคืนค่าเป็น list"""
    equipment_list = []
    try:
        with open(EQUIPMENT_FILE, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except FileNotFoundError:
        print(f"ไม่พบไฟล์ {EQUIPMENT_FILE} จะเริ่มต้นด้วยข้อมูลว่าง")
        return equipment_list

    for line in lines[1:]:                      # ข้ามบรรทัดแรก (หัวตาราง)
        data = line.strip().split(",")
        if len(data) != 5:
            continue                            # ข้ามบรรทัดว่างหรือจำนวนคอลัมน์ไม่ครบ
        try:
            total = int(data[3])
            available = int(data[4])
        except ValueError:
            print(f"ข้ามข้อมูลที่ผิดรูปแบบ: {line.strip()}")
            continue
        equipment_list.append([data[0], data[1], data[2], total, available])
    return equipment_list


def save_equipment(equipment_list):
    """บันทึกข้อมูลอุปกรณ์ทั้งหมดลงไฟล์"""
    with open(EQUIPMENT_FILE, "w", encoding="utf-8") as file:
        file.write("equipment_id,name,category,total_qty,available_qty\n")
        for item in equipment_list:
            file.write(f"{item[0]},{item[1]},{item[2]},{item[3]},{item[4]}\n")


def load_records():
    """อ่านประวัติการยืม-คืนจากไฟล์ แล้วคืนค่าเป็น list"""
    records = []
    try:
        with open(RECORDS_FILE, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except FileNotFoundError:
        print(f"ไม่พบไฟล์ {RECORDS_FILE} จะเริ่มต้นด้วยข้อมูลว่าง")
        return records

    for line in lines[1:]:
        data = line.strip().split(",")
        if len(data) != 9:
            continue
        try:
            data[4] = int(data[4])              # จำนวนที่ยืม
            data[5] = int(data[5])              # จำนวนที่คืนแล้ว
        except ValueError:
            print(f"ข้ามข้อมูลที่ผิดรูปแบบ: {line.strip()}")
            continue
        records.append(data)
    return records


def save_records(records):
    """บันทึกประวัติการยืม-คืนทั้งหมดลงไฟล์"""
    with open(RECORDS_FILE, "w", encoding="utf-8") as file:
        file.write("borrow_id,borrower_name,contact,equipment_id,"
                   "quantity,returned_qty,borrow_date,return_date,status\n")
        for r in records:
            file.write(f"{r[0]},{r[1]},{r[2]},{r[3]},{r[4]},{r[5]},{r[6]},{r[7]},{r[8]}\n")


# ---------- ส่วนรับและตรวจสอบข้อมูล ----------

def input_text(prompt):
    """รับข้อความที่ไม่ว่าง และไม่มีเครื่องหมาย , (เพราะจะทำให้ไฟล์ CSV เพี้ยน)"""
    while True:
        text = input(prompt).strip()
        if text == "":
            print("  ! ห้ามเว้นว่าง")
        elif "," in text:
            print("  ! ห้ามใส่เครื่องหมาย ,")
        else:
            return text


def input_number(prompt, min_value, max_value):
    """รับตัวเลขจำนวนเต็มที่อยู่ระหว่าง min_value ถึง max_value"""
    while True:
        try:
            number = int(input(prompt))
        except ValueError:
            print("  ! กรุณากรอกเป็นตัวเลขจำนวนเต็ม")
            continue
        if number < min_value or number > max_value:
            print(f"  ! กรุณากรอกตัวเลขระหว่าง {min_value} ถึง {max_value}")
        else:
            return number


# ---------- ฟังก์ชันช่วย ----------

def find_equipment(equipment_list, equipment_id):
    """ค้นหาอุปกรณ์จากรหัส ถ้าไม่พบคืนค่า None"""
    for item in equipment_list:
        if item[0] == equipment_id.upper():
            return item
    return None


def next_id(items, prefix, index):
    """สร้างรหัสใหม่ต่อจากเลขที่มากที่สุด เช่น EQ006 -> EQ007
    index คือตำแหน่งของรหัสใน list แต่ละแถว"""
    biggest = 0
    for item in items:
        number = item[index][len(prefix):]
        if number.isdigit() and int(number) > biggest:
            biggest = int(number)
    return f"{prefix}{biggest + 1:03d}"


def get_status(item):
    """คืนค่าสถานะของอุปกรณ์จากจำนวนคงเหลือ"""
    if item[4] == 0:
        return "Out of Stock"
    elif item[4] < item[3]:
        return "Partially Borrowed"
    else:
        return "Available"


# ---------- ส่วนแสดงผล ----------

def show_equipment(equipment_list):
    """แสดงตารางอุปกรณ์"""
    if len(equipment_list) == 0:
        print("  (ไม่มีข้อมูลอุปกรณ์)")
        return
    print("-" * 72)
    print(f"{'ID':<7}{'Name':<22}{'Category':<13}{'Total':>6}{'Left':>6}  Status")
    print("-" * 72)
    for item in equipment_list:
        print(f"{item[0]:<7}{item[1]:<22}{item[2]:<13}{item[3]:>6}{item[4]:>6}  {get_status(item)}")
    print("-" * 72)


def show_records(records, only_not_returned):
    """แสดงประวัติการยืม ถ้า only_not_returned เป็น True จะแสดงเฉพาะรายการที่ยังไม่คืน"""
    print("-" * 100)
    print(f"{'ID':<7}{'Borrower':<18}{'Equip':<7}{'Qty':>4}{'Back':>5}  "
          f"{'Borrow date':<17}{'Last return':<17}Status")
    print("-" * 100)
    count = 0
    for r in records:
        if only_not_returned and r[8] == "Returned":
            continue
        print(f"{r[0]:<7}{r[1]:<18}{r[3]:<7}{r[4]:>4}{r[5]:>5}  {r[6]:<17}{r[7]:<17}{r[8]}")
        count += 1
    print("-" * 100)
    print(f"ทั้งหมด {count} รายการ")


# ---------- ฟังก์ชันหลักของระบบ ----------

def add_equipment(equipment_list, records):
    """เพิ่มอุปกรณ์ใหม่ แล้วบันทึกลงไฟล์"""
    print("\n--- เพิ่มอุปกรณ์ใหม่ ---")
    name = input_text("ชื่ออุปกรณ์: ")
    for item in equipment_list:
        if item[1].lower() == name.lower():
            print(f"  ! มีอุปกรณ์ชื่อนี้แล้ว (รหัส {item[0]})")
            return
    category = input_text("หมวดหมู่: ")
    total = input_number("จำนวนทั้งหมด: ", 1, 1000)

    # ดูรหัสจากประวัติการยืมด้วย เพื่อไม่ให้รหัสซ้ำกับอุปกรณ์ที่เคยถูกลบไปแล้ว
    new_id = max(next_id(equipment_list, "EQ", 0), next_id(records, "EQ", 3))
    new_item = [new_id, name, category, total, total]
    equipment_list.append(new_item)
    save_equipment(equipment_list)
    print(f"เพิ่มอุปกรณ์สำเร็จ รหัส {new_item[0]}")


def search_equipment(equipment_list):
    """ค้นหาอุปกรณ์จากรหัส ชื่อ หรือหมวดหมู่"""
    print("\n--- ค้นหาอุปกรณ์ ---")
    keyword = input_text("พิมพ์รหัส ชื่อ หรือหมวดหมู่: ").lower()
    results = []
    for item in equipment_list:
        if keyword == item[0].lower() or keyword in item[1].lower() or keyword in item[2].lower():
            results.append(item)
    print(f"พบ {len(results)} รายการ")
    show_equipment(results)


def delete_equipment(equipment_list):
    """ลบอุปกรณ์ ทำได้เมื่อไม่มีชิ้นไหนถูกยืมอยู่ และต้องยืนยันก่อนลบ"""
    print("\n--- ลบอุปกรณ์ ---")
    if len(equipment_list) == 0:
        print("  (ไม่มีข้อมูลอุปกรณ์)")
        return
    show_equipment(equipment_list)
    item = find_equipment(equipment_list, input_text("รหัสอุปกรณ์ที่ต้องการลบ: "))
    if item is None:
        print("  ! ไม่พบรหัสอุปกรณ์นี้")
        return
    if item[4] < item[3]:
        print(f"  ! ลบไม่ได้ เพราะยังถูกยืมอยู่ {item[3] - item[4]} ชิ้น")
        return

    show_equipment([item])
    while True:
        answer = input("ยืนยันการลบ (y/n): ").strip().lower()
        if answer == "y":
            equipment_list.remove(item)
            save_equipment(equipment_list)
            print("ลบอุปกรณ์สำเร็จ ")
            return
        elif answer == "n":
            print("ยกเลิกการลบ")
            return
        else:
            print("  ! กรุณาตอบ y หรือ n")


def borrow_equipment(equipment_list, records):
    """บันทึกการยืมอุปกรณ์ ลดจำนวนคงเหลือ และบันทึกลงไฟล์"""
    print("\n--- ยืมอุปกรณ์ ---")
    show_equipment(equipment_list)
    item = find_equipment(equipment_list, input_text("รหัสอุปกรณ์ที่ต้องการยืม: "))
    if item is None:
        print("  ! ไม่พบรหัสอุปกรณ์นี้")
        return
    if item[4] == 0:
        print("  ! อุปกรณ์นี้ถูกยืมหมดแล้ว")
        return

    name = input_text("ชื่อผู้ยืม: ")
    while True:
        contact = input_text("รหัสนักศึกษาหรือเบอร์โทร: ")
        if contact.isdigit() and 9 <= len(contact) <= 10:
            break
        print("  ! กรุณากรอกตัวเลข 9-10 หลัก")
    quantity = input_number(f"จำนวนที่ยืม (คงเหลือ {item[4]}): ", 1, item[4])

    borrow_id = next_id(records, "BR", 0)
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    records.append([borrow_id, name, contact, item[0], quantity, 0, now, "-", "Borrowed"])
    item[4] = item[4] - quantity

    save_equipment(equipment_list)
    save_records(records)
    print(f"ยืมสำเร็จ Borrow ID: {borrow_id}")


def return_equipment(equipment_list, records):
    """บันทึกการคืนอุปกรณ์ เพิ่มจำนวนคงเหลือ และบันทึกลงไฟล์"""
    print("\n--- คืนอุปกรณ์ ---")
    has_unreturned = False
    for r in records:
        if r[8] != "Returned":
            has_unreturned = True
    if not has_unreturned:
        print("  ไม่มีรายการที่ต้องคืน")
        return
    print("รายการที่ยังคืนไม่ครบ:")
    show_records(records, True)
    borrow_id = input_text("Borrow ID ที่ต้องการคืน: ").upper()

    record = None
    for r in records:
        if r[0] == borrow_id:
            record = r
    if record is None:
        print("  ! ไม่พบรายการยืมนี้")
        return
    if record[8] == "Returned":
        print(f"  ! รายการนี้คืนครบแล้วเมื่อ {record[7]}")
        return

    remaining = record[4] - record[5]           # จำนวนที่ยังค้างคืน
    equipment_name = "(อุปกรณ์ถูกลบแล้ว)"
    item = find_equipment(equipment_list, record[3])
    if item is not None:
        equipment_name = item[1]
    print(f"\nผู้ยืม    : {record[1]} (ติดต่อ {record[2]})")
    print(f"อุปกรณ์   : {record[3]} {equipment_name}")
    print(f"วันที่ยืม  : {record[6]}")
    print(f"ยืม {record[4]} ชิ้น | คืนแล้ว {record[5]} ชิ้น | ค้างคืน {remaining} ชิ้น")
    return_qty = input_number(f"จำนวนที่คืนครั้งนี้ (ค้างคืน {remaining}): ", 1, remaining)

    record[5] = record[5] + return_qty
    record[7] = datetime.now().strftime("%Y-%m-%d %H:%M")
    if record[5] == record[4]:
        record[8] = "Returned"
    else:
        record[8] = "Partially Returned"

    if item is not None:
        item[4] = item[4] + return_qty

    save_equipment(equipment_list)
    save_records(records)
    print(f"คืนสำเร็จ {return_qty} ชิ้น (คืนแล้ว {record[5]}/{record[4]}) สถานะ: {record[8]}")


def show_summary(equipment_list, records):
    """สรุปจำนวนอุปกรณ์และจำนวนรายการยืม"""
    total = 0
    available = 0
    for item in equipment_list:
        total += item[3]
        available += item[4]

    not_returned = 0
    for r in records:
        if r[8] != "Returned":                  # รวมรายการที่คืนยังไม่ครบด้วย
            not_returned += 1

    print("\n========== สรุปข้อมูล ==========")
    print(f"จำนวนชนิดอุปกรณ์        : {len(equipment_list)} รายการ")
    print(f"จำนวนอุปกรณ์ทั้งหมด      : {total} ชิ้น")
    print(f"กำลังถูกยืม              : {total - available} ชิ้น")
    print(f"พร้อมให้ยืม              : {available} ชิ้น")
    print(f"รายการยืมทั้งหมด         : {len(records)} รายการ")
    print(f"รายการที่ยังคืนไม่ครบ      : {not_returned} รายการ")
    print("=" * 32)


def main():
    equipment_list = load_equipment()
    records = load_records()
    print("=" * 45)
    print("  Club Equipment Loans")
    print("  โปรแกรมจัดการยืม-คืนอุปกรณ์ชมรม")
    print("=" * 45)

    while True:
        print("\n========== เมนูหลัก ==========")
        print("1. แสดงอุปกรณ์ทั้งหมด")
        print("2. เพิ่มอุปกรณ์")
        print("3. ค้นหาอุปกรณ์")
        print("4. ลบอุปกรณ์")
        print("5. ยืมอุปกรณ์")
        print("6. คืนอุปกรณ์")
        print("7. ประวัติการยืมทั้งหมด")
        print("8. รายการที่ยังคืนไม่ครบ")
        print("9. สรุปข้อมูล")
        print("0. ออกจากโปรแกรม")
        choice = input("เลือกเมนู: ").strip()

        if choice == "1":
            show_equipment(equipment_list)
        elif choice == "2":
            add_equipment(equipment_list, records)
        elif choice == "3":
            search_equipment(equipment_list)
        elif choice == "4":
            delete_equipment(equipment_list)
        elif choice == "5":
            borrow_equipment(equipment_list, records)
        elif choice == "6":
            return_equipment(equipment_list, records)
        elif choice == "7":
            show_records(records, False)
        elif choice == "8":
            show_records(records, True)
        elif choice == "9":
            show_summary(equipment_list, records)
        elif choice == "0":
            print("ขอบคุณที่ใช้งาน")
            break
        else:
            print("  ! ไม่มีเมนูนี้ กรุณาเลือก 0-9")


main()