import cv2
import numpy as np
from datetime import datetime

# ==========================================
# SISTEM PENGENALAN JENIS ALAT TULIS
# ==========================================

DAFTAR_ALAT_TULIS = {
    0: "Pensil",
    1: "Pulpen",
    2: "Penghapus",
    3: "Penggaris",
    4: "Buku Tulis"
}

WARNA_BINGKAI = (0, 255, 0)
WARNA_TEKS = (255, 255, 255)

def deteksi_sederhana(frame):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    abu_terang = cv2.inRange(hsv, (0, 0, 180), (180, 30, 255))
    kontur, _ = cv2.findContours(abu_terang, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    hasil = []
    for kn in kontur:
        luas = cv2.contourArea(kn)
        if luas > 3000:
            x, y, w, h = cv2.boundingRect(kn)
            rasio = w / h if h > 0 else 1
            
            if rasio > 2.5:
                jenis = "Penggaris"
                key = 3
            elif rasio > 1.5:
                jenis = "Buku Tulis"
                key = 4
            elif rasio < 0.4:
                jenis = "Pensil"
                key = 0
            elif rasio < 0.6:
                jenis = "Pulpen"
                key = 1
            else:
                jenis = "Penghapus"
                key = 2
                
            hasil.append({
                "jenis": jenis,
                "kode": key,
                "x": x, "y": y, "w": w, "h": h,
                "tingkat_keyakinan": round(min(rasio, 1.0), 2)
            })
    return hasil

def jalankan_kamera():
    kamera = cv2.VideoCapture(0)
    if not kamera.isOpened():
        print("❌ Tidak dapat membuka kamera!")
        return
    
    print("✅ Kamera terbuka — Tekan 'q' untuk keluar")
    print("========================================")
    
    while True:
        ret, frame = kamera.read()
        if not ret:
            break
        
        daftar_hasil = deteksi_sederhana(frame)
        
        for hsl in daftar_hasil:
            x, y, w, h = hsl["x"], hsl["y"], hsl["w"], hsl["h"]
            cv2.rectangle(frame, (x, y), (x+w, y+h), WARNA_BINGKAI, 2)
            
            teks = f"{hsl['jenis']} ({hsl['tingkat_keyakinan']})"
            cv2.putText(frame, teks, (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, WARNA_TEKS, 2)
        
        waktu = datetime.now().strftime("%H:%M:%S")
        cv2.putText(frame, f"Waktu: {waktu} | Jumlah: {len(daftar_hasil)}",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
        cv2.imshow("Sistem Pengenalan Alat Tulis", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    kamera.release()
    cv2.destroyAllWindows()
    print("✅ Selesai — Kamera ditutup")

if __name__ == "__main__":
    print("========================================")
    print("  SISTEM PENGENALAN JENIS ALAT TULIS")
    print("========================================")
    print("Jenis yang dikenali:")
    for k, n in DAFTAR_ALAT_TULIS.items():
        print(f"  {k+1}. {n}")
    print("========================================")
    
    jalankan_kamera()