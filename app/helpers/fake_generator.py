import random
import re
from faker import Faker

fake_en = Faker("en_US")
fake_ar = Faker("ar_SA")

ARABIC_REGEX = re.compile(r"[\u0600-\u06FF]")

DAYS_AR = ["الأحد", "الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت"]

CITIES_AR = [
    "الرياض",
    "جدة",
    "الدمام",
    "مكة المكرمة",
    "المدينة المنورة",
    "دبي",
    "أبوظبي",
    "الدوحة",
    "مسقط",
    "الكويت",
    "المنامة",
    "القاهرة",
    "الإسكندرية",
    "عمان",
    "بيروت",
]

COMPANIES_AR = [
    "اليمامة للتقنية",
    "مجموعة الأفق للاستثمار",
    "الرواد القابضة",
    "مؤسسة النور للتجارة",
    "ركاز للصناعات",
    "مجموعة سابك الدولية",
    "طويق للحلول البرمجية",
    "دار الوفاق للخدمات",
    "مؤسسة الفرسان للمشاريع",
    "الواحة للتطوير العقاري",
    "مجموعة البابطين للتجارة",
]


def is_arabic_text(text: str) -> bool:
    return bool(ARABIC_REGEX.search(text)) if text else False


def _get_different_choice(options: list[str], current: str) -> str:
    candidates = [
        opt for opt in options if opt.strip().lower() != current.strip().lower()
    ]
    return random.choice(candidates) if candidates else random.choice(options)


def generate_fake_value(label: str, original_word: str = "") -> str:
    clean_word = original_word.strip()
    label_upper = label.upper().strip()
    use_arabic = is_arabic_text(clean_word)

    if label_upper in {
        "PER",
        "PERSON",
        "NAME",
        "DOCTOR",
        "PATIENT",
        "AUTHOR",
        "USER",
        "EMPLOYEE",
    }:
        if use_arabic:
            if len(clean_word.split()) == 1:
                return fake_ar.first_name()
            return fake_ar.name()
        else:
            return (
                fake_en.first_name() if len(clean_word.split()) == 1 else fake_en.name()
            )

    if label_upper in {
        "ORG",
        "ORGANIZATION",
        "COMPANY",
        "INSTITUTION",
        "HOSPITAL",
        "UNIVERSITY",
        "BANK",
    }:
        if use_arabic:
            return fake_ar.company()
        else:
            return fake_en.company()

    if label_upper in {"LOC", "LOCATION", "GPE", "CITY", "STATE", "COUNTRY"}:
        if use_arabic:
            return _get_different_choice(CITIES_AR, clean_word)
        else:
            return fake_en.city()

    if clean_word in DAYS_AR:
        return _get_different_choice(DAYS_AR, clean_word)

    if label_upper in {"DATE", "TIME", "DATETIME"}:
        if use_arabic:
            return str(fake_ar.date())
        return str(fake_en.date())

    if label_upper in {"MONEY", "AMOUNT", "PRICE", "CURRENCY"}:
        return random.randint(100, 9500)

    if label_upper in {"EMAIL"} or ("@" in clean_word and "." in clean_word):
        return f"user{random.randint(10, 99)}@example.com"

    if label_upper in {"PHONE", "PHONE_NUMBER"} or re.search(
        r"^\+?[\d\s\-\(\)]{8,16}$", clean_word
    ):
        return (
            f"+966 5{random.randint(10000000, 99999999)}"
            if use_arabic
            else fake_en.phone_number()
        )

    if label_upper in {"JOB", "ROLE", "TITLE", "OCCUPATION"}:
        arabic_jobs = [
            "مهندس برمجيات",
            "مدير مشاريع",
            "استشاري تقني",
            "رئيس تنفيذي",
            "طبيب استشاري",
        ]
        return random.choice(arabic_jobs) if use_arabic else fake_en.job()

    if use_arabic:
        return fake_ar.word()
    return fake_en.word()
