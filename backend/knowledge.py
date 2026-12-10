"""Basis pengetahuan penyakit daun teh untuk asisten AI. Nama harus sama dengan CLASS_NAMES."""

KNOWLEDGE = {
    "Algal Leaf Spot": {
        "ringkasan": "Bercak bulat berwarna oranye-karat dengan permukaan seperti beludru, akibat alga parasit Cephaleuros.",
        "penyebab": "Kelembapan tinggi, drainase buruk, kebun terlalu rapat dan teduh.",
        "pencegahan": ["Pangkas agar sirkulasi udara dan cahaya baik", "Perbaiki saluran drainase kebun", "Pupuk berimbang agar tanaman kuat", "Fungisida tembaga hanya sesuai anjuran petugas kebun"],
        "penyeduhan": "Jangan pakai daun dengan bercak banyak. Pilih daun yang bersih.",
    },
    "Black Blight": {
        "ringkasan": "Bercak hitam yang meluas cepat pada daun, terutama saat kondisi sangat lembap.",
        "penyebab": "Jamur yang berkembang pada udara lembap dan daun yang basah lama.",
        "pencegahan": ["Buang dan musnahkan daun terinfeksi", "Jaga jarak tanam dan pangkas rutin", "Hindari daun basah berkepanjangan", "Gunakan fungisida sesuai anjuran ahli"],
        "penyeduhan": "Jangan diseduh. Pisahkan dan laporkan ke petugas kebun.",
    },
    "Brown Blight": {
        "ringkasan": "Bercak cokelat muda hingga tua, biasanya berawal dari tepi atau ujung daun, umumnya pada daun yang lebih tua.",
        "penyebab": "Jamur (Colletotrichum) yang masuk lewat luka daun, apalagi saat cuaca lembap.",
        "pencegahan": ["Hindari melukai daun saat pemetikan", "Buang sisa daun sakit dari kebun", "Kelola naungan dan sirkulasi udara", "Pemupukan nitrogen jangan berlebihan"],
        "penyeduhan": "Jangan diseduh. Pisahkan dan laporkan ke petugas kebun.",
    },
    "Gray Blight": {
        "ringkasan": "Bercak abu-abu dengan batas cokelat gelap di sekelilingnya, disebabkan jamur Pestalotiopsis.",
        "penyebab": "Luka pada daun, tanaman stres, dan cuaca lembap yang lama.",
        "pencegahan": ["Kurangi luka akibat alat petik", "Pangkas dan bersihkan daun terinfeksi", "Jaga nutrisi dan kebersihan kebun", "Aplikasi fungisida atas saran petugas"],
        "penyeduhan": "Jangan diseduh. Pisahkan dan laporkan ke petugas kebun.",
    },
    "Green Mirid Bug": {
        "ringkasan": "Serangan serangga penghisap cairan daun: bercak kecil, daun bertubang kecil, mengerut, dan bentuknya tidak beraturan.",
        "penyebab": "Populasi serangga pada pucuk muda, sering di cuaca teduh dan lembap.",
        "pencegahan": ["Pantau pucuk muda secara rutin", "Jaga gulma dan semak sekitar kebun", "Gunakan musuh alami atau pestisida nabati", "Hindari insektisida berlebihan, ikuti anjuran ahli"],
        "penyeduhan": "Jangan diseduh bila bercak banyak. Laporkan agar kebun ditangani.",
    },
    "Healthy": {
        "ringkasan": "Daun hijau segar, rata, tanpa bercak. Menandakan pertumbuhan tanaman optimal dan bebas patogen.",
        "penyebab": "Perawatan kebun yang baik dan lingkungan seimbang.",
        "pencegahan": ["Pertahankan pemupukan berimbang", "Pangkas rutin dan jaga drainase", "Pantau daun secara berkala", "Jaga kebersihan alat petik"],
        "penyeduhan": "Aman dan layak diseduh.",
    },
    "Red Scab": {
        "ringkasan": "Bercak kecil kemerahan yang agak menonjol, sering di sepanjang tulang daun, akibat jamur Elsinoe.",
        "penyebab": "Jamur yang menyebar lewat percikan air hujan dan kelembapan tinggi.",
        "pencegahan": ["Pangkas bagian yang terinfeksi", "Kurangi kelembapan dengan jarak tanam yang baik", "Bersihkan sisa daun jatuh", "Fungisida sesuai anjuran petugas"],
        "penyeduhan": "Jangan diseduh bila bercak banyak. Pilih daun lain.",
    },
    "Red Spot": {
        "ringkasan": "Titik-titik kecil kemerahan yang tersebar di permukaan daun, dipicu kelembapan tinggi.",
        "penyebab": "Kelembapan tinggi dan tanaman yang stres.",
        "pencegahan": ["Atur naungan dan sirkulasi udara", "Hindari penyiraman berlebihan", "Pupuk berimbang", "Pantau dan pisahkan daun bercak"],
        "penyeduhan": "Gunakan hati-hati. Buang bagian bercak dan periksa ulang.",
    },
    "Spider Mite": {
        "ringkasan": "Tungau laba-laba membuat daun kusam, mengering, bercak keperakan atau cokelat, kadang ada jaring halus di bawah daun.",
        "penyebab": "Cuaca panas dan kering membuat populasi tungau meledak.",
        "pencegahan": ["Periksa bagian bawah daun secara rutin", "Jaga kelembapan dan hindari kekeringan", "Lestarikan musuh alami tungau", "Akarisida hanya jika perlu dan sesuai anjuran"],
        "penyeduhan": "Jangan diseduh bila daun kusam atau berjaring.",
    },
    "White Spot": {
        "ringkasan": "Bintik-bintik putih pucat pada permukaan daun, tanda infeksi awal.",
        "penyebab": "Kelembapan tinggi dan sirkulasi udara buruk.",
        "pencegahan": ["Kurangi kelembapan kebun", "Pangkas daun terinfeksi", "Hindari rimbun berlebihan", "Pantau agar tidak menyebar"],
        "penyeduhan": "Sebaiknya jangan dipakai bila bintik banyak. Pilih daun lain.",
    },
}


def build_reference(detected=None):
    """Susun teks referensi untuk prompt. Penyakit yang baru terdeteksi diberi tanda."""
    lines = []
    for name, d in KNOWLEDGE.items():
        tanda = " (HASIL DETEKSI TERAKHIR PENGGUNA)" if name == detected else ""
        lines.append(
            f"- {name}{tanda}: {d['ringkasan']} Penyebab: {d['penyebab']} "
            f"Pencegahan: {'; '.join(d['pencegahan'])}. Untuk penyeduhan: {d['penyeduhan']}"
        )
    return "\n".join(lines)
