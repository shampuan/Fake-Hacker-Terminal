import sys
import os
import random
from PyQt6.QtWidgets import (QApplication, QTextEdit, QMainWindow, QSplitter, 
                             QVBoxLayout, QHBoxLayout, QWidget, QLabel, QProgressBar)
from PyQt6.QtGui import QColor, QFont, QTextCursor, QSyntaxHighlighter, QTextCharFormat
from PyQt6.QtCore import Qt, QRegularExpression, QTimer

class PythonHighlighter(QSyntaxHighlighter):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.highlighting_rules = []
        
        # 1. Anahtar Kelimeler (def, class, return vb.) -> Canlı Pembe
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("#ff79c6"))
        keyword_format.setFontWeight(QFont.Weight.Bold)
        keywords = ["def", "class", "return", "if", "else", "elif", "while", "for", "in", "try", "except", "with", "as", "pass"]
        for word in keywords:
            pattern = QRegularExpression(f"\\b{word}\\b")
            self.highlighting_rules.append((pattern, keyword_format))
            
        # 2. Modül Yükleme İfadeleri (import, from) -> Kendine has Turkuaz/Cyan
        import_format = QTextCharFormat()
        import_format.setForeground(QColor("#8be9fd"))
        import_format.setFontWeight(QFont.Weight.Bold)
        for word in ["import", "from"]:
            pattern = QRegularExpression(f"\\b{word}\\b")
            self.highlighting_rules.append((pattern, import_format))
            
        # 3. Özel Kelime (self) -> Neon Turuncu
        self_format = QTextCharFormat()
        self_format.setForeground(QColor("#ffb86c"))
        self_format.setFontItalic(True)
        self.highlighting_rules.append((QRegularExpression("\\bself\\b"), self_format))
        
        # 4. Metinler / Tırnak İçleri ("..." veya '...') -> Parlak Sarı
        string_format = QTextCharFormat()
        string_format.setForeground(QColor("#f1fa8c"))
        self.highlighting_rules.append((QRegularExpression("\".*?\""), string_format))
        self.highlighting_rules.append((QRegularExpression("'.*?'"), string_format))
        
        # 5. Yorum Satırları (# ...) -> Gizemli Füme / Gri
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#6272a4"))
        self.highlighting_rules.append((QRegularExpression("#.*"), comment_format))
        
        # 6. Fonksiyon İsimleri (def'den sonra gelenler) -> Parlak Neon Yeşil
        func_format = QTextCharFormat()
        func_format.setForeground(QColor("#50fa7b"))
        self.highlighting_rules.append((QRegularExpression("\\b[A-Za-z0-9_]+(?=\\()"), func_format))

    def highlightBlock(self, text):
        for pattern, format in self.highlighting_rules:
            expression = QRegularExpression(pattern)
            it = expression.globalMatch(text)
            while it.hasNext():
                match = it.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), format)

class HackerTyper(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("Cyber Core Terminal")
        self.setGeometry(50, 50, 1300, 800)
        
        # Çok daha koyu, siberpunk arka plan stili (Fusion Teması aktif)
        QApplication.setStyle("Fusion")
        self.setStyleSheet("background-color: #0b0c10; color: #c5c6c7;")
        
        # Ana Yatay Bölücü (Ekranı Sol, Orta ve Sağ diye 3 ana sütuna ayırır)
        main_splitter = QSplitter(Qt.Orientation.Horizontal, self)
        self.setCentralWidget(main_splitter)
        
        # ==========================================
        # SOL SÜTUN: KOD YAZMA VE TERMİNAL ALANI
        # ==========================================
        left_container = QWidget()
        left_layout = QVBoxLayout(left_container)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(6)
        
        # Kod Editörü (Üst Parça)
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        self.text_edit.setFont(QFont("Monospace", 11))
        self.text_edit.setStyleSheet("color: #ffffff; border: 1px solid #1f2833; background-color: #050508;")
        left_layout.addWidget(self.text_edit, stretch=3)
        
        # Sahte Terminal Çıktısı (Alt Parça)
        self.terminal_panel = QTextEdit()
        self.terminal_panel.setReadOnly(True)
        self.terminal_panel.setFont(QFont("Monospace", 10))
        self.terminal_panel.setStyleSheet("color: #ff0055; border: 1px solid #1f2833; background-color: #050508;")
        left_layout.addWidget(self.terminal_panel, stretch=1)
        
        main_splitter.addWidget(left_container)
        
        # ==========================================
        # ORTA SÜTUN: SİSTEM ŞEMASI VE GRAFİKLER
        # ==========================================
        middle_container = QWidget()
        middle_layout = QVBoxLayout(middle_container)
        middle_layout.setContentsMargins(0, 0, 0, 0)
        middle_layout.setSpacing(6)
        
        # Sistem Şeması / Ağ Akış Paneli (Üst) - Genişleyebilir yapıldı
        self.net_panel = QTextEdit()
        self.net_panel.setReadOnly(True)
        self.net_panel.setFont(QFont("Monospace", 10))
        self.net_panel.setStyleSheet("color: #00ffff; border: 1px solid #1f2833; background-color: #050508;")
        middle_layout.addWidget(self.net_panel, stretch=2)
        
        # Performans İlerleme Çubukları Paneli (Alt)
        self.perf_widget = QWidget()
        self.perf_widget.setStyleSheet("border: 1px solid #1f2833; background-color: #050508; padding: 5px;")
        perf_layout = QVBoxLayout(self.perf_widget)
        
        # 1. İşlemci Yükü
        self.cpu_label = QLabel("// CORE_PROCESSOR_LOAD: 0%")
        self.cpu_label.setStyleSheet("color: #00ff66; font-family: Monospace; font-weight: bold; border: none;")
        self.cpu_bar = QProgressBar()
        self.cpu_bar.setStyleSheet("QProgressBar { border: 1px solid #1f2833; background-color: #0b0c10; text-align: center; color: white; } QProgressBar::chunk { background-color: #00ff66; }")
        
        # 2. Bellek Kullanımı
        self.ram_label = QLabel("// VIRTUAL_MEMORY_DUMP: 0%")
        self.ram_label.setStyleSheet("color: #00ffff; font-family: Monospace; font-weight: bold; border: none;")
        self.ram_bar = QProgressBar()
        self.ram_bar.setStyleSheet("QProgressBar { border: 1px solid #1f2833; background-color: #0b0c10; text-align: center; color: white; } QProgressBar::chunk { background-color: #00ffff; }")
        
        # 3. Yeni Saçma Bar: Disk Veri Kanalı
        self.disk_label = QLabel("// DISK_IO_CHANNEL: 0%")
        self.disk_label.setStyleSheet("color: #ffaa00; font-family: Monospace; font-weight: bold; border: none;")
        self.disk_bar = QProgressBar()
        self.disk_bar.setStyleSheet("QProgressBar { border: 1px solid #1f2833; background-color: #0b0c10; text-align: center; color: white; } QProgressBar::chunk { background-color: #ffaa00; }")
        
        # 4. Yeni Saçma Bar: Ağ İletim Oranı
        self.net_rate_label = QLabel("// NET_FORWARD_RATE: 0%")
        self.net_rate_label.setStyleSheet("color: #ff0055; font-family: Monospace; font-weight: bold; border: none;")
        self.net_rate_bar = QProgressBar()
        self.net_rate_bar.setStyleSheet("QProgressBar { border: 1px solid #1f2833; background-color: #0b0c10; text-align: center; color: white; } QProgressBar::chunk { background-color: #ff0055; }")
        
        # Barları yerleşime ekle
        perf_layout.addWidget(self.cpu_label)
        perf_layout.addWidget(self.cpu_bar)
        perf_layout.addWidget(self.ram_label)
        perf_layout.addWidget(self.ram_bar)
        perf_layout.addWidget(self.disk_label)
        perf_layout.addWidget(self.disk_bar)
        perf_layout.addWidget(self.net_rate_label)
        perf_layout.addWidget(self.net_rate_bar)
        
        middle_layout.addWidget(self.perf_widget, stretch=1)
        main_splitter.addWidget(middle_container)
        
        # ==========================================
        # SAĞ SÜTUN: LOGLAR VE MATRİS DÖKÜMÜ
        # ==========================================
        right_container = QWidget()
        right_layout = QVBoxLayout(right_container)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(6)
        
        # Log Kayıtları Paneli (Üst)
        self.sys_panel = QTextEdit()
        self.sys_panel.setReadOnly(True)
        self.sys_panel.setFont(QFont("Monospace", 10))
        self.sys_panel.setStyleSheet("color: #ffaa00; border: 1px solid #1f2833; background-color: #050508;")
        right_layout.addWidget(self.sys_panel, stretch=1)
        
        # Hex / Matrix Döküm Paneli (Alt)
        self.matrix_panel = QTextEdit()
        self.matrix_panel.setReadOnly(True)
        self.matrix_panel.setFont(QFont("Monospace", 10))
        self.matrix_panel.setStyleSheet("color: #00ff66; border: 1px solid #1f2833; background-color: #050508;")
        right_layout.addWidget(self.matrix_panel, stretch=2)
        
        main_splitter.addWidget(right_container)
        
        # Panel genişlik oranlarını ayarla (%45 Sol, %25 Orta, %30 Sağ)
        main_splitter.setSizes([585, 325, 390])
        
        # Renklendiriciyi bağla
        self.highlighter = PythonHighlighter(self.text_edit.document())
        
        # Kaynak kod yüklemesi
        self.source_code = self.load_my_code("source_code.py")
        self.current_index = 0
        self.chars_per_press = 4
        
        # Zamanlayıcı mekanizması
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.update_hacker_panels)
        self.update_timer.start(300)
        
        # Barların sakin oynaması için başlangıç referans değerleri
        self.current_cpu_val = 62
        self.current_ram_val = 71
        self.current_disk_val = 14
        self.current_net_val = 45

    def get_linux_stats(self):
        # Linux /proc dizininden gerçek yükü çeker, yoksa sahte üretir
        ram_total, ram_used_pct = 16128, random.randint(55, 78)
        cpu_pct = random.randint(40, 95)
        load_avg = "0.85 1.12 0.98"
        
        try:
            if os.path.exists("/proc/meminfo"):
                with open("/proc/meminfo", "r") as f:
                    lines = f.readlines()
                    total = int(lines[0].split()[1])
                    free = int(lines[1].split()[1])
                    buffers = int(lines[3].split()[1])
                    cached = int(lines[4].split()[1])
                    used = total - (free + buffers + cached)
                    ram_used_pct = int((used / total) * 100)
            if os.path.exists("/proc/loadavg"):
                with open("/proc/loadavg", "r") as f:
                    load_avg = f.read().strip().split()[:3]
                    load_avg = " ".join(load_avg)
        except:
            pass
            
        return cpu_pct, ram_used_pct, load_avg

    def update_hacker_panels(self):
        # Gerçek tabanlı yük verisini kontrol et
        _, real_ram, load_str = self.get_linux_stats()
        
        # Barları sakinleştirme mantığı: Eski değerden en fazla 1-2 birim sapar
        self.current_cpu_val = max(40, min(95, self.current_cpu_val + random.choice([-1, 0, 1])))
        self.current_ram_val = max(50, min(85, self.current_ram_val + random.choice([-1, 0, 1])))
        self.current_disk_val = max(5, min(40, self.current_disk_val + random.choice([-2, -1, 0, 1, 2])))
        self.current_net_val = max(20, min(80, self.current_net_val + random.choice([-3, -1, 0, 1, 3])))

        # 1. Orta Panel: İlerleme Çubukları ve Etiket Güncellemeleri
        self.cpu_label.setText(f"// CORE_PROCESSOR_LOAD: {self.current_cpu_val}%")
        self.cpu_bar.setValue(self.current_cpu_val)
        
        self.ram_label.setText(f"// VIRTUAL_MEMORY_DUMP: {self.current_ram_val}%")
        self.ram_bar.setValue(self.current_ram_val)
        
        self.disk_label.setText(f"// DISK_IO_CHANNEL (BUFFERS): {self.current_disk_val}%")
        self.disk_bar.setValue(self.current_disk_val)
        
        self.net_rate_label.setText(f"// NET_FORWARD_RATE: {self.current_net_val} p/s")
        self.net_rate_bar.setValue(self.current_net_val)

        # 2. Sol Alt Panel: Sahte Terminal Çıktıları (Neon Pembe)
        term_cmds = [
            f"m@workspace:~/$ make all && make upload",
            f"Connecting to MCU ESP32-S3 (revision v0.2)...",
            f"Features: WiFi, BLE, Embedded PSRAM",
            f"Crystal is 40MHz | MAC: 24:0a:c4:12:34:56",
            f"Uploading stub... Running stub...",
            f"[ERROR] Timed out waiting for packet header!",
            f"[FATAL] A fatal error occurred: Connection dropped.",
            f"Re-indexing local repository nodes...",
            f"Linking CXX executable app.elf -> SUCCESS"
        ]
        if random.random() < 0.3:
            self.terminal_panel.append(random.choice(term_cmds))
        
        # 3. Orta Üst Panel: Ağ Akışı ve Sistem Şeması (Cyan)
        net_logs = [
            f"23:41:02 [INFO] EKF fusion initialized successfully.",
            f"23:41:02 [WARN] Magnetometer calibration not found!",
            f"23:41:03 [INFO] LiDAR scan rate stabilized at 10 Hz.",
            f"23:41:05 [WARN] WiFi RSSI low (-78dBm) -> Telemetry mode.",
            f"23:41:07 [CRIT] IMU spike detected! Discarding measurement.",
            f"23:41:08 [FATAL] Motor driver overheat! Safety mode activated.",
            f">> Injecting payload to 192.168.1.{random.randint(2,254)} via port {random.choice([80, 443, 8080])}"
        ]
        if random.random() < 0.4:
            self.net_panel.append(random.choice(net_logs))

        # 4. Sağ Üst Panel: Genel Sistem Logları (Turuncu)
        sys_logs = [
            f"[{load_str}] SYSTEM_OVERCLOCK_READY // TEMP: {random.randint(52, 64)}°C",
            f"STATUS_OK -> Overriding sensor_fusion.py locks...",
            f"DEBUG: EKF predict steps dt={random.uniform(0.01, 0.05):.3f}",
            f"BATTERY MONITOR: 18% (7.2V / 4S) Remaining: 00:42:17",
            f"GNSS failover logic triggered. Satellites: {random.randint(4, 12)}"
        ]
        if random.random() < 0.3:
            self.sys_panel.append(random.choice(sys_logs))

        # 5. Sağ Alt Panel: Hex / Matrix Alanı (Fosfor Yeşili) - Yoğun bit akışı
        hex_chars = "0123456789ABCDEF"
        matrix_line = f"0x{random.randint(0x1000, 0xFFFFFF):X}  "
        matrix_line += " ".join("".join(random.choice(hex_chars) for _ in range(2)) for _ in range(12))
        matrix_line += f"  |{''.join(random.choice(['.', '/', '#', '@', '*', '$', '!', '&', '%', '?', '1', '0']) for _ in range(16))}|"
        self.matrix_panel.append(matrix_line)

        # Tüm akan paneller için otomatik aşağı kaydırma ve satır sınırlama mekanizması (Sınır 40 satıra çıkarıldı)
        for panel in [self.terminal_panel, self.net_panel, self.sys_panel, self.matrix_panel]:
            if panel.document().lineCount() > 40:
                cursor = panel.textCursor()
                cursor.movePosition(QTextCursor.MoveOperation.Start)
                cursor.select(QTextCursor.SelectionType.LineUnderCursor)
                cursor.removeSelectedText()
                cursor.deleteChar()
            panel.moveCursor(QTextCursor.MoveOperation.End)

    def load_my_code(self, filename):
        # Scriptin çalıştığı klasörü bul ve dosya adıyla birleştir
        base_path = os.path.dirname(os.path.abspath(__file__))
        full_path = os.path.join(base_path, filename)
        
        if os.path.exists(full_path):
            with open(full_path, "r", encoding="utf-8") as f:
                return f.read()
        else:
            return f"# HATA: '{filename}' dosyası şu konumda bulunamadı:\n# {full_path}\n" * 20

    def keyPressEvent(self, event):
        # Escape tuşuna basılırsa uygulamayı güvence kapat
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return

        # Kod dosyasının sonuna gelip gelmediğimizi kontrol et
        if self.current_index < len(self.source_code):
            # Tuş vuruşunu yakala
            key = event.key()
            
            # Eğer basılan tuş Enter ise, kod akışında sıradaki Enter karakterine kadar olan kısmı tamamla
            if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                # Bir sonraki satır sonuna kadar olan tüm gizli karakterleri tek seferde basar
                next_nl = self.source_code.find('\n', self.current_index)
                if next_nl != -1:
                    chunk = self.source_code[self.current_index : next_nl + 1]
                    self.text_edit.insertPlainText(chunk)
                    self.current_index = next_nl + 1
                else:
                    # Eğer dosyada başka satır sonu kalmadıysa tek karakter bas geç
                    chunk = self.source_code[self.current_index]
                    self.text_edit.insertPlainText(chunk)
                    self.current_index += 1
            
            # Eğer basılan tuş Boşluk (Space) ise, kod akışındaki boşlukları veya girintileri tamamla
            elif key == Qt.Key.Key_Space:
                # Python'daki çoklu girintileri (indentation) korumak için ardışık boşlukları tek seferde geçer
                start = self.current_index
                while self.current_index < len(self.source_code) and self.source_code[self.current_index] == ' ':
                    self.current_index += 1
                
                # Eğer önümüzde hiç boşluk yoksa normal akıştaki sıradaki karakteri basar
                if self.current_index == start:
                    chunk = self.source_code[self.current_index]
                    self.text_edit.insertPlainText(chunk)
                    self.current_index += 1
                else:
                    chunk = self.source_code[start:self.current_index]
                    self.text_edit.insertPlainText(chunk)
            
            # Standart herhangi bir harf/rakam tuşuna basıldıysa tam istediğin gibi sadece tek bir karakter yaz
            else:
                chunk = self.source_code[self.current_index]
                self.text_edit.insertPlainText(chunk)
                self.current_index += 1
            
            # İmleci daima en alta kaydır ki akış bozulmasın
            self.text_edit.moveCursor(QTextCursor.MoveOperation.End)

def main():
    app = QApplication(sys.argv)
    demo = HackerTyper()
    demo.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
