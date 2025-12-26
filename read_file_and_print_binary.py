# استيراد Tkinter لبناء واجهة رسومية
import tkinter as tk
# استيراد أدوات اختيار الملفات والرسائل والنوافذ المنبثقة من Tkinter
from tkinter import filedialog, messagebox, simpledialog
# استيراد os للتعامل مع المسارات والملفات
import os
# استيراد subprocess (غير مستخدم فعليًا هنا لكنه موجود)
import subprocess
# استيراد sys (غير مستخدم فعليًا هنا لكنه موجود)
import sys
# استيراد base64 لاستخدام Base32 encode/decode
import base64


# -------------------- Vigenère (Classic A-Z mod 26) --------------------
# عنوان/فاصل: دوال تشفير وفك تشفير فيجينير الكلاسيكي (حروف A-Z)

# دالة تشفير نص باستخدام Vigenère الكلاسيكية على الحروف فقط
def vigenere_encrypt_text(text: str, key: str) -> str:
    # إذا كان المفتاح فارغًا تمامًا
    if not key:
        # أظهر خطأ لأن التشفير بدون مفتاح غير ممكن
        raise ValueError("Key is required.")
    # تصفية المفتاح: نحتفظ فقط بالحروف ونحذف أي أرقام/رموز/فراغات
    key = "".join([c for c in key if c.isalpha()])#filter
    # إذا صار المفتاح فارغًا بعد التصفية (يعني لم يكن فيه أي حرف)
    if not key:
        # أظهر خطأ لأن Vigenère يحتاج حروف
        raise ValueError("Key must contain letters only (A-Z).")

    # تحويل المفتاح إلى Uppercase لتوحيد الحسابات
    key = key.upper()
    # قائمة سنجمع فيها الأحرف الناتجة (المشفّرة)
    result = []
    # مؤشر لمعرفة أي حرف من المفتاح نستخدمه (ويتكرر عند نهاية المفتاح)
    key_index = 0

    # المرور على كل رمز/حرف في النص
    for c in text:
        # إذا كان الرمز حرفًا (A-Z أو a-z)
        if c.isalpha():
            # تحديد offset حسب كون الحرف كبير أو صغير للحفاظ على نفس الحالة
            offset = ord('A') if c.isupper() else ord('a')
            # حساب مقدار الإزاحة من حرف المفتاح الحالي (A=0, B=1,...)
            key_shift = ord(key[key_index % len(key)]) - ord('A')
            # تشفير الحرف: (P + K) mod 26 مع الحفاظ على الحالة
            encrypted = chr(((ord(c) - offset + key_shift) % 26) + offset)
            # إضافة الحرف المشفّر لقائمة النتائج
            result.append(encrypted)
            # الانتقال للحرف التالي في المفتاح (فقط عند تشفير حرف)
            key_index += 1
        else:
            # إذا لم يكن حرفًا (رقم/رمز/=...) نتركه كما هو
            result.append(c)

    # تحويل قائمة النتائج إلى نص واحد وإرجاعه
    return "".join(result)


# دالة فك تشفير نص باستخدام Vigenère الكلاسيكية على الحروف فقط
def vigenere_decrypt_text(text: str, key: str) -> str:
    # إذا كان المفتاح فارغًا
    if not key:
        # أظهر خطأ
        raise ValueError("Key is required.")
    # تصفية المفتاح: الاحتفاظ بالحروف فقط
    key = "".join([c for c in key if c.isalpha()])
    # إذا لم يوجد أي حرف بعد التصفية
    if not key:
        # أظهر خطأ
        raise ValueError("Key must contain letters only (A-Z).")

    # تحويل المفتاح إلى Uppercase
    key = key.upper()
    # قائمة لتجميع النص المفكوك
    result = []
    # مؤشر المفتاح
    key_index = 0

    # المرور على كل رمز في النص المشفر
    for c in text:
        # إذا كان حرفًا
        if c.isalpha():
            # تحديد offset حسب حالة الحرف
            offset = ord('A') if c.isupper() else ord('a')
            # حساب الإزاحة من المفتاح
            key_shift = ord(key[key_index % len(key)]) - ord('A')
            # فك التشفير: (C - K) mod 26 (بايثون mod يعطي نتيجة صحيحة)
            decrypted = chr(((ord(c) - offset - key_shift ) % 26) + offset)
            # إضافة الحرف المفكوك
            result.append(decrypted)
            # الانتقال في المفتاح (فقط عند فك حرف)
            key_index += 1
        else:
            # ترك غير الحروف كما هي
            result.append(c)

    # إعادة النص المفكوك
    return "".join(result)


# -------------------- Binary file (for display) --------------------
# عنوان/فاصل: تحويل الملف إلى تمثيل ثنائي (للأغراض العرضية فقط)

# دالة تقرأ الملف كـ bytes وتحوله إلى نص ثنائي 0/1 (كل بايت 8 بت)
def file_to_binary_text(file_path: str) -> str:
    # فتح الملف بوضع القراءة الثنائية
    with open(file_path, "rb") as f:
        # قراءة كامل محتوى الملف (بايتات)
        data = f.read()
    # تحويل كل byte إلى 8-bit string وتجميعها مع مسافات
    return " ".join(format(b, "08b") for b in data)


# -------------------- File <-> Base32 text (for encryption) --------------------
# عنوان/فاصل: تحويل الملف إلى Base32 (نص) حتى يمكن تطبيق Vigenère (حروف)

# دالة تقرأ الملف وتحوّله إلى نص Base32
def file_to_base32_text(file_path: str) -> str:
    # فتح الملف بوضع القراءة الثنائية
    with open(file_path, "rb") as f:
        # قراءة البايتات
        raw = f.read()
    # Base32 encode ثم تحويل الناتج إلى ASCII string
    return base64.b32encode(raw).decode("ascii")


# دالة تفك Base32 من نص إلى bytes ثم تكتب bytes كملف
def base32_text_to_file(b32_text: str, out_path: str):
    # فك ترميز Base32 إلى bytes (casefold يسمح بحروف صغيرة أيضًا)
    data = base64.b32decode(b32_text.encode("ascii"), casefold=True)
    # فتح/إنشاء ملف للكتابة الثنائية
    with open(out_path, "wb") as f:
        # كتابة البيانات الأصلية (bytes) لإرجاع الملف كما كان
        f.write(data)


# -------------------- OS open helpers --------------------
# عنوان/فاصل: دالة لفتح ملف بالبرنامج الافتراضي في النظام

# دالة تفتح المسار بالبرنامج الافتراضي (هنا باستخدام os.startfile)
def open_path(path: str):
    # بدء كتلة try لحماية البرنامج من الانهيار إذا فشل الفتح
    try:
         # فتح الملف/المسار في Windows بالبرنامج الافتراضي
         os.startfile(path)
    # إذا حدث خطأ أثناء الفتح
    except Exception as e:
        # عرض رسالة خطأ للمستخدم
        messagebox.showerror("Error", f"Could not open:\n{path}\n\n{e}")

# -------------------- GUI --------------------
# عنوان/فاصل: كلاس التطبيق والواجهة

# كلاس التطبيق الرئيسي الذي يحتوي المنطق والواجهة
class App:
    # دالة البناء: تُستدعى عند إنشاء App(root)
    def __init__(self, root: tk.Tk):
        # حفظ مرجع النافذة الرئيسية داخل الكلاس
        self.root = root
        # وضع عنوان النافذة
        root.title("Project – File Binary Conversion & Encryption")
        # تحديد حجم النافذة الابتدائي
        root.geometry("1120x560")
        # تحديد أقل حجم للنافذة حتى لا تتخرب العناصر
        root.minsize(1120, 560)

        # Encrypt side
        # متغير لحفظ مسار الملف الأصلي المختار
        self.original_path = ""
        # متغير لحفظ مسار ملف الـ binary الناتج
        self.binary_path = ""
        # متغير لحفظ مسار ملف التشفير الناتج
        self.encrypted_path = ""

        # Decrypt side
        # متغير لحفظ مسار الملف المشفّر الذي يختاره المستخدم لفك التشفير
        self.enc_selected_path = ""
        # متغير لحفظ مسار الملف المستعاد بعد فك التشفير
        self.restored_path = ""

        # Top
        # إنشاء إطار علوي (Header) مع padding
        top = tk.Frame(root, padx=14, pady=10)
        # وضع الإطار في الأعلى وتمديده أفقياً
        top.pack(fill="x")
        # عنوان رئيسي داخل الإطار العلوي
        tk.Label(top, text="Project: File Binary Conversion & Encryption",
         font=("Segoe UI", 16, "bold")).pack(anchor="w")
        # سطر وصف يشرح فكرة Base32 + Vigenère
        tk.Label(
            top,
            text="Encryption uses classic Vigenère on letters (A-Z). Files are encoded to Base32 before encryption.",
            font=("Segoe UI", 10),
            fg="#444444"
        ).pack(anchor="w", pady=(2, 0))

        # Main split
        # إطار رئيسي يحوي عمودين (يسار تشفير / يمين فك)
        main = tk.Frame(root, padx=14, pady=12)
        # ملء بقية النافذة
        main.pack(fill="both", expand=True)
        # جعل العمود الأول يتمدد
        main.columnconfigure(0, weight=1)
        # جعل العمود الثاني يتمدد
        main.columnconfigure(1, weight=1)
        # جعل الصف الوحيد يتمدد
        main.rowconfigure(0, weight=1)

        # إطار يسار لعمليات الإدخال والتشفير
        self.left = tk.LabelFrame(main, text="INPUT (Encrypt)", padx=12, pady=12)
        # وضع الإطار الأيسر في grid
        self.left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        # إطار يمين لعمليات فك التشفير والاستعادة
        self.right = tk.LabelFrame(main, text="OUTPUT (Decrypt / Restore)", padx=12, pady=12)
        # وضع الإطار الأيمن في grid
        self.right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        # بناء عناصر جانب التشفير (اختيار ملف/مفتاح/أزرار)
        self._build_left()
        # بناء عناصر جانب فك التشفير (اختيار ملف مشفّر/استعادة)
        self._build_right()

    # ---------- Left (Encrypt) ----------
    # عنوان/فاصل: دوال الجانب الأيسر

    # دالة تبني عناصر قسم التشفير (العناصر فقط)
    def _build_left(self):
        # نص يوضح الخطوة 1: اختيار الملف الأصلي
        tk.Label(self.left, text="1) Original file:", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        # متغير نصي لعرض مسار الملف المختار
        self.orig_var = tk.StringVar(value="No file selected")
        # حقل يعرض المسار فقط (readonly)
        tk.Entry(self.left, textvariable=self.orig_var, state="readonly",
                 readonlybackground="white", font=("Consolas", 10)).pack(fill="x", pady=(6, 8))
        # زر لاختيار الملف الأصلي (ينفذ select_original)
        tk.Button(self.left, text="Select File", width=18, command=self.select_original).pack(anchor="w")

        # نص يوضح الخطوة 2: إدخال المفتاح
        tk.Label(self.left, text="2) Key (LETTERS only):", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(18, 0))
        # إطار صغير لصف المفتاح والمثال
        key_row = tk.Frame(self.left)
        # وضع الإطار
        key_row.pack(fill="x", pady=(6, 8))
        # متغير نصي لقيمة المفتاح الافتراضية
        self.key_var_left = tk.StringVar(value="LEMON")
        # حقل إدخال المفتاح (معطل حتى يختار المستخدم ملفاً)
        self.key_entry_left = tk.Entry(key_row, textvariable=self.key_var_left,
                                       font=("Consolas", 12), width=24, state="disabled")
        # وضع حقل الإدخال داخل الصف
        self.key_entry_left.pack(side="left")
        # نص مثال للمفتاح
        tk.Label(key_row, text="Example: LEMON", font=("Segoe UI", 9), fg="#666666").pack(side="left", padx=(10, 0))

        # نص يوضح الخطوة 3: التحويل والتشفير
        tk.Label(self.left, text="3) Convert + Encrypt:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 6))
        # زر تنفيذ التحويل إلى binary + التشفير (معطل حتى اختيار ملف)
        self.btn_encrypt = tk.Button(self.left, text="Convert to Binary + Encrypt", width=30,
                                     command=self.convert_and_encrypt, state="disabled")
        # وضع الزر
        self.btn_encrypt.pack(anchor="w", pady=(0, 14))

        # نص يوضح فتح الملفات الناتجة
        tk.Label(self.left, text="Open generated files:", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        # إطار لصف أزرار الفتح
        open_row = tk.Frame(self.left)
        # وضع الإطار
        open_row.pack(anchor="w", pady=(8, 0))
        # زر فتح ملف الـ binary (معطل حتى يتم إنشاؤه)
        self.btn_open_binary = tk.Button(open_row, text="Open Binary File", width=16,
                                         command=self.open_binary, state="disabled")
        # وضع الزر
        self.btn_open_binary.pack(side="left")
        # زر فتح ملف التشفير (معطل حتى يتم إنشاؤه)
        self.btn_open_encrypted = tk.Button(open_row, text="Open Encrypted File", width=18,
                                            command=self.open_encrypted, state="disabled")
        # وضع الزر
        self.btn_open_encrypted.pack(side="left", padx=(10, 0))

        # نص لحالة البرنامج
        tk.Label(self.left, text="Status:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(18, 6))
        # متغير نصي للحالة
        self.status_left = tk.StringVar(value="Ready.")
        # عرض الحالة على الشاشة
        tk.Label(self.left, textvariable=self.status_left, font=("Segoe UI", 10), fg="#333333",
                 wraplength=520, justify="left").pack(anchor="w")

    # دالة اختيار الملف الأصلي وتحديث حالة البرنامج
    def select_original(self):
        # فتح نافذة اختيار ملف
        path = filedialog.askopenfilename(title="Select original file")
        # إذا المستخدم ألغى الاختيار، اخرج
        if not path:
            return
        # حفظ المسار داخل البرنامج
        self.original_path = path
        # عرض المسار للمستخدم
        self.orig_var.set(path)

        # تفعيل إدخال المفتاح بعد اختيار الملف
        self.key_entry_left.config(state="normal")
        # تفعيل زر التشفير
        self.btn_encrypt.config(state="normal")

        # تصفير مسارات المخرجات (حتى لا تفتح ملفات قديمة)
        self.binary_path = ""
        self.encrypted_path = ""
        # تعطيل أزرار الفتح حتى يتم إنشاء ملفات جديدة
        self.btn_open_binary.config(state="disabled")
        self.btn_open_encrypted.config(state="disabled")

        # تحديث الحالة لإرشاد المستخدم
        self.status_left.set("File selected. Enter a letters-only key then encrypt.")

    # دالة التحويل إلى binary (للإظهار) + تشفير الملف فعليًا
    def convert_and_encrypt(self):
        # إذا لم يتم اختيار ملف
        if not self.original_path:
            # عرض تحذير
            messagebox.showwarning("Warning", "Please select a file first.")
            # إيقاف التنفيذ
            return

        # try لحماية البرنامج من الأخطاء
        try:
            # أخذ المفتاح من حقل الإدخال وإزالة الفراغات
            key = self.key_var_left.get().strip()
            # التحقق أن المفتاح يحتوي على حروف
            if not any(ch.isalpha() for ch in key):
                # رمي خطأ إذا لم يكن المفتاح صحيحًا
                raise ValueError("Key must contain letters (A-Z). Example: LEMON")

            # 1) Binary file (for display)
            # تحديث الحالة
            self.status_left.set("Creating binary display file...")
            # تحويل الملف إلى تمثيل ثنائي (نص)
            binary_text = file_to_binary_text(self.original_path)
            # تحديد اسم ملف الثنائي الناتج
            self.binary_path = self.original_path + "_binary.txt"
            # فتح ملف نصي للكتابة
            with open(self.binary_path, "w", encoding="utf-8") as f:
                # كتابة النص الثنائي
                f.write(binary_text)

            # 2) Base32 -> Vigenère
            # تحديث الحالة
            self.status_left.set("Encoding file to Base32...")
            # تحويل الملف إلى Base32 نصي
            b32 = file_to_base32_text(self.original_path)

            # تحديث الحالة
            self.status_left.set("Encrypting with classic Vigenère (mod26)...")
            # تشفير نص Base32 باستخدام Vigenère
            enc_text = vigenere_encrypt_text(b32, key)

            # تحديد اسم ملف التشفير الناتج
            self.encrypted_path = self.original_path + "_vigenere.enc.txt"
            # فتح الملف المشفر للكتابة
            with open(self.encrypted_path, "w", encoding="utf-8") as f:
                # كتابة النص المشفر
                f.write(enc_text)

            # تفعيل زر فتح ملف الثنائي
            self.btn_open_binary.config(state="normal")
            # تفعيل زر فتح ملف التشفير
            self.btn_open_encrypted.config(state="normal")

            # تحديث الحالة
            self.status_left.set("Done. Binary and encrypted files created.")
            # رسالة نجاح مع أسماء الملفات الناتجة
            messagebox.showinfo(
                "Success",
                "Created:\n"
                f"- {os.path.basename(self.binary_path)}\n"
                f"- {os.path.basename(self.encrypted_path)}"
            )

        # في حال حدوث أي خطأ
        except Exception as e:
            # تحديث الحالة
            self.status_left.set("Error.")
            # عرض رسالة الخطأ
            messagebox.showerror("Error", str(e))

    # دالة فتح ملف الثنائي إذا كان موجوداً
    def open_binary(self):
        # تحقق من وجود المسار ووجود الملف على القرص
        if self.binary_path and os.path.exists(self.binary_path):
            # فتح الملف
            open_path(self.binary_path)

    # دالة فتح ملف التشفير إذا كان موجوداً
    def open_encrypted(self):
        # تحقق من وجود المسار ووجود الملف
        if self.encrypted_path and os.path.exists(self.encrypted_path):
            # فتح الملف
            open_path(self.encrypted_path)

    # ---------- Right (Decrypt / Restore) ----------
    # عنوان/فاصل: دوال الجانب الأيمن

    # بناء عناصر قسم فك التشفير والاستعادة
    def _build_right(self):
        # نص يوضح اختيار ملف مشفر
        tk.Label(self.right, text="Encrypted file (*_vigenere.enc.txt):", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        # متغير نصي لعرض مسار الملف المشفر المختار
        self.enc_var = tk.StringVar(value="No encrypted file selected")
        # حقل يعرض مسار الملف المشفر
        tk.Entry(self.right, textvariable=self.enc_var, state="readonly",
                 readonlybackground="white", font=("Consolas", 10)).pack(fill="x", pady=(6, 8))
        # زر لاختيار الملف المشفر
        tk.Button(self.right, text="Select Encrypted File", width=20, command=self.select_encrypted).pack(anchor="w", pady=(0, 12))

        # زر فك التشفير واستعادة الملف (معطل حتى اختيار ملف مشفر)
        self.btn_restore = tk.Button(self.right, text="Decrypt & Restore Original File", width=28,
                                     command=self.decrypt_and_restore, state="disabled")
        # وضع الزر
        self.btn_restore.pack(anchor="w", pady=(0, 10))

        # زر فتح الملف المستعاد (معطل حتى نجاح الاستعادة)
        self.btn_open_restored = tk.Button(self.right, text="Open Restored File", width=28,
                                           command=self.open_restored, state="disabled")
        # وضع الزر
        self.btn_open_restored.pack(anchor="w", pady=(0, 12))

        # عنوان حالة الجانب الأيمن
        tk.Label(self.right, text="Status:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(18, 6))
        # متغير نصي للحالة
        self.status_right = tk.StringVar(value="Ready.")
        # عرض الحالة
        tk.Label(self.right, textvariable=self.status_right, font=("Segoe UI", 10), fg="#333333",
                 wraplength=520, justify="left").pack(anchor="w")

    # دالة اختيار ملف مشفر وتفعيل زر الاستعادة
    def select_encrypted(self):
        # فتح نافذة اختيار الملف مع فلترة امتدادات
        path = filedialog.askopenfilename(
            title="Select encrypted file",
            filetypes=[("Encrypted text", "*_vigenere.enc.txt"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        # إذا لم يحدد المستخدم ملفًا
        if not path:
            return
        # حفظ مسار الملف المشفر
        self.enc_selected_path = path
        # عرض المسار في الواجهة
        self.enc_var.set(path)
        # تفعيل زر فك التشفير والاستعادة
        self.btn_restore.config(state="normal")
        # تحديث الحالة
        self.status_right.set("Encrypted file selected. Click restore to decrypt.")

        # تصفير مسار الملف المستعاد وتعطيل زر الفتح
        self.restored_path = ""
        self.btn_open_restored.config(state="disabled")

    # دالة تطلب مفتاح من المستخدم عبر نافذة منبثقة
    def _ask_key_popup(self) -> str:
        # نافذة إدخال المفتاح
        key = simpledialog.askstring("Enter Key", "Enter letters-only key (Example: LEMON):", parent=self.root)
        # إذا ضغط المستخدم Cancel
        if key is None:
            # إلغاء العملية بخطأ واضح
            raise ValueError("Operation cancelled (no key).")
        # تنظيف المفتاح من الفراغات
        key = key.strip()
        # التحقق أن المفتاح يحتوي حروف
        if not any(ch.isalpha() for ch in key):
            # خطأ إذا المفتاح غير صالح
            raise ValueError("Key must contain letters (A-Z). Example: LEMON")
        # إعادة المفتاح الصحيح
        return key

    # دالة فك التشفير وإعادة بناء الملف الأصلي
    def decrypt_and_restore(self):
        # إذا لم يتم اختيار ملف مشفر
        if not self.enc_selected_path:
            # تحذير للمستخدم
            messagebox.showwarning("Warning", "Please select an encrypted file first.")
            # إيقاف التنفيذ
            return

        # try لحماية البرنامج
        try:
            # طلب المفتاح من المستخدم
            key = self._ask_key_popup()

            # تحديث الحالة
            self.status_right.set("Reading encrypted file...")
            # قراءة محتوى الملف المشفر كنص
            with open(self.enc_selected_path, "r", encoding="utf-8") as f:
                enc_text = f.read()

            # تحديث الحالة
            self.status_right.set("Decrypting with classic Vigenère (mod26)...")
            # فك التشفير لإرجاع نص Base32 الأصلي
            b32_text = vigenere_decrypt_text(enc_text, key)

            # نافذة اختيار مكان حفظ الملف المستعاد
            save_path = filedialog.asksaveasfilename(
                title="Save restored file as",
                defaultextension="",
                filetypes=[("All files", "*.*")]
            )
            # إذا المستخدم ألغى الحفظ
            if not save_path:
                # تحديث الحالة
                self.status_right.set("Restore cancelled.")
                # إيقاف التنفيذ
                return

            # تحديث الحالة
            self.status_right.set("Decoding Base32 and restoring file...")
            # تحويل Base32 إلى bytes وحفظه كملف (إعادة بناء الملف)
            base32_text_to_file(b32_text, save_path)

            # حفظ مسار الملف المستعاد
            self.restored_path = save_path
            # تفعيل زر فتح الملف المستعاد
            self.btn_open_restored.config(state="normal")

            # تحديث الحالة
            self.status_right.set("Done. File restored successfully.")
            # رسالة نجاح
            messagebox.showinfo("Success", f"Restored:\n{save_path}")

        # التقاط أي خطأ
        except Exception as e:
            # تحديث الحالة
            self.status_right.set("Error.")
            # عرض الخطأ
            messagebox.showerror("Error", str(e))

    # فتح الملف المستعاد
    def open_restored(self):
        # تحقق من وجود المسار ووجود الملف فعلاً
        if self.restored_path and os.path.exists(self.restored_path):
            # فتح الملف
            open_path(self.restored_path)


# نقطة تشغيل البرنامج عند تشغيل الملف مباشرة
if __name__ == "__main__":
    # إنشاء نافذة Tkinter
    root = tk.Tk()
    # إنشاء التطبيق وربطه بالنافذة
    App(root)
    # بدء حلقة التشغيل الأساسية للواجهة
    root.mainloop()
