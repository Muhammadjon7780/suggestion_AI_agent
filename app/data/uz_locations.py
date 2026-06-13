"""
Uzbekiston shahar va tumanlari koordinatalari lug'ati.

Format: { kichik_harfdagi_nom: (latitude, longitude) }

Bir shaharning bir nechta yozilish varianti alohida kalit sifatida saqlanadi
(lotin, kirill, qisqartmalar). Bu lug'at lokatsiya normalizatsiyasining
birinchi va eng tez bosqichi sifatida ishlatiladi.
"""

UZ_LOCATIONS: dict[str, tuple[float, float]] = {
    # ===== TOSHKENT SHAHRI =====
    "toshkent": (41.3111, 69.2797),
    "tashkent": (41.3111, 69.2797),
    "тошкент": (41.3111, 69.2797),
    "ташкент": (41.3111, 69.2797),
    "tosh.sh": (41.3111, 69.2797),
    "t.kent": (41.3111, 69.2797),
    "tosh": (41.3111, 69.2797),

    # ===== TOSHKENT VILOYATI =====
    "chirchiq": (41.4686, 69.5817),
    "olmaliq": (40.8447, 69.5983),
    "angren": (41.0167, 70.1436),
    "bekobod": (40.2206, 69.2706),
    "yangiyol": (41.1125, 69.0481),
    "yangiyo'l": (41.1125, 69.0481),
    "ohangaron": (40.9078, 69.6378),
    "parkent": (41.2997, 69.6817),
    "chinoz": (40.9358, 68.7686),
    "piskent": (40.8917, 69.3631),
    "g'azalkent": (41.5681, 69.7700),
    "gazalkent": (41.5681, 69.7700),
    "nurafshon": (41.0167, 69.3500),

    # ===== SAMARQAND VILOYATI =====
    "samarqand": (39.6542, 66.9597),
    "самарканд": (39.6542, 66.9597),
    "samarkand": (39.6542, 66.9597),
    "kattaqorgon": (39.9000, 66.2667),
    "kattaqo'rg'on": (39.9000, 66.2667),
    "urgut": (39.4039, 67.2422),
    "bulungur": (39.7553, 67.2742),
    "ishtixon": (39.9558, 66.4783),

    # ===== BUXORO VILOYATI =====
    "buxoro": (39.7681, 64.4556),
    "бухоро": (39.7681, 64.4556),
    "bukhara": (39.7681, 64.4556),
    "gijduvon": (40.1019, 64.6803),
    "g'ijduvon": (40.1019, 64.6803),
    "vobkent": (40.0297, 64.5172),
    "kogon": (39.7197, 64.5500),
    "qorako'l": (39.4961, 63.8511),
    "qorakol": (39.4961, 63.8511),
    "olot": (39.3550, 64.0892),

    # ===== ANDIJON VILOYATI =====
    "andijon": (40.7821, 72.3442),
    "андижон": (40.7821, 72.3442),
    "andijan": (40.7821, 72.3442),
    "asaka": (40.6431, 72.2400),
    "xonobod": (40.8167, 72.9667),
    "shahrixon": (40.7081, 72.0608),
    "marhamat": (40.4928, 72.3169),
    "qo'rg'ontepa": (40.7472, 72.7028),
    "qorgontepa": (40.7472, 72.7028),

    # ===== FARG'ONA VILOYATI =====
    "fargona": (40.3864, 71.7864),
    "farg'ona": (40.3864, 71.7864),
    "фарғона": (40.3864, 71.7864),
    "fergana": (40.3864, 71.7864),
    "qoqon": (40.5286, 70.9425),
    "qo'qon": (40.5286, 70.9425),
    "kokand": (40.5286, 70.9425),
    "marg'ilon": (40.4719, 71.7239),
    "margilon": (40.4719, 71.7239),
    "quvasoy": (40.2967, 71.9744),
    "rishton": (40.3578, 71.2842),
    "beshariq": (40.4339, 70.6064),

    # ===== NAMANGAN VILOYATI =====
    "namangan": (40.9983, 71.6726),
    "наманган": (40.9983, 71.6726),
    "chust": (41.0006, 71.2272),
    "pop": (40.8783, 71.1100),
    "uchqorgon": (41.1056, 72.0683),
    "uchqo'rg'on": (41.1056, 72.0683),
    "to'raqo'rg'on": (40.9633, 71.6519),
    "toraqorgon": (40.9633, 71.6519),

    # ===== QASHQADARYO VILOYATI =====
    "qarshi": (38.8606, 65.7889),
    "карши": (38.8606, 65.7889),
    "qashqadaryo": (38.8606, 65.7889),
    "shahrisabz": (39.0581, 66.8336),
    "kitob": (39.1264, 66.8689),
    "g'uzor": (38.6219, 66.2469),
    "guzor": (38.6219, 66.2469),
    "kasbi": (38.7167, 65.6000),

    # ===== SURXONDARYO VILOYATI =====
    "termiz": (37.2242, 67.2783),
    "термиз": (37.2242, 67.2783),
    "surxondaryo": (37.2242, 67.2783),
    "denov": (38.2664, 67.8911),
    "boysun": (38.2089, 67.2050),
    "sherobod": (37.6772, 67.0186),
    "jarqo'rg'on": (37.5036, 67.4181),
    "jarqorgon": (37.5036, 67.4181),

    # ===== JIZZAX VILOYATI =====
    "jizzax": (40.1158, 67.8422),
    "жиззах": (40.1158, 67.8422),
    "jizzakh": (40.1158, 67.8422),
    "gallaorol": (40.0028, 67.5894),
    "do'stlik": (40.5300, 68.0167),
    "dostlik": (40.5300, 68.0167),

    # ===== SIRDARYO VILOYATI =====
    "guliston": (40.4897, 68.7842),
    "гулистон": (40.4897, 68.7842),
    "sirdaryo": (40.8350, 68.6786),
    "yangiyer": (40.2719, 68.8186),
    "shirin": (40.2358, 68.9956),

    # ===== NAVOIY VILOYATI =====
    "navoiy": (40.0844, 65.3792),
    "навоий": (40.0844, 65.3792),
    "navoi": (40.0844, 65.3792),
    "zarafshon": (41.5731, 64.2050),
    "uchquduq": (42.1561, 63.5497),
    "nurota": (40.5658, 65.6906),

    # ===== XORAZM VILOYATI =====
    "urganch": (41.5500, 60.6333),
    "урганч": (41.5500, 60.6333),
    "xorazm": (41.5500, 60.6333),
    "khorezm": (41.5500, 60.6333),
    "xiva": (41.3781, 60.3633),
    "khiva": (41.3781, 60.3633),
    "xonqa": (41.4761, 60.7892),
    "hazorasp": (41.3192, 61.0775),

    # ===== QORAQALPOG'ISTON =====
    "nukus": (42.4531, 59.6103),
    "нукус": (42.4531, 59.6103),
    "qoraqalpogiston": (42.4531, 59.6103),
    "qoraqalpog'iston": (42.4531, 59.6103),
    "mo'ynoq": (43.7681, 59.0289),
    "moynoq": (43.7681, 59.0289),
    "xo'jayli": (42.4067, 59.4475),
    "xojayli": (42.4067, 59.4475),
    "beruniy": (41.6900, 60.7506),
    "to'rtko'l": (41.5550, 61.0008),
    "tortkol": (41.5550, 61.0008),
}


# Tezkor qidiruv uchun barcha kalitlarning ro'yxati
ALL_LOCATION_KEYS = list(UZ_LOCATIONS.keys())
